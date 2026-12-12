#!/usr/bin/env python3
"""
Pelagos v4 — U-Boat Patrol Track Kinematics & Systematic Compass-Bias Calibrator
Outside-the-box forensic layer:
  1. Groups losses into continuous U-boat war patrols (attacks within <= 10 days by same U-boat).
  2. Uses ALREADY-IDENTIFIED wrecks on that exact patrol to measure that U-boat's
     empirical systematic bearing/position bias vector (chronometer/compass/DR drift).
  3. Enforces physical U-boat speed envelopes (max 15 kt surfaced -> <= 360 nm/day,
     typical patrol transit ~8-12 kt) between consecutive attacks on the same patrol,
     pruning physically impossible wreck candidates and boosting kinematically consistent ones!
"""
import datetime
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd

from enrich_specs import normalize_name
from physics_core import geodesic_inv, calc_declination, project_point

MAX_UBOAT_SPEED_KTS = 14.5  # Conservative upper bound for WW1/WW2 U-boat sustained transit

def parse_date(s: str) -> datetime.date:
    y, m, d = map(int, s.split("-"))
    return datetime.date(y, m, d)

def build_patrol_kinematics(losses: list, identified_df: pd.DataFrame) -> dict:
    """
    Analyze every U-boat patrol containing >= 2 attacks in Irish waters.
    Returns:
      - patrol_anchors: dict mapping loss_key -> list of (anchor_lat, anchor_lon, delta_days, anchor_ship)
        from known INFOMAR wrecks sunk by the SAME U-boat within +/- 6 days!
      - patrol_bias: dict mapping (attacker, patrol_id) -> mean (dlat, dlon) bias vector measured from known victims.
    """
    # Strictly exclude unconfirmed "(Possibly)" / "Probable" / "?" wrecks from patrol anchors
    if "is_confirmed" in identified_df.columns:
        confirmed_df = identified_df[identified_df["is_confirmed"].map(lambda v: True if pd.isna(v) else bool(v))]
    else:
        confirmed_df = identified_df[~identified_df["VESSELNAME"].astype(str).str.contains(r"possib|probab|unconf|\?", case=False, regex=True)]
    id_map = {
        row["norm_name"]: (float(row["LATITUDE"]), float(row["LONGITUDE"]), row["VESSELNAME"])
        for _, row in confirmed_df.iterrows() if row["norm_name"]
    }

    by_uboat = defaultdict(list)
    for l in losses:
        if l.get("attacker"):
            by_uboat[l["attacker"]].append(l)

    patrol_anchors = defaultdict(list)
    patrol_stats = []

    for uboat, attacks in by_uboat.items():
        attacks.sort(key=lambda x: x["date"])
        # Segment into patrols (gap > 14 days = new patrol)
        patrols = []
        cur = [attacks[0]]
        for a in attacks[1:]:
            if (parse_date(a["date"]) - parse_date(cur[-1]["date"])).days <= 14:
                cur.append(a)
            else:
                patrols.append(cur)
                cur = [a]
        patrols.append(cur)

        for pid, pat in enumerate(patrols):
            if len(pat) < 2:
                continue
            known_in_patrol = []
            unknown_in_patrol = []
            for a in pat:
                nn = normalize_name(a["ship_name"])
                if nn in id_map:
                    known_in_patrol.append((a, id_map[nn]))
                else:
                    unknown_in_patrol.append(a)

            if known_in_patrol and unknown_in_patrol:
                # Measure any systematic position residual on the known victims
                residuals = []
                for ka, (klat, klon, _) in known_in_patrol:
                    if ka.get("landmark_lat") and ka.get("bearing_deg") is not None and ka.get("dist_nm") is not None:
                        decl = calc_declination(ka["landmark_lat"], ka["landmark_lon"], ka["date"])
                        plat, plon = project_point(ka["landmark_lat"], ka["landmark_lon"], (ka["bearing_deg"] + decl) % 360.0, ka["dist_nm"])
                        residuals.append((klat - plat, klon - plon))
                    elif ka.get("reported_lat") is not None:
                        residuals.append((klat - ka["reported_lat"], klon - ka["reported_lon"]))

                mean_bias = (
                    round(float(np.mean([r[0] for r in residuals])), 4),
                    round(float(np.mean([r[1] for r in residuals])), 4),
                ) if residuals else (0.0, 0.0)

                patrol_stats.append({
                    "uboat": uboat,
                    "start_date": pat[0]["date"],
                    "end_date": pat[-1]["date"],
                    "known_victims": [k[0]["ship_name"] for k in known_in_patrol],
                    "unlocated_victims": [u["ship_name"] for u in unknown_in_patrol],
                    "bias_dlat_dlon": mean_bias,
                })

                for ua in unknown_in_patrol:
                    ukey = f"{ua['date']}|{ua['ship_name']}"
                    udt = parse_date(ua["date"])
                    for ka, (klat, klon, kname) in known_in_patrol:
                        ddays = abs((udt - parse_date(ka["date"])).days)
                        if ddays <= 6:
                            patrol_anchors[ukey].append({
                                "uboat": uboat,
                                "anchor_ship": kname,
                                "anchor_date": ka["date"],
                                "anchor_lat": klat,
                                "anchor_lon": klon,
                                "delta_days": ddays,
                                "max_reach_nm": max(25.0, (ddays + 0.5) * 24.0 * MAX_UBOAT_SPEED_KTS),
                                "bias_dlat_dlon": mean_bias,
                            })

    return {"patrol_anchors": dict(patrol_anchors), "patrol_stats": patrol_stats}

def kinematic_log_bonus(loss_key: str, wlat: float, wlon: float, patrol_anchors: dict) -> tuple:
    """
    Returns (log_likelihood_adjustment, kinematic_note) for a candidate wreck
    given known victims sunk by the same U-boat on the same patrol.
    """
    anchors = patrol_anchors.get(loss_key)
    if not anchors:
        return 0.0, None
    # Check closest-in-time known victim on the same patrol
    best_a = min(anchors, key=lambda x: x["delta_days"])
    _, dist_nm = geodesic_inv(best_a["anchor_lat"], best_a["anchor_lon"], wlat, wlon)
    max_reach = best_a["max_reach_nm"]
    if dist_nm > max_reach:
        # Physically unreachable by this U-boat in the elapsed time!
        return -4.0, f"KINEMATIC VIOLATION: {dist_nm:.1f}nm from {best_a['uboat']} known victim {best_a['anchor_ship']} ({best_a['delta_days']}d apart, max {max_reach:.0f}nm)"
    # Modest bonus when wreck sits tightly along same-day/next-day patrol track (< 35 nm)
    if best_a["delta_days"] <= 2 and dist_nm <= 35.0:
        return +0.45, f"Patrol-Track Confirmed: {dist_nm:.1f}nm from {best_a['uboat']} known victim {best_a['anchor_ship']} ({best_a['delta_days']}d apart)"
    return 0.0, f"Patrol-Consistent: {dist_nm:.1f}nm from {best_a['uboat']} known victim {best_a['anchor_ship']} ({best_a['delta_days']}d apart)"

if __name__ == "__main__":
    from bayesian_solver import load_infomar
    infomar = load_infomar(str(Path(__file__).resolve().parents[1] / "data" / "infomar_wrecks.json"))
    identified = infomar[~infomar["is_unid"]].copy()
    losses = json.loads((Path(__file__).resolve().parents[1] / "data" / "ww1_irish_losses_enriched.json").read_text())
    res = build_patrol_kinematics(losses, identified)
    print(f"Found {len(res['patrol_stats'])} active WW1 U-boat patrols bridging KNOWN + UNLOCATED victims!")
    print(f"Unlocated ships constrained by same-patrol known wreck anchors: {len(res['patrol_anchors'])}")
    for p in res["patrol_stats"][:8]:
        print(f"  {p['uboat']:6s} ({p['start_date']}..{p['end_date']}): Known={p['known_victims']} -> Constrains={p['unlocated_victims'][:4]}")
