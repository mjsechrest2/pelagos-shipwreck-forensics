#!/usr/bin/env python3
"""
Pelagos v4 — Unified Multi-Era Autonomous Discovery Pipeline
Combines:
  1. Multi-Era Loss Catalog (WW1 1914-1918 + WW2 1939-1945 = 508 Irish-waters losses)
  2. Multi-Physics Geomagnetic + Compass-Precision + Tidal Drift Core
  3. U-Boat Patrol Track Kinematics (35 patrols linking known -> unlocated victims)
  4. Sinkhorn-Knopp Global 1-to-1 Marginal Assignment Posteriors
  5. Live INFOMAR Multibeam Sonar Computer-Vision Inspection (top 25 targets)
  6. Automated Adversarial Red-Team Auditor (A+ / A / B / C / FLAGGED)
"""
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from enrich_specs import normalize_name
from physics_core import calc_declination, score_pair_v3, geodesic_inv
from bayesian_solver import load_infomar, sinkhorn_marginals
from patrol_constellation import build_patrol_kinematics, kinematic_log_bonus
from sonar_cv import analyze_sonar_image
from red_team import audit_attribution

def run_v4():
    infomar = load_infomar("shipwreck_engine/data/infomar_wrecks.json")
    identified = infomar[~infomar["is_unid"]].copy()
    unidentified = infomar[infomar["is_unid"]].copy().reset_index(drop=True)
    known_names = set(identified["norm_name"].dropna())

    ww1 = json.loads(Path("shipwreck_engine/data/ww1_irish_losses_enriched.json").read_text())
    for r in ww1:
        r["era"] = "WW1"
    ww2 = json.loads(Path("shipwreck_engine/data/ww2_irish_losses_enriched.json").read_text())

    all_losses = ww1 + ww2
    # Archival & ROV exclusions verified during forensic screening:
    # - SS Janvold (1918-05-26): UKHO confirmed at 52°51.95'N, 5°19.383'W (15 nm E of GSI_293)
    # - TSS Aska (1940-09-16): Drifted ashore onto Cara Island, Scotland (4-10 m depth, not GSI_118)
    # - SS Canadian (1917-04-05): Blind ROV validation confirmed at GSI_122 (UL/MaREI Feb 2019)
    VERIFIED_OR_EXCLUDED_SHIPS = {
        normalize_name("SS Janvold"),
        normalize_name("TSS Aska"),
        normalize_name("SS Canadian"),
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

    # Build U-boat patrol kinematic constraints from already-identified INFOMAR wrecks
    patrol_data = build_patrol_kinematics(all_losses, identified)
    patrol_anchors = patrol_data["patrol_anchors"]

    unid_records = unidentified.to_dict("records")
    n_L, n_W = len(unlocated), len(unid_records)
    NULL_LL = -6.2
    score_grid = np.full((n_L, n_W), -25.0, dtype=float)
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

    # Global Sinkhorn-Knopp Marginal Posteriors across WW1 + WW2 simultaneously
    marginals = sinkhorn_marginals(score_grid, NULL_LL, n_iter=50)

    # Optimal Global 1-to-1 Assignment
    cost = np.full((n_L, n_W + n_L), -NULL_LL, dtype=float)
    cost[:, :n_W] = -np.maximum(score_grid, NULL_LL)
    row_ind, col_ind = linear_sum_assignment(cost)

    assignments = []
    for i, j in zip(row_ind, col_ind):
        if j < n_W and (i, j) in pair_details:
            sc = pair_details[(i, j)]
            w = unid_records[j]
            l = unlocated[i]
            # Find runner-up log-likelihood for this wreck (from any other WW1 or WW2 ship)
            col = score_grid[:, j].copy()
            col[i] = -25.0
            runner_up_ll = float(np.max(col))
            # Count how many unlocated losses have a candidate score within 6 nm of this wreck
            nearby_6nm = sum(
                1 for ii in range(n_L)
                if ii != i and (ii, j) in pair_details and pair_details[(ii, j)]["min_dist_nm"] <= 6.0
            )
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
                "global_posterior": round(float(marginals[i, j]), 3),
                "_runner_up_ll": runner_up_ll,
                "_nearby_6nm": nearby_6nm,
                **sc,
            }
            assignments.append(rec)

    assignments.sort(key=lambda x: (x["global_posterior"], x["total_ll"]), reverse=True)

    # Run Live INFOMAR Multibeam CV Sonar Inspection on Top 25 targets in parallel
    top_n = min(25, len(assignments))
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = {ex.submit(analyze_sonar_image, assignments[k]["url_image"], assignments[k]["wreck_id"]): k for k in range(top_n)}
        for fut in as_completed(futs):
            k = futs[fut]
            assignments[k].update(fut.result())

    # Run Automated Adversarial Red-Team Auditor on ALL assignments
    for a in assignments:
        audit = audit_attribution(a, a.pop("_runner_up_ll"), a.pop("_nearby_6nm"))
        a.update(audit)

    # Sort A+ / A grades with strong posteriors to the top
    grade_rank = {"A+": 5, "A": 4, "B": 3, "C": 2, "FLAGGED": 1}
    assignments.sort(key=lambda x: (grade_rank.get(x["red_team_grade"], 0), x["global_posterior"], x["total_ll"]), reverse=True)

    out = {
        "total_losses_ingested": len(all_losses),
        "ww1_count": len(ww1),
        "ww2_count": len(ww2),
        "unlocated_tested": len(unlocated),
        "patrols_bridged": len(patrol_data["patrol_stats"]),
        "total_assignments": len(assignments),
        "grade_counts": {g: sum(1 for a in assignments if a["red_team_grade"] == g) for g in ("A+", "A", "B", "C", "FLAGGED")},
        "assignments": assignments,
    }
    Path("shipwreck_engine/data/pelagos_v4_results.json").write_text(json.dumps(out, indent=2))

    print(f"=== PELAGOS v4 MULTI-ERA + PATROL KINEMATICS + SONAR CV + RED-TEAM SUMMARY ===")
    print(f"  Losses: {len(ww1)} WW1 + {len(ww2)} WW2 = {len(all_losses)} total ({len(unlocated)} unlocated)")
    print(f"  Global Assignments: {len(assignments)} | Red-Team Grades: {out['grade_counts']}")
    print(f"\n=== TOP 15 RED-TEAM AUDITED TARGETS (A+ / A PRIORITY QUEUE) ===")
    adf = pd.DataFrame(assignments[:15])
    cols = ["red_team_grade", "era", "ship_name", "date", "wreck_id", "exact_length_m", "wreck_len_m", "mag_gain_nm", "global_posterior", "cv_state"]
    for c in cols:
        if c not in adf.columns:
            adf[c] = None
    print(adf[cols].to_string(index=False))

if __name__ == "__main__":
    run_v4()
