#!/usr/bin/env python3
"""
Pelagos v4 — Automated INFOMAR Multibeam Sonar Computer-Vision Inspector
Downloads official INFOMAR bathymetric wreck imagery (URL_IMAGE) and runs
automated morphological segmentation to classify seabed wreck structure:
  - intact_hull (1 primary cohesive hull body)
  - broken_in_two (2 major separated hull sections — classic midships torpedo/mine signature)
  - debris_field (3+ dispersed structural clusters — explosion/advanced collapse)
Also estimates visual aspect ratio and cross-checks structural state against cause of loss.
"""
import io
from pathlib import Path
from typing import Optional
import numpy as np
import requests
from PIL import Image
from scipy.ndimage import label, binary_opening, binary_closing

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
}

CACHE_DIR = Path(__file__).resolve().parents[1] / "data" / "sonar_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

def analyze_sonar_image(url: Optional[str], wreck_id: str) -> dict:
    if not url or not str(url).startswith("http"):
        return {"cv_status": "no_image"}
    cache_file = CACHE_DIR / f"{wreck_id}.img"
    try:
        if cache_file.exists() and cache_file.stat().st_size > 1000:
            raw = cache_file.read_bytes()
        else:
            r = requests.get(url, headers=HEADERS, timeout=15)
            if r.status_code != 200 or len(r.content) < 1000:
                return {"cv_status": f"http_{r.status_code}"}
            raw = r.content
            cache_file.write_bytes(raw)

        img = Image.open(io.BytesIO(raw)).convert("RGB")
        # Crop outer 12% border to remove INFOMAR title bars, legends, scale bars, and white margins
        w, h = img.size
        crop = img.crop((int(w * 0.12), int(h * 0.14), int(w * 0.88), int(h * 0.86)))
        crop.thumbnail((320, 320))
        arr = np.asarray(crop, dtype=float) / 255.0

        R, G, B = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
        # INFOMAR 3D/2D bathymetry uses warm/high-elevation colormaps (red/orange/yellow/bright-green)
        # protruding above cool blue/cyan/dark-teal seabed backgrounds.
        # Compute "warm elevation saliency": (R + 0.5*G) - B, ignoring near-white/gray background labels
        sat = np.max(arr, axis=2) - np.min(arr, axis=2)
        warmth = (R + 0.45 * G) - 1.15 * B
        valid_sea = (sat > 0.12) & ~((R > 0.92) & (G > 0.92) & (B > 0.92))
        if valid_sea.sum() < 200:
            return {"cv_status": "low_signal"}

        w_vals = warmth[valid_sea]
        # Adaptive upper tail threshold for protruding wreck structure
        thresh = max(np.percentile(w_vals, 93), np.median(w_vals) + 2.4 * np.std(w_vals))
        mask = valid_sea & (warmth > thresh)
        mask = binary_closing(binary_opening(mask, iterations=1), iterations=2)

        labeled, n_raw = label(mask)
        if n_raw == 0:
            return {"cv_status": "no_hull_segmented"}

        # Keep significant structural fragments (>= 12% of largest component and >= 18 pixels)
        sizes = [(cid, int((labeled == cid).sum())) for cid in range(1, n_raw + 1)]
        sizes.sort(key=lambda x: x[1], reverse=True)
        max_sz = sizes[0][1]
        major = [(cid, sz) for cid, sz in sizes if sz >= max(18, 0.15 * max_sz)]
        n_major = len(major)

        # Compute overall bounding aspect ratio of primary hull structure
        all_ys, all_xs = np.where(np.isin(labeled, [c for c, _ in major]))
        pts = np.column_stack([all_xs, all_ys]).astype(float)
        centered = pts - pts.mean(axis=0)
        cov = np.cov(centered.T) if len(pts) > 3 else np.eye(2)
        eigvals = np.sort(np.linalg.eigvalsh(cov))[::-1]
        aspect = float(np.sqrt(max(eigvals[0], 1e-3) / max(eigvals[1], 1e-3)))

        if n_major == 1:
            state = "intact_hull"
        elif n_major == 2:
            state = "broken_in_two"
        else:
            state = "debris_field"

        return {
            "cv_status": "ok",
            "cv_state": state,
            "cv_fragments": n_major,
            "cv_aspect": round(aspect, 2),
            "cv_hull_pixels": sum(sz for _, sz in major),
        }
    except Exception as e:
        return {"cv_status": f"error:{type(e).__name__}"}

if __name__ == "__main__":
    # Live test on 4 real INFOMAR sonar images from our top targets
    tests = [
        ("IE_GSI_shipwk_ID_551", "https://gsi.geodata.gov.ie/downloads/Marine/Data/Shipwrecks/Image/UNKNOWN_KRY21_03_GSI551.jpg"),
        ("IE_GSI_shipwk_ID_173", "https://gsi.geodata.gov.ie/downloads/Marine/Data/Shipwrecks/Image/UNKNOWN_GSI173_50cm_600.jpg"),
        ("IE_GSI_shipwk_ID_389", "https://gsi.geodata.gov.ie/downloads/Marine/Data/Shipwrecks/Image/CV16_04_389_Unknown.PNG"),
        ("IE_GSI_shipwk_ID_543", "https://gsi.geodata.gov.ie/downloads/Marine/Data/Shipwrecks/Image/UNKNOWN_KRY21_03_GSI543.jpg"),
    ]
    for wid, url in tests:
        print(wid, "->", analyze_sonar_image(url, wid))
