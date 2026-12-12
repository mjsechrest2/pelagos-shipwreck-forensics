#!/usr/bin/env python3
"""
Pelagos v5 — Automated Multibeam Sonar Relief & Boiler-Signature Classifier
Inspects cached INFOMAR bathymetry renders in HSV space to detect high-relief
warm/orange/red midships boiler & machinery clusters, computing a propulsion
compatibility log-likelihood that automatically blocks sailing-vessel false
positives on steamship wrecks (solving the SV Cardonia / Lindfield / Spartan trap).
"""
import glob
import os
import re
import numpy as np
from PIL import Image

SAILING_KEYWORDS = ("barque", "schooner", "brigantine", "ketch", "sailing", "bark", "sloop", "yawl")

def find_cached_sonar_image(wreck_id: str, base_data_dir: str | None = None) -> str | None:
    if base_data_dir is None:
        repo_data = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
        base_data_dir = repo_data if os.path.isdir(repo_data) else "shipwreck_engine/data"
    m = re.search(r'(\d+)$', str(wreck_id))
    if not m:
        return None
    num = m.group(1)
    patterns = [
        f"{base_data_dir}/sonar_cache/*{num}*",
        f"{base_data_dir}/dossier_images*/GSI_{num}.*",
        f"{base_data_dir}/dossier_images*/*_{num}.*",
        f"{base_data_dir}/dossier_images*/*_{num}_*",
    ]
    for pat in patterns:
        matches = [p for p in glob.glob(pat) if p.lower().endswith((".jpg", ".jpeg", ".png", ".img"))]
        if matches:
            return matches[0]
    return None

def classify_sonar_relief(img_path: str) -> dict:
    try:
        im = Image.open(img_path).convert("RGB")
        im.thumbnail((320, 320))
        arr = np.asarray(im, dtype=np.float32) / 255.0
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        cmax = np.maximum(np.maximum(r, g), b)
        cmin = np.minimum(np.minimum(r, g), b)
        delta = cmax - cmin + 1e-6
        sat = np.where(cmax > 0, delta / np.maximum(cmax, 1e-6), 0.0)
        val = cmax

        # Hue in degrees [0, 360)
        hue = np.zeros_like(cmax)
        mask_r = (cmax == r)
        mask_g = (cmax == g) & ~mask_r
        mask_b = ~mask_r & ~mask_g
        hue[mask_r] = (60.0 * ((g[mask_r] - b[mask_r]) / delta[mask_r])) % 360.0
        hue[mask_g] = 60.0 * ((b[mask_g] - r[mask_g]) / delta[mask_g] + 2.0)
        hue[mask_b] = 60.0 * ((r[mask_b] - g[mask_b]) / delta[mask_b] + 4.0)

        # Ignore pure black borders & white axes; focus on central 65% crop
        h, w = val.shape
        cy0, cy1 = int(h * 0.18), int(h * 0.82)
        cx0, cx1 = int(w * 0.18), int(w * 0.82)
        h_c, s_c, v_c = hue[cy0:cy1, cx0:cx1], sat[cy0:cy1, cx0:cx1], val[cy0:cy1, cx0:cx1]

        # High-relief bathymetry colors in INFOMAR Fledermaus renders are warm red/orange/gold
        # Hue in [0..48] or [330..360], strong saturation (>0.45), bright (>0.40)
        warm_mask = (((h_c <= 48.0) | (h_c >= 330.0)) & (s_c > 0.45) & (v_c > 0.40))
        non_black = v_c > 0.12
        denom = max(int(np.sum(non_black)), 1)
        warm_ratio = float(np.sum(warm_mask)) / denom

        # Strong localized boiler/superstructure peak
        has_boiler_peak = warm_ratio >= 0.012
        return {
            "morph_v5_checked": True,
            "morph_v5_warm_ratio": round(warm_ratio, 4),
            "morph_v5_boiler_peak": has_boiler_peak,
            "morph_v5_label": "HIGH_RELIEF_MACHINERY" if has_boiler_peak else "FLUSH_OR_LOW_RELIEF",
        }
    except Exception:
        return {"morph_v5_checked": False, "morph_v5_warm_ratio": 0.0, "morph_v5_boiler_peak": False, "morph_v5_label": "UNAVAILABLE"}

def propulsion_compatibility_ll(vessel_type: str, ship_name: str, morph: dict) -> tuple[float, str | None]:
    if not morph.get("morph_v5_checked"):
        return 0.0, None
    vt = f"{vessel_type or ''} {ship_name or ''}".lower()
    is_sailing = any(k in vt for k in SAILING_KEYWORDS) or vt.startswith("sv ")
    if is_sailing and morph.get("morph_v5_boiler_peak"):
        return -3.5, f"PROPULSION CONFLICT (v5): High-relief warm machinery/boiler peak ({morph['morph_v5_warm_ratio']*100:.1f}%) inconsistent with sailing vessel"
    if (not is_sailing) and morph.get("morph_v5_boiler_peak"):
        return +0.45, "v5 sonar relief confirms proud steam/machinery superstructure"
    return 0.0, None
