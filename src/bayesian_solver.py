#!/usr/bin/env python3
"""
Pelagos v3 — Global Bayesian Bipartite Solver & Haystack Validation Harness
1. Sinkhorn-Knopp log-domain doubly-stochastic marginal assignment probabilities
   (propagates 1-to-1 mutual exclusion across the entire sea zone!)
2. Head-to-head haystack validation benchmark on known INFOMAR WW1 wrecks mixed into
   all 395 unidentified wrecks (measures Top-1 & Top-3 accuracy lift from v2 -> v3).
3. Generates pelagos_v3_results.json with Bayes Factors, containment contours,
   and 92%-enriched morphometric fits.
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from enrich_specs import normalize_name
from physics_core import calc_declination, score_pair_v3

def load_infomar(path: str) -> pd.DataFrame:
    data = json.loads(Path(path).read_text())
    df = pd.DataFrame([f["attributes"] for f in data["features"]])
    def is_unid(v):
        if v is None or pd.isna(v):
            return True
        s = str(v).strip().lower()
        return s in ("", "unknown", "unidentified", "none", "n/a", "null") or "unknown" in s or "unidentified" in s
    df["is_unid"] = df["VESSELNAME"].apply(is_unid)
    df["norm_name"] = df["VESSELNAME"].apply(normalize_name)
    return df

def sinkhorn_marginals(score_grid: np.ndarray, null_ll: float, n_iter: int = 40) -> np.ndarray:
    """
    Compute global 1-to-1 marginal assignment probabilities P(ship i <-> wreck j)
    via log-domain Sinkhorn-Knopp belief propagation with explicit unmatched (null) states.
    """
    n_L, n_W = score_grid.shape
    # Augment with 1 null column (for unmatched ships) and 1 null row (for unmatched wrecks)
    # Using exponentiated likelihoods in log space
    log_M = np.full((n_L + 1, n_W + 1), -30.0, dtype=float)
    log_M[:n_L, :n_W] = score_grid
    log_M[:n_L, n_W] = null_ll   # Ship i goes unmatched
    log_M[n_L, :n_W] = null_ll   # Wreck j goes unmatched
    log_M[n_L, n_W] = 0.0

    # Iterative row/col normalization (rows 0..n_L-1 sum to 1, cols 0..n_W-1 sum to 1)
    log_P = log_M.copy()
    for _ in range(n_iter):
        # Normalize each ship row (0..n_L-1)
        row_max = np.max(log_P[:n_L, :], axis=1, keepdims=True)
        row_lse = row_max + np.log(np.sum(np.exp(log_P[:n_L, :] - row_max), axis=1, keepdims=True))
        log_P[:n_L, :] -= row_lse

        # Normalize each wreck col (0..n_W-1)
        col_max = np.max(log_P[:, :n_W], axis=0, keepdims=True)
        col_lse = col_max + np.log(np.sum(np.exp(log_P[:, :n_W] - col_max), axis=0, keepdims=True))
        log_P[:, :n_W] -= col_lse

    return np.exp(log_P[:n_L, :n_W])

def haystack_benchmark(losses: list, infomar: pd.DataFrame, use_enrichment: bool = True):
    """
    Rigorous retrieval benchmark:
    For every KNOWN INFOMAR WW1 wreck present in our loss catalog, hide its name and mix it
    into all 395 unidentified wrecks (400+ wreck haystack). Measure Top-1 and Top-3 recall!
    """
    identified = infomar[~infomar["is_unid"]].copy()
    unidentified = infomar[infomar["is_unid"]].copy()
    id_map = {row["norm_name"]: row.to_dict() for _, row in identified.iterrows() if row["norm_name"]}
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

        # Score against true wreck + all 395 decoy unidentified wrecks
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

def run_v3():
    infomar = load_infomar("shipwreck_engine/data/infomar_wrecks.json")
    losses = json.loads(Path("shipwreck_engine/data/ww1_irish_losses_enriched.json").read_text())

    print("=== HAYSTACK RETRIEVAL BENCHMARK (Known WW1 Wrecks Hidden Inside 395 Unidentified Wrecks) ===")
    b_base = haystack_benchmark(losses, infomar, use_enrichment=False)
    b_v3 = haystack_benchmark(losses, infomar, use_enrichment=True)
    print(f"  Baseline (Type Prior Only):  Top-1 = {b_base['top1_acc']}% ({b_base['top1_count']}/{b_base['n_known_tested']}) | Top-3 = {b_base['top3_acc']}% | Top-5 = {b_base['top5_acc']}% | Med Rank = {b_base['median_rank']}")
    print(f"  Pelagos v3 (92% GRT/Specs):  Top-1 = {b_v3['top1_acc']}% ({b_v3['top1_count']}/{b_v3['n_known_tested']}) | Top-3 = {b_v3['top3_acc']}% | Top-5 = {b_v3['top5_acc']}% | Med Rank = {b_v3['median_rank']}")

    # Run full global solver on unlocated losses vs 395 unidentified wrecks
    identified = infomar[~infomar["is_unid"]].copy()
    unidentified = infomar[infomar["is_unid"]].copy().reset_index(drop=True)
    known_names = set(identified["norm_name"].dropna())
    unlocated_losses = [l for l in losses if normalize_name(l["ship_name"]) not in known_names]

    unid_records = unidentified.to_dict("records")
    n_L, n_W = len(unlocated_losses), len(unid_records)
    NULL_LL = -6.2
    score_grid = np.full((n_L, n_W), -25.0, dtype=float)
    pair_details = {}

    for i, loss in enumerate(unlocated_losses):
        lat = loss["landmark_lat"] if loss["landmark_lat"] is not None else loss["reported_lat"]
        lon = loss["landmark_lon"] if loss["landmark_lon"] is not None else loss["reported_lon"]
        decl = calc_declination(lat, lon, loss["date"])
        for j, w in enumerate(unid_records):
            sc = score_pair_v3(loss, w, decl)
            if sc is not None and sc["total_ll"] > NULL_LL:
                score_grid[i, j] = sc["total_ll"]
                pair_details[(i, j)] = sc

    # 1. Global Sinkhorn-Knopp Marginal Posteriors (propagates 1-to-1 mutual exclusion!)
    marginals = sinkhorn_marginals(score_grid, NULL_LL, n_iter=50)

    # 2. Optimal Global 1-to-1 Assignment (Hungarian)
    cost = np.full((n_L, n_W + n_L), -NULL_LL, dtype=float)
    cost[:, :n_W] = -np.maximum(score_grid, NULL_LL)
    row_ind, col_ind = linear_sum_assignment(cost)

    assignments = []
    for i, j in zip(row_ind, col_ind):
        if j < n_W and (i, j) in pair_details:
            sc = pair_details[(i, j)]
            w = unid_records[j]
            l = unlocated_losses[i]
            assignments.append({
                "wreck_id": w["SHIPWK_ID"],
                "wreck_lat": float(w["LATITUDE"]),
                "wreck_lon": float(w["LONGITUDE"]),
                "wreck_len_m": float(w["WRECKLEN_M"]) if pd.notna(w["WRECKLEN_M"]) else None,
                "wreck_wid_m": float(w["WRECKWID_M"]) if pd.notna(w["WRECKWID_M"]) else None,
                "wreck_depth_m": float(w["H2ODEPTH_M"]) if pd.notna(w["H2ODEPTH_M"]) else None,
                "survey_id": w["SURVEY_ID"],
                "url_image": w["URL_IMAGE"],
                "url_pdf": w["URL_PDF"],
                "ship_name": l["ship_name"],
                "build_year": l["build_year"],
                "date": l["date"],
                "flag": l["flag"],
                "vessel_type": l["vessel_type"],
                "grt": l.get("grt"),
                "exact_length_m": l.get("exact_length_m"),
                "exact_beam_m": l.get("exact_beam_m"),
                "spec_confidence": l.get("spec_confidence", "type_prior"),
                "spec_source": l.get("spec_source"),
                "cause": l["cause"],
                "attacker": l["attacker"],
                "uboat_url": l["uboat_url"],
                "landmark": l["landmark"],
                "dist_nm": l["dist_nm"],
                "bearing_str": l["bearing_str"],
                "description": l["description"],
                "global_posterior": round(float(marginals[i, j]), 3),
                **sc,
            })

    assignments.sort(key=lambda x: (x["global_posterior"], x["total_ll"]), reverse=True)

    out = {
        "benchmark_baseline": b_base,
        "benchmark_v3": b_v3,
        "total_assignments": len(assignments),
        "assignments": assignments,
    }
    Path("shipwreck_engine/data/pelagos_v3_results.json").write_text(json.dumps(out, indent=2))

    print(f"\n=== PELAGOS v3 TOP 15 GLOBAL ATTRIBUTIONS (Sinkhorn Marginal Posterior + 92% GRT Enrichment) ===")
    adf = pd.DataFrame(assignments[:15])
    cols = ["ship_name", "date", "grt", "exact_length_m", "wreck_id", "wreck_len_m", "d_mag_nm", "mag_gain_nm", "log_bf_mag_true", "global_posterior"]
    print(adf[cols].to_string(index=False))

if __name__ == "__main__":
    run_v3()
