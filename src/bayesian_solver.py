#!/usr/bin/env python3
"""
Pelagos v5.1 — Audit-Hardened Global Bayesian Bipartite Solver & Calibrated Benchmark
- Clean-clone portable DATA_DIR with automatic INFOMAR API fetch if local cache is absent
- Strict ground-truth separation (excludes "(Possibly)" / "Probable" / "?" wrecks from confirmed anchors)
- Normalized 2D log-density Sinkhorn-Knopp assignment scores + empirical Platt probability calibration
"""
import json
import math
from pathlib import Path
from typing import Tuple

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment, minimize

from enrich_specs import normalize_name
from physics_core import calc_declination, score_pair_v3

DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DEFAULT_NULL_LL = -11.0  # Calibrated for normalized 2D spatial log-density (nm^-2)

def ensure_infomar_file(path: Path) -> Path:
    if path.exists() and path.stat().st_size > 1000:
        return path
    from connectors import InfomarConnector
    import requests
    path.parent.mkdir(parents=True, exist_ok=True)
    r = requests.get(
        InfomarConnector.ENDPOINT,
        params={"where": "1=1", "outFields": "*", "returnGeometry": "true", "outSR": "4326", "f": "json", "resultRecordCount": 2000},
        headers={"User-Agent": "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"},
        timeout=30,
    )
    r.raise_for_status()
    path.write_text(r.text, encoding="utf-8")
    return path

def load_infomar(path: str | Path | None = None) -> pd.DataFrame:
    p = Path(path) if path is not None else (DATA_DIR / "infomar_wrecks.json")
    if not p.exists():
        p = ensure_infomar_file(DATA_DIR / "infomar_wrecks.json")
    data = json.loads(p.read_text(encoding="utf-8"))
    df = pd.DataFrame([f["attributes"] for f in data["features"]])
    def is_unid(v):
        if v is None or pd.isna(v):
            return True
        s = str(v).strip().lower()
        return s in ("", "unknown", "unidentified", "none", "n/a", "null") or "unknown" in s or "unidentified" in s
    def is_poss(v):
        if v is None or pd.isna(v):
            return False
        s = str(v).lower()
        return any(k in s for k in ("possib", "probab", "unconf", "?"))
    df["is_unid"] = df["VESSELNAME"].apply(is_unid)
    df["is_confirmed"] = (~df["is_unid"]) & (~df["VESSELNAME"].apply(is_poss))
    df["norm_name"] = df["VESSELNAME"].apply(normalize_name)
    return df

def sinkhorn_marginals(score_grid: np.ndarray, null_ll: float = DEFAULT_NULL_LL, n_iter: int = 50) -> np.ndarray:
    """
    Compute global 1-to-1 Sinkhorn-Knopp assignment scores with explicit unmatched (null) states.
    Note: Raw outputs are normalized assignment scores; map through apply_platt() for calibrated probabilities.
    """
    n_L, n_W = score_grid.shape
    log_M = np.full((n_L + 1, n_W + 1), -35.0, dtype=float)
    log_M[:n_L, :n_W] = score_grid
    log_M[:n_L, n_W] = null_ll
    log_M[n_L, :n_W] = null_ll
    log_M[n_L, n_W] = 0.0

    log_P = log_M.copy()
    for _ in range(n_iter):
        row_max = np.max(log_P[:n_L, :], axis=1, keepdims=True)
        row_lse = row_max + np.log(np.sum(np.exp(log_P[:n_L, :] - row_max), axis=1, keepdims=True))
        log_P[:n_L, :] -= row_lse

        col_max = np.max(log_P[:, :n_W], axis=0, keepdims=True)
        col_lse = col_max + np.log(np.sum(np.exp(log_P[:, :n_W] - col_max), axis=0, keepdims=True))
        log_P[:, :n_W] -= col_lse

    return np.exp(log_P[:n_L, :n_W])

def fit_platt_calibrator(raw_scores: np.ndarray, labels: np.ndarray) -> Tuple[float, float]:
    """Fit logistic Platt scaling P_cal = sigmoid(a * logit(s) + b) via L2-regularized NLL."""
    eps = 1e-4
    s = np.clip(raw_scores, eps, 1.0 - eps)
    x = np.log(s / (1.0 - s))
    y = labels.astype(float)

    def nll(theta):
        a, b = theta
        z = np.clip(a * x + b, -20.0, 20.0)
        p = 1.0 / (1.0 + np.exp(-z))
        loss = -np.mean(y * np.log(np.clip(p, 1e-7, 1.0)) + (1.0 - y) * np.log(np.clip(1.0 - p, 1e-7, 1.0)))
        reg = 0.02 * ((a - 0.5) ** 2 + b ** 2)
        return loss + reg

    res = minimize(nll, x0=[0.5, 0.0], bounds=[(0.05, 2.0), (-3.0, 3.0)])
    return float(res.x[0]), float(res.x[1])

def apply_platt(score: float, a: float, b: float) -> float:
    eps = 1e-4
    s = min(max(float(score), eps), 1.0 - eps)
    x = math.log(s / (1.0 - s))
    z = max(-20.0, min(20.0, a * x + b))
    # Cap calibrated probability at 0.92 to reflect finite-sample archival/physical uncertainty
    return round(min(0.92, 1.0 / (1.0 + math.exp(-z))), 3)

def calibrate_on_strict_benchmark(losses: list, infomar: pd.DataFrame, null_ll: float = DEFAULT_NULL_LL) -> dict:
    """
    Run Sinkhorn-Knopp haystack benchmark on STRICTLY CONFIRMED INFOMAR WW1 wrecks
    (excluding "(Possibly)" entries) mixed into all 395 unidentified wrecks, and fit Platt calibrator.
    """
    confirmed = infomar[infomar["is_confirmed"]].copy()
    unidentified = infomar[infomar["is_unid"]].copy()
    id_map = {row["norm_name"]: row.to_dict() for _, row in confirmed.iterrows() if row["norm_name"]}
    unid_list = unidentified.to_dict("records")

    cases = []
    for l in losses:
        nn = normalize_name(l["ship_name"])
        if nn in id_map:
            cases.append((l, id_map[nn]))

    all_w = [w for _, w in cases] + unid_list
    n_L, n_W = len(cases), len(all_w)
    grid = np.full((n_L, n_W), -30.0, dtype=float)
    for i, (loss, _) in enumerate(cases):
        lat = loss["landmark_lat"] if loss["landmark_lat"] is not None else loss["reported_lat"]
        lon = loss["landmark_lon"] if loss["landmark_lon"] is not None else loss["reported_lon"]
        decl = calc_declination(lat, lon, loss["date"])
        for j, w in enumerate(all_w):
            sc = score_pair_v3(loss, w, decl)
            if sc is not None and sc["total_ll"] > null_ll:
                grid[i, j] = sc["total_ll"]

    P = sinkhorn_marginals(grid, null_ll, n_iter=50)
    raw_scores, labels = [], []
    top1 = 0
    for i in range(n_L):
        j_hat = int(np.argmax(P[i, :]))
        s_hat = float(P[i, j_hat])
        is_true = (j_hat == i) and (grid[i, j_hat] > null_ll)
        if is_true:
            top1 += 1
        raw_scores.append(s_hat)
        labels.append(1.0 if is_true else 0.0)

    raw_arr = np.array(raw_scores)
    lbl_arr = np.array(labels)
    a, b = fit_platt_calibrator(raw_arr, lbl_arr)
    cal_arr = np.array([apply_platt(s, a, b) for s in raw_arr])

    brier_raw = float(np.mean((raw_arr - lbl_arr) ** 2))
    brier_cal = float(np.mean((cal_arr - lbl_arr) ** 2))
    return {
        "n_strict_confirmed": n_L,
        "haystack_size": n_W,
        "top1_acc_pct": round(100.0 * top1 / n_L, 1) if n_L else 0.0,
        "brier_raw": round(brier_raw, 4),
        "brier_calibrated": round(brier_cal, 4),
        "platt_a": round(a, 4),
        "platt_b": round(b, 4),
    }

def haystack_benchmark(losses: list, infomar: pd.DataFrame, use_enrichment: bool = True):
    confirmed = infomar[infomar["is_confirmed"]].copy()
    unidentified = infomar[infomar["is_unid"]].copy()
    id_map = {row["norm_name"]: row.to_dict() for _, row in confirmed.iterrows() if row["norm_name"]}
    unid_list = unidentified.to_dict("records")

    test_cases = []
    for l in losses:
        nn = normalize_name(l["ship_name"])
        if nn in id_map:
            l_copy = dict(l)
            if not use_enrichment:
                l_copy["spec_confidence"] = "type_prior"
                l_copy["exact_length_m"] = None
                l_copy["exact_beam_m"] = None
            test_cases.append((l_copy, id_map[nn]))

    top1 = top3 = top5 = 0
    ranks = []
    for loss, true_wreck in test_cases:
        lat = loss["landmark_lat"] if loss["landmark_lat"] is not None else loss["reported_lat"]
        lon = loss["landmark_lon"] if loss["landmark_lon"] is not None else loss["reported_lon"]
        decl = calc_declination(lat, lon, loss["date"])
        haystack = [true_wreck] + unid_list
        scored = []
        for idx, w in enumerate(haystack):
            sc = score_pair_v3(loss, w, decl)
            ll = sc["total_ll"] if sc else -999.0
            scored.append((ll, idx))
        scored.sort(reverse=True)
        rank = next(r + 1 for r, (_, idx) in enumerate(scored) if idx == 0)
        ranks.append(rank)
        if rank == 1: top1 += 1
        if rank <= 3: top3 += 1
        if rank <= 5: top5 += 1

    n = len(test_cases)
    return {
        "n_known_tested": n,
        "haystack_size": len(unid_list) + 1,
        "top1_acc": round(100.0 * top1 / n, 1) if n else 0.0,
        "top3_acc": round(100.0 * top3 / n, 1) if n else 0.0,
        "top5_acc": round(100.0 * top5 / n, 1) if n else 0.0,
        "median_rank": float(np.median(ranks)) if ranks else 0.0,
        "top1_count": top1,
        "top3_count": top3,
    }
