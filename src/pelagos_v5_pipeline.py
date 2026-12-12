#!/usr/bin/env python3
"""
Pelagos v5 — Anchor-Locked Multi-Physics Forensic Shipwreck Engine
Upgrades over Pelagos v4:
  1. Human-in-the-Loop Anchor Locking: Hard-locks all 40 visually verified
     Batches 1-8 attributions (+ SS Canadian ROV & SS Vedamore control) as
     ground-truth INFOMAR beacons, removing 42 competing ships & wrecks from
     the global haystack.
  2. Recursive U-Boat Patrol Constellation Expansion: Feeds all 40 newly locked
     wrecks back into build_patrol_kinematics(), dramatically expanding active
     patrol-speed envelopes across U-57, U-61, U-66, U-69, U-70, U-85, U-86,
     U-87, U-88, U-91, U-101, UC-66, and more.
  3. Permanent Forensic Exclusion Matrix: Blocks all 7 confirmed red-team false
     pairs (SV Cardonia/GSI_478, SV Lindfield/GSI_556, SV Spartan/GSI_664,
     SS Boka/GSI_26, MV Canton/GSI_120, SS Janvold/GSI_293, TSS Aska/GSI_118)
     while freeing those seabed wrecks to match their true historical vessels.
  4. WW2 Archival Spec Enricher + Automated Sonar Relief Morphology Classifier:
     Eliminates blunt WW2 length fallbacks and penalizes sailing-vessel matches
     against high-relief midships boiler signatures.
"""
import json
import re
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

from enrich_specs import normalize_name
from physics_core import calc_declination, score_pair_v3
from bayesian_solver import load_infomar, sinkhorn_marginals, calibrate_on_strict_benchmark, apply_platt, DEFAULT_NULL_LL
from patrol_constellation import build_patrol_kinematics, kinematic_log_bonus
from red_team import audit_attribution
from ww2_enricher_v5 import enrich_ww2_losses
from sonar_morphology_v5 import find_cached_sonar_image, classify_sonar_relief, propulsion_compatibility_ll

# Permanent Red-Team Exclusion Matrix (ship_norm, gsi_num)
FORBIDDEN_PAIRS_V5 = {
    (normalize_name("SS Janvold"), "293"),
    (normalize_name("TSS Aska"), "118"),
    (normalize_name("SV Cardonia"), "478"),
    (normalize_name("Cardonia"), "478"),
    (normalize_name("SV Lindfield"), "556"),
    (normalize_name("Lindfield"), "556"),
    (normalize_name("MV Canton"), "120"),
    (normalize_name("Canton"), "120"),
    (normalize_name("SV Spartan"), "664"),
    (normalize_name("Spartan"), "664"),
    (normalize_name("SS Boka"), "26"),
    (normalize_name("Boka"), "26"),
}

# Ships permanently confirmed elsewhere (UKHO / ashore) — exclude from Irish unidentified search
CONFIRMED_ELSEWHERE_SHIPS = {
    normalize_name("SS Janvold"),
    normalize_name("TSS Aska"),
}

def load_verified_anchors(website_data_path="artifacts/file_generation/ttl=63d/intermediate/website_data.json"):
    repo_anchors = Path(__file__).resolve().parents[1] / "data" / "verified_anchors_v5.json"
    if repo_anchors.exists():
        return json.loads(repo_anchors.read_text(encoding="utf-8"))
    if not Path(website_data_path).exists():
        return []
    raw = json.loads(Path(website_data_path).read_text(encoding="utf-8"))
    anchors = []
    for r in raw["catalog"]:
        m_num = re.search(r'(\d+)$', r["gsi_id"])
        if not m_num:
            continue
        name_clean = re.sub(r'\s*(WW1|WW2)\s*\([\d-]+\)', '', r["vessel_col"]).strip()
        name_clean = re.sub(r'\s*\((Control|Blind ROV|ROV)\)', '', name_clean, flags=re.I).strip()
        anchors.append({
            "ship_name": name_clean,
            "norm_name": normalize_name(name_clean),
            "gsi_num": m_num.group(1),
            "lat": float(r["lat"]),
            "lon": float(r["lon"]),
        })
    return anchors

def run_v5():
    infomar = load_infomar(str(Path(__file__).resolve().parents[1] / "data" / "infomar_wrecks.json"))
    identified = infomar[infomar["is_confirmed"]].copy()
    unidentified = infomar[infomar["is_unid"]].copy().reset_index(drop=True)

    ww1 = json.loads((Path(__file__).resolve().parents[1] / "data" / "ww1_irish_losses_enriched.json").read_text())
    cal_meta = calibrate_on_strict_benchmark(ww1, infomar, null_ll=DEFAULT_NULL_LL)
    platt_a, platt_b = cal_meta["platt_a"], cal_meta["platt_b"]
    for r in ww1:
        r["era"] = "WW1"
    ww2_raw = json.loads((Path(__file__).resolve().parents[1] / "data" / "ww2_irish_losses_enriched.json").read_text())
    ww2, ww2_stats = enrich_ww2_losses(ww2_raw)
    all_losses = ww1 + ww2

    # 1. Load & Lock all 42 visually verified Batch 1-8 anchors (+ Vedamore & Canadian)
    anchors = load_verified_anchors()
    (Path(__file__).resolve().parents[1] / "data" / "verified_anchors_v5.json").write_text(json.dumps(anchors, indent=2))
    locked_ship_norms = {a["norm_name"] for a in anchors}
    locked_gsi_nums = {a["gsi_num"] for a in anchors}

    # Inject locked anchors into `identified` dataframe so U-boat patrol kinematics expands recursively!
    v4_patrol_data = build_patrol_kinematics(all_losses, identified)
    anchor_rows = []
    for a in anchors:
        anchor_rows.append({
            "SHIPWK_ID": f"IE_GSI_shipwk_ID_{a['gsi_num']}",
            "VESSELNAME": a["ship_name"],
            "norm_name": a["norm_name"],
            "LATITUDE": a["lat"],
            "LONGITUDE": a["lon"],
            "is_unid": False,
        })
    expanded_identified = pd.concat([identified, pd.DataFrame(anchor_rows)], ignore_index=True)
    v5_patrol_data = build_patrol_kinematics(all_losses, expanded_identified)
    patrol_anchors = v5_patrol_data["patrol_anchors"]

    known_names = set(identified["norm_name"].dropna()) | locked_ship_norms | CONFIRMED_ELSEWHERE_SHIPS

    def gsi_num(wid):
        m = re.search(r'(\d+)$', str(wid))
        return m.group(1) if m else ""

    unlocated = [l for l in all_losses if normalize_name(l["ship_name"]) not in known_names]
    unidentified = unidentified[~unidentified["SHIPWK_ID"].apply(lambda x: gsi_num(x) in locked_gsi_nums)].reset_index(drop=True)

    # Precompute v5 sonar relief morphology on any cached INFOMAR images
    unid_records = unidentified.to_dict("records")
    morph_cache = {}
    morph_checked_count = 0
    for w in unid_records:
        img_p = find_cached_sonar_image(w["SHIPWK_ID"])
        if img_p:
            morph_cache[w["SHIPWK_ID"]] = classify_sonar_relief(img_p)
            if morph_cache[w["SHIPWK_ID"]].get("morph_v5_checked"):
                morph_checked_count += 1

    n_L, n_W = len(unlocated), len(unid_records)
    NULL_LL = -11.0
    score_grid = np.full((n_L, n_W), -25.0, dtype=float)
    pair_details = {}
    forbidden_blocked = 0
    morph_penalized = 0

    for i, loss in enumerate(unlocated):
        lat = loss["landmark_lat"] if loss["landmark_lat"] is not None else loss["reported_lat"]
        lon = loss["landmark_lon"] if loss["landmark_lon"] is not None else loss["reported_lon"]
        decl = calc_declination(lat, lon, loss["date"])
        lkey = f"{loss['date']}|{loss['ship_name']}"
        lnorm = normalize_name(loss["ship_name"])
        for j, w in enumerate(unid_records):
            wnum = gsi_num(w["SHIPWK_ID"])
            if (lnorm, wnum) in FORBIDDEN_PAIRS_V5:
                forbidden_blocked += 1
                continue
            sc = score_pair_v3(loss, w, decl)
            if sc is not None:
                k_bonus, k_note = kinematic_log_bonus(lkey, float(w["LATITUDE"]), float(w["LONGITUDE"]), patrol_anchors)
                morph = morph_cache.get(w["SHIPWK_ID"], {})
                p_ll, p_note = propulsion_compatibility_ll(loss.get("vessel_type"), loss.get("ship_name"), morph)
                if p_ll < 0:
                    morph_penalized += 1
                sc["total_ll"] = round(sc["total_ll"] + k_bonus + p_ll, 3)
                sc["kinematic_bonus"] = k_bonus
                sc["kinematic_note"] = k_note
                sc["propulsion_ll_v5"] = p_ll
                sc["propulsion_note_v5"] = p_note
                sc.update(morph)
                if sc["total_ll"] > NULL_LL:
                    score_grid[i, j] = sc["total_ll"]
                    pair_details[(i, j)] = sc

    # Global Sinkhorn-Knopp Marginal Posteriors (Anchor-Locked!)
    marginals = sinkhorn_marginals(score_grid, NULL_LL, n_iter=60)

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
            col = score_grid[:, j].copy()
            col[i] = -25.0
            runner_up_ll = float(np.max(col))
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
                "cause": l["cause"],
                "attacker": l["attacker"],
                "landmark": l["landmark"],
                "dist_nm": l["dist_nm"],
                "bearing_str": l["bearing_str"],
                "description": l["description"],
                "sinkhorn_score": round(float(marginals[i, j]), 3),
                "calibrated_prob": apply_platt(float(marginals[i, j]), platt_a, platt_b),
                "global_posterior": apply_platt(float(marginals[i, j]), platt_a, platt_b),
                "_runner_up_ll": runner_up_ll,
                "_nearby_6nm": nearby_6nm,
                **sc,
            }
            audit = audit_attribution(rec, rec.pop("_runner_up_ll"), rec.pop("_nearby_6nm"))
            rec.update(audit)
            assignments.append(rec)

    grade_rank = {"A+": 5, "A": 4, "B": 3, "C": 2, "FLAGGED": 1}
    assignments.sort(key=lambda x: (grade_rank.get(x["red_team_grade"], 0), x["global_posterior"], x["total_ll"]), reverse=True)

    out = {
        "engine_version": "Pelagos v5.0",
        "anchors_locked": len(anchors),
        "patrols_bridged_v4": len(v4_patrol_data["patrol_stats"]),
        "patrols_bridged_v5": len(v5_patrol_data["patrol_stats"]),
        "patrol_beacons_added": len(v5_patrol_data["patrol_stats"]) - len(v4_patrol_data["patrol_stats"]),
        "ww2_enrichment": ww2_stats,
        "forbidden_pairs_blocked": forbidden_blocked,
        "sonar_morph_checked": morph_checked_count,
        "sonar_morph_penalized": morph_penalized,
        "remaining_unlocated_tested": len(unlocated),
        "remaining_unid_wrecks": len(unid_records),
        "total_new_assignments": len(assignments),
        "grade_counts": {g: sum(1 for a in assignments if a["red_team_grade"] == g) for g in ("A+", "A", "B", "C", "FLAGGED")},
        "assignments": assignments,
    }
    (Path(__file__).resolve().parents[1] / "data" / "pelagos_v5_results.json").write_text(json.dumps(out, indent=2))

    print("=== PELAGOS v5.0 ANCHOR-LOCKED ENGINE BENCHMARK ===")
    print(f"  Locked Ground-Truth Anchors:  {out['anchors_locked']} verified Irish Waters wrecks")
    print(f"  U-Boat Patrols Bridged:       {out['patrols_bridged_v4']} (v4) -> {out['patrols_bridged_v5']} (v5)  [+{out['patrol_beacons_added']} NEW patrols!]")
    print(f"  WW2 Specs Enriched:           {ww2_stats}")
    print(f"  Forbidden False Pairs Blocked:{forbidden_blocked} | Sonar Relief Checks: {morph_checked_count} (penalized {morph_penalized})")
    print(f"  Remaining Haystack:           {len(unlocated)} unlocated ships x {len(unid_records)} unidentified wrecks")
    print(f"  New Global Assignments:       {len(assignments)} | Grades: {out['grade_counts']}")

    # Check if any freed red-team wrecks got a brand-new re-attribution!
    freed = {"478", "556", "664", "26", "120", "293", "118"}
    print("\n=== RE-ATTRIBUTION OF FREED RED-TEAM WRECKS ===")
    for a in assignments:
        num = gsi_num(a["wreck_id"])
        if num in freed:
            print(f"  GSI_{num} -> {a['ship_name']} ({a['era']} {a['date']}, {a['vessel_type']}, P={a['global_posterior']*100:.1f}%, len={a['wreck_len_m']} vs {a['exact_length_m']}m, gain=+{a.get('mag_gain_nm')}nm, grade={a['red_team_grade']})")

    print("\n=== TOP 15 PELAGOS v5 PRIORITY TARGETS (NEW UNINSPECTED QUEUE) ===")
    for k, a in enumerate(assignments[:15], 1):
        kin = " [PATROL-LINKED]" if a.get("kinematic_bonus", 0) > 0 else ""
        print(f"{k:2d}. [{a['red_team_grade']:7s}] {a['era']} | {a['ship_name']} ({a['date']}) -> {a['wreck_id']} | "
              f"P={a['global_posterior']*100:5.1f}% | gain={a.get('mag_gain_nm')}nm | logBF={a.get('log_bf_mag_true')} | "
              f"len={a.get('wreck_len_m')} vs {a.get('exact_length_m')}m | depth={a.get('wreck_depth_m')}m{kin}")

if __name__ == "__main__":
    run_v5()
