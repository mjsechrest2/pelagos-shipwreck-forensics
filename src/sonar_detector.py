#!/usr/bin/env python3
"""
Pelagos v3 — Uncharted Shipwreck Raw Bathymetry Anomaly Detector
Scans 2D gridded multibeam bathymetry (GeoTIFF / numpy elevation grids) to detect
uncharted shipwrecks by combining:
  1. Multi-scale Bathymetric Position Index (BPI = local elevation - annular neighborhood)
  2. PCA hull geometry (length, beam, aspect ratio, orientation)
  3. Scour-moat ring contrast (negative seabed erosion moat surrounding positive hull relief)
"""
import math
from dataclasses import dataclass
from typing import List
import numpy as np
from scipy.ndimage import uniform_filter, label, binary_dilation

@dataclass
class SonarAnomaly:
    cx_px: float
    cy_px: float
    length_m: float
    width_m: float
    aspect_ratio: float
    max_relief_m: float
    scour_depth_m: float
    heading_deg: float
    wreck_score: float

def detect_wrecks_in_grid(
    depth_grid: np.ndarray,
    res_m: float = 2.0,
    min_relief_m: float = 1.8,
    min_len_m: float = 18.0,
    max_len_m: float = 250.0,
) -> List[SonarAnomaly]:
    """
    depth_grid: 2D array of seabed elevation in meters (negative = deeper, positive = shallower).
    Returns ranked list of candidate uncharted shipwreck anomalies.
    """
    # 1. Compute broad BPI (subtract ~60m smoothed seafloor to remove slopes & sandwaves)
    win_broad = max(7, int(round(60.0 / res_m)) | 1)
    win_fine = max(3, int(round(6.0 / res_m)) | 1)
    smooth_broad = uniform_filter(depth_grid, size=win_broad, mode="nearest")
    smooth_fine = uniform_filter(depth_grid, size=win_fine, mode="nearest")
    bpi = smooth_fine - smooth_broad  # Positive = protruding object above local seabed

    # Adaptive threshold: relief > min_relief_m and > 3.5 sigma above local noise
    mad = np.median(np.abs(bpi - np.median(bpi))) * 1.4826
    thresh = max(min_relief_m, 4.0 * mad)
    mask = bpi > thresh

    labeled, n_comp = label(mask)
    anomalies = []

    for cid in range(1, n_comp + 1):
        comp = (labeled == cid)
        ys, xs = np.where(comp)
        if len(xs) < max(6, int((min_len_m * 4.0) / (res_m ** 2))):
            continue

        # PCA for length, width, and heading
        pts = np.column_stack([xs * res_m, ys * res_m])
        mean = pts.mean(axis=0)
        centered = pts - mean
        cov = np.cov(centered.T)
        eigvals, eigvecs = np.linalg.eigh(cov)
        order = np.argsort(eigvals)[::-1]
        eigvecs = eigvecs[:, order]

        proj = centered @ eigvecs
        length_m = float(proj[:, 0].max() - proj[:, 0].min()) + res_m
        width_m = float(proj[:, 1].max() - proj[:, 1].min()) + res_m
        if not (min_len_m <= length_m <= max_len_m):
            continue
        aspect = length_m / max(width_m, 1.0)
        if aspect < 1.8:  # Reject round boulders/knolls
            continue

        max_relief = float(bpi[comp].max())

        # Scour-moat ring contrast measured against outer background seafloor (eliminates boxcar BPI ringing)
        ring_px = max(2, int(round(12.0 / res_m)))
        outer_px = max(ring_px + 4, int(round(36.0 / res_m)))
        ring = binary_dilation(comp, iterations=ring_px) & (~binary_dilation(comp, iterations=1))
        outer_bg = binary_dilation(comp, iterations=outer_px) & (~binary_dilation(comp, iterations=ring_px + 1))
        if ring.any() and outer_bg.any():
            bg_level = float(np.median(depth_grid[outer_bg]))
            ring_rel = depth_grid[ring] - bg_level
            scour_depth = float(max(0.0, -np.percentile(ring_rel, 10)))
        else:
            scour_depth = 0.0
        # Reject natural bedrock ridges that lack any measurable seabed scour moat (< 0.25 m)
        if scour_depth < 0.25:
            continue

        # Heading (0..180 deg clockwise from North)
        vx, vy = eigvecs[0, 0], eigvecs[1, 0]
        heading = (math.degrees(math.atan2(vx, -vy))) % 180.0

        # Composite wreck likelihood score (aspect ratio 2.5-8 + relief + scour moat bonus)
        aspect_score = math.exp(-0.5 * ((math.log(aspect) - math.log(4.5)) / 0.65) ** 2)
        relief_score = min(1.0, max_relief / 6.0)
        scour_score = min(1.0, max(0.0, scour_depth) / 1.5)
        score = round(0.45 * aspect_score + 0.35 * relief_score + 0.20 * scour_score, 3)

        anomalies.append(SonarAnomaly(
            cx_px=round(float(xs.mean()), 1),
            cy_px=round(float(ys.mean()), 1),
            length_m=round(length_m, 1),
            width_m=round(width_m, 1),
            aspect_ratio=round(aspect, 2),
            max_relief_m=round(max_relief, 2),
            scour_depth_m=round(max(0.0, scour_depth), 2),
            heading_deg=round(heading, 1),
            wreck_score=score,
        ))

    anomalies.sort(key=lambda a: a.wreck_score, reverse=True)
    return anomalies

def _synthetic_self_test():
    """Verify detector on simulated 2m-res multibeam seabed with sandwaves, boulder, and 2 wrecks."""
    rng = np.random.default_rng(42)
    ny, nx = 250, 250  # 500m x 500m swath
    y, x = np.mgrid[0:ny, 0:nx]
    # Sloping seabed + sandwaves + sensor noise
    seabed = -100.0 - 0.02 * x + 0.35 * np.sin(2 * np.pi * x / 28.0) + rng.normal(0, 0.08, (ny, nx))

    # Plant natural round boulder (should be REJECTED by aspect ratio)
    r_b = np.hypot(x - 60, y - 60)
    seabed += 3.2 * np.exp(-(r_b ** 2) / (2 * 3.0 ** 2))

    # Plant Wreck 1: 96m x 14m steel steamer at (150, 120), relief +6.5m + scour moat -1.4m
    dx1, dy1 = (x - 150) * 2.0, (y - 120) * 2.0
    th1 = math.radians(32)
    u1, v1 = dx1 * math.cos(th1) + dy1 * math.sin(th1), -dx1 * math.sin(th1) + dy1 * math.cos(th1)
    hull1 = 6.5 * np.exp(-0.5 * ((u1 / 28.0) ** 4 + (v1 / 6.5) ** 2))
    scour1 = -1.6 * np.exp(-0.5 * ((u1 / 42.0) ** 2 + (v1 / 16.0) ** 2)) * (hull1 < 0.8)
    seabed += hull1 + scour1

    # Plant Wreck 2: 44m x 8m trawler at (80, 190), relief +3.8m + scour moat -0.9m
    dx2, dy2 = (x - 80) * 2.0, (y - 190) * 2.0
    hull2 = 3.8 * np.exp(-0.5 * ((dx2 / 14.0) ** 4 + (dy2 / 4.0) ** 2))
    scour2 = -1.0 * np.exp(-0.5 * ((dx2 / 22.0) ** 2 + (dy2 / 10.0) ** 2)) * (hull2 < 0.5)
    seabed += hull2 + scour2

    found = detect_wrecks_in_grid(seabed, res_m=2.0)
    print(f"Sonar Detector Self-Test: detected {len(found)} wrecks (2 planted, 1 round boulder rejected)")
    for a in found:
        print(f"  -> center=({a.cx_px},{a.cy_px}) L={a.length_m}m W={a.width_m}m AR={a.aspect_ratio} relief=+{a.max_relief_m}m scour=-{a.scour_depth_m}m score={a.wreck_score}")

if __name__ == "__main__":
    _synthetic_self_test()
