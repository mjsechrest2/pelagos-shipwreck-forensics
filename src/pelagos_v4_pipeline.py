#!/usr/bin/env python3
"""
Pelagos v5.1 — Audit-Hardened Multi-Era Discovery Pipeline (v4-compatible schema)
- Clean-clone portable DATA_DIR (auto-fetches INFOMAR if absent)
- Normalized 2D spatial log-densities + uninformative 50/50 magnetic prior
- Empirical Platt probability calibration fitted on strict confirmed INFOMAR wrecks
- Strictly confirmed U-boat patrol anchors (no "(Possibly)" wrecks)
- Mandatory sonar CV gating (top 40 candidates inspected) + explicit UNRESOLVED abstention
"""
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from enrich_specs import normalize_name
from physics_core import calc_declination, score_pair_v3
from bayesian_solver import (
    DATA_DIR, DEFAULT_NULL_LL, load_infomar, sinkhorn_marginals,
    calibrate_on_strict_benchmark, apply_platt,
)
from patrol_constellation import build_patrol_kinematics, kinematic_log_bonus
from sonar_cv import analyze_sonar_image
from red_team import audit_attribution

def run_v4():
    infomar = load_infomar(DATA_DIR / "infomar_wrecks.json")
    identified = infomar[infomar["is_confirmed"]].copy()
    unidentified = infomar[infomar["is_unid"]].copy().reset_index(drop=True)
    known_names = set(infomar[~infomar["is_unid"]]["norm_name"].dropna())

    ww1 = json.loads((DATA_DIR / "ww1_irish_losses_enriched.json").read_text(encoding="utf-8"))
    for r in ww1:
        r["era"] = "WW1"
    ww2 = json.loads((DATA_DIR / "ww2_irish_losses_enriched.json").read_text(encoding="utf-8"))
    for r in ww2:
        r["era"] = "WW2"

    # Fit empirical Platt probability calibrator on strict confirmed WW1 wrecks
    cal_meta = calibrate_on_strict_benchmark(ww1, infomar, null_ll=DEFAULT_NULL_LL)
    platt_a, platt_b = cal_meta["platt_a"], cal_meta["platt_b"]

    all_losses = ww1 + ww2
    VERIFIED_OR_EXCLUDED_SHIPS = {
        normalize_name("SS Janvold"),
        normalize_name("TSS Aska"),
        normalize_name("SS Canadian"),
        normalize_name("Johnny Toole"),  # 84-ton wooden coal ketch (cannot survive intact as proud metallic hull)
    }
    VERIFIED_OR_EXCLUDED_WRECKS = {
        "IE_GSI_shipwk_ID_122",  # SS Canadian (UL/MaREI ROV confirmed)
    }
    unlocated = [
        l for l in all_losses
        if normalize_name(l["ship_name"]) not in known_names
        and normalize_name(l["ship_name"]) not in VERIFIED_OR_EXCLUDED_SHIPS
    ]
    unidentified = unidentified[~unidentified["SHIPWK_ID"].isin(VERIFIED_OR_EXCLUDED_WRECKS)].reset_index(drop=True)

    # Strictly confirmed U-boat patrol kinematic anchors only
    patrol_data = build_patrol_kinematics(all_losses, identified)
    patrol_anchors = patrol_data["patrol_anchors"]

    unid_records = unidentified.to_dict("records")
    n_L, n_W = len(unlocated), len(unid_records)
    NULL_LL = DEFAULT_NULL_LL
    score_grid = np.full((n_L, n_W), -30.0, dtype=float)
    pair_details = {}

    for i, loss in enumerate(unlocated):
        lat = loss["landmark_lat"] if loss["landmark_lat"] is not None else loss["reported_lat"]
        lon = loss["landmark_lon"] if loss["landmark_lon"] is not None else loss["reported_lon"]
        decl = calc_declination(lat, lon, loss["date"])
        lkey = f"{loss['date']}|{loss['ship_name']}"
        for j, w in enumerate(unid_records):
            sc = score_pair_v3(loss, w, decl)
            if sc is not None:
                k_bonus, k_note = kinematic_log_bonus(lkey, float(w["LATITUDE"]), float(w["LONGITUDE"]), patrol_anchors)
                sc["total_ll"] = round(sc["total_ll"] + k_bonus, 3)
                sc["kinematic_bonus"] = k_bonus
                sc["kinematic_note"] = k_note
                if sc["total_ll"] > NULL_LL:
                    score_grid[i, j] = sc["total_ll"]
                    pair_details[(i, j)] = sc

    marginals = sinkhorn_marginals(score_grid, NULL_LL, n_iter=50)

    cost = np.full((n_L, n_W + n_L), -NULL_LL, dtype=float)
    cost[:, :n_W] = -np.maximum(score_grid, NULL_LL)
    row_ind, col_ind = linear_sum_assignment(cost)

    assignments = []
    for i, j in zip(row_ind, col_ind):
        if j < n_W and (i, j) in pair_details:
            sc = pair_details[(i, j)]
            w = unid_records[j]
            l = unlocated[i]
            col = score_grid[:, j].copy()
            col[i] = -30.0
            runner_up_ll = float(np.max(col))
            nearby_6nm = sum(
                1 for ii in range(n_L)
                if ii != i and (ii, j) in pair_details and pair_details[(ii, j)]["min_dist_nm"] <= 6.0
            )
            raw_s = round(float(marginals[i, j]), 3)
            cal_p = apply_platt(raw_s, platt_a, platt_b)
            rec = {
                "era": l["era"],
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
                "sinkhorn_score": raw_s,
                "calibrated_prob": cal_p,
                "global_posterior": cal_p,
                "_runner_up_ll": runner_up_ll,
                "_nearby_6nm": nearby_6nm,
                **sc,
            }
            assignments.append(rec)

    assignments.sort(key=lambda x: (x["calibrated_prob"], x["total_ll"]), reverse=True)

    # Run Live INFOMAR Multibeam CV Sonar Inspection on Top 40 targets
    top_n = min(40, len(assignments))
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(analyze_sonar_image, assignments[k]["url_image"], assignments[k]["wreck_id"]): k for k in range(top_n)}
        for fut in as_completed(futs):
            k = futs[fut]
            assignments[k].update(fut.result())

    for a in assignments:
        audit = audit_attribution(a, a.pop("_runner_up_ll"), a.pop("_nearby_6nm"))
        a.update(audit)

    grade_rank = {"A+": 6, "A": 5, "B": 4, "C": 3, "FLAGGED": 2, "UNRESOLVED": 1}
    assignments.sort(key=lambda x: (grade_rank.get(x["red_team_grade"], 0), x["calibrated_prob"], x["total_ll"]), reverse=True)

    out = {
        "pipeline_version": "5.1-audit-hardened",
        "calibration_benchmark": cal_meta,
        "total_losses_ingested": len(all_losses),
        "ww1_count": len(ww1),
        "ww2_count": len(ww2),
        "unlocated_tested": len(unlocated),
        "patrols_bridged": len(patrol_data["patrol_stats"]),
        "total_assignments": len(assignments),
        "grade_counts": {g: sum(1 for a in assignments if a["red_team_grade"] == g) for g in ("A+", "A", "B", "C", "FLAGGED", "UNRESOLVED")},
        "assignments": assignments,
    }
    (DATA_DIR / "pelagos_v4_results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")

    print("=== PELAGOS v5.1 AUDIT-HARDENED PIPELINE SUMMARY ===")
    print(f"  Strict Confirmed Calibration Benchmark: {cal_meta}")
    print(f"  Losses: {len(ww1)} WW1 + {len(ww2)} WW2 = {len(all_losses)} total ({len(unlocated)} unlocated)")
    print(f"  Global Assignments: {len(assignments)} | Red-Team Grades: {out['grade_counts']}")
    adf = pd.DataFrame(assignments[:12])
    cols = ["red_team_grade", "era", "ship_name", "wreck_id", "sinkhorn_score", "calibrated_prob", "mag_gain_nm", "cv_state"]
    for c in cols:
        if c not in adf.columns:
            adf[c] = None
    print(adf[cols].to_string(index=False))

if __name__ == "__main__":
    run_v4()
