#!/usr/bin/env python3
"""
Pelagos Shipwreck Attribution Engine
Combines:
1. Historical IGRF geomagnetic field reconstruction (ppigrf) for exact sinking date
2. Anisotropic range-bearing polar error modeling on WGS84 ellipsoid (pyproj)
3. Dual-hypothesis spatial inference (Magnetic vs. True bearing + Reported Lat/Lon)
4. Vessel morphometric priors vs. INFOMAR multibeam sonar dimensions
5. Global 1-to-1 bipartite assignment (Hungarian algorithm) + Bayesian posteriors
6. Empirical calibration against already-identified INFOMAR wrecks
"""
import datetime
import json
import math
import re
from pathlib import Path

import numpy as np
import pandas as pd
import ppigrf
from pyproj import Geod
from scipy.optimize import linear_sum_assignment

GEOD = Geod(ellps="WGS84")
NM_TO_M = 1852.0

# Typical WW1 vessel length (meters) & beam (meters) priors (mean, std) by type
TYPE_MORPH_PRIORS = {
    "ocean liner": (155.0, 35.0, 19.0, 4.5),
    "passenger ship": (125.0, 30.0, 16.5, 4.0),
    "liner": (145.0, 35.0, 18.0, 4.0),
    "tanker": (118.0, 22.0, 15.5, 3.0),
    "cargo ship": (105.0, 25.0, 15.0, 3.5),
    "steamer": (95.0, 28.0, 14.0, 3.5),
    "collier": (85.0, 20.0, 13.0, 3.0),
    "coaster": (55.0, 15.0, 9.5, 2.5),
    "destroyer": (85.0, 15.0, 8.5, 1.5),
    "cruiser": (135.0, 25.0, 16.0, 3.0),
    "sloop": (78.0, 10.0, 10.0, 1.5),
    "minesweeper": (55.0, 18.0, 9.0, 2.5),
    "submarine": (60.0, 15.0, 6.5, 1.5),
    "u-boat": (60.0, 15.0, 6.5, 1.5),
    "trawler": (36.0, 8.0, 7.0, 1.5),
    "drifter": (28.0, 6.0, 6.0, 1.5),
    "fishing vessel": (26.0, 8.0, 6.0, 2.0),
    "schooner": (35.0, 12.0, 7.5, 2.0),
    "barque": (68.0, 18.0, 11.5, 2.5),
    "brigantine": (38.0, 10.0, 8.0, 2.0),
    "sailing vessel": (45.0, 20.0, 9.0, 3.0),
    "tug": (32.0, 8.0, 7.0, 1.5),
    "barge": (35.0, 12.0, 7.5, 2.0),
    "Unknown": (90.0, 35.0, 14.0, 5.0),
}

def normalize_name(name: str) -> str:
    if not name:
        return ""
    s = str(name).lower().strip()
    # Strip prefixes
    s = re.sub(r"^(?:ss|s\.s\.|hms|h\.m\.s\.|rms|r\.m\.s\.|hmhs|hmt|mv|m\.v\.|sv|sy|sms|sm|uss|ps|ts|tss|steamship|barque|schooner)\s+", "", s)
    s = re.sub(r"\([^)]*\)", "", s)
    s = re.sub(r"[^a-z0-9]", "", s)
    return s

def calc_declination(lat: float, lon: float, date_str: str) -> float:
    """Exact historical IGRF magnetic declination in degrees (East positive, West negative)."""
    y, m, d = map(int, date_str.split("-"))
    dt = datetime.datetime(y, m, d)
    Be, Bn, _ = ppigrf.igrf(lon, lat, 0.0, dt)
    return float(np.degrees(np.arctan2(Be, Bn))[0])

def project_point(lat: float, lon: float, azimuth_deg: float, dist_nm: float):
    """WGS84 forward geodesic projection."""
    lon2, lat2, _ = GEOD.fwd(lon, lat, azimuth_deg, dist_nm * NM_TO_M)
    return lat2, lon2

def geodesic_inv(lat1: float, lon1: float, lat2: float, lon2: float):
    """Returns (forward_azimuth_deg 0..360, distance_nm)."""
    az12, _, dist_m = GEOD.inv(lon1, lat1, lon2, lat2)
    return az12 % 360.0, dist_m / NM_TO_M

def angle_diff_deg(a: float, b: float) -> float:
    """Shortest signed angular difference in degrees (-180..180)."""
    return (a - b + 180.0) % 360.0 - 180.0

def load_infomar(path: str):
    data = json.loads(Path(path).read_text())
    rows = [f["attributes"] for f in data["features"]]
    df = pd.DataFrame(rows)
    def is_unid(v):
        if v is None or pd.isna(v):
            return True
        s = str(v).strip().lower()
        return s in ("", "unknown", "unidentified", "none", "n/a", "null") or "unknown" in s or "unidentified" in s
    df["is_unid"] = df["VESSELNAME"].apply(is_unid)
    df["norm_name"] = df["VESSELNAME"].apply(normalize_name)
    return df

def score_pair(loss: dict, wreck: pd.Series, decl: float):
    """
    Compute multi-hypothesis log-likelihood score between historical loss and surveyed wreck.
    Returns dict with detailed physics/morphometric breakdown.
    """
    wlat, wlon = float(wreck["LATITUDE"]), float(wreck["LONGITUDE"])
    wlen = wreck["WRECKLEN_M"]
    wwid = wreck["WRECKWID_M"]

    # 1. Spatial Hypotheses
    best_spatial_ll = -1e9
    best_mode = None
    d_mag_nm = None
    d_true_nm = None
    d_coord_nm = None
    proj_mag = None
    proj_true = None

    if loss["landmark_lat"] is not None and loss["bearing_deg"] is not None and loss["dist_nm"] is not None:
        llat, llon = loss["landmark_lat"], loss["landmark_lon"]
        r_rep = loss["dist_nm"]
        az_rep = loss["bearing_deg"]
        az_mag_true = (az_rep + decl) % 360.0  # Convert historical magnetic bearing -> True bearing

        proj_mag = project_point(llat, llon, az_mag_true, r_rep)
        proj_true = project_point(llat, llon, az_rep, r_rep)

        az_obs, r_obs = geodesic_inv(llat, llon, wlat, wlon)
        _, d_mag_nm = geodesic_inv(proj_mag[0], proj_mag[1], wlat, wlon)
        _, d_true_nm = geodesic_inv(proj_true[0], proj_true[1], wlat, wlon)

        # Anisotropic polar error model (range sigma grows with distance; bearing sigma ~7 deg)
        sigma_r = max(1.8, 0.14 * r_rep)
        sigma_th = 7.5  # degrees (compass rounding + deviation + sighting error)

        # Magnetic hypothesis likelihood (slightly higher prior 0.65 for WW1 landmark bearings)
        dth_mag = abs(angle_diff_deg(az_obs, az_mag_true))
        dr = abs(r_obs - r_rep)
        ll_mag = -0.5 * ((dr / sigma_r) ** 2 + (dth_mag / sigma_th) ** 2) + math.log(0.65)

        # True-bearing hypothesis likelihood
        dth_true = abs(angle_diff_deg(az_obs, az_rep))
        ll_true = -0.5 * ((dr / sigma_r) ** 2 + (dth_true / sigma_th) ** 2) + math.log(0.35)

        if ll_mag >= ll_true:
            best_spatial_ll = ll_mag
            best_mode = "magnetic_bearing"
        else:
            best_spatial_ll = ll_true
            best_mode = "true_bearing"

    if loss["reported_lat"] is not None and loss["reported_lon"] is not None:
        _, d_coord_nm = geodesic_inv(loss["reported_lat"], loss["reported_lon"], wlat, wlon)
        # Reported lat/lon typically has ~3.5 nm dead-reckoning sigma
        sigma_coord = 3.5
        ll_coord = -0.5 * ((d_coord_nm / sigma_coord) ** 2) + math.log(0.50)
        # If we also had a bearing, combine evidence modestly or take best mode
        if best_mode is None or ll_coord > best_spatial_ll:
            best_spatial_ll = ll_coord
            best_mode = "reported_coord"

    # Quick spatial cutoff: ignore pairs with terrible spatial fit
    min_dist = min(d for d in (d_mag_nm, d_true_nm, d_coord_nm) if d is not None)
    if min_dist > 18.0:
        return None

    # 2. Morphometric Likelihood (length & width vs vessel type prior)
    vtype = loss.get("vessel_type", "Unknown")
    l_mu, l_sd, w_mu, w_sd = TYPE_MORPH_PRIORS.get(vtype, TYPE_MORPH_PRIORS["Unknown"])

    # If exact length was enriched, use tight sigma (accounting for ~12% hull break/burial)
    if loss.get("exact_length_m"):
        l_mu = loss["exact_length_m"]
        l_sd = max(10.0, 0.14 * l_mu)
    if loss.get("exact_beam_m"):
        w_mu = loss["exact_beam_m"]
        w_sd = max(3.5, 0.25 * w_mu)  # Collapsed hulls widen on seabed

    morph_ll = 0.0
    if pd.notna(wlen) and float(wlen) > 0:
        morph_ll += -0.5 * (((float(wlen) - l_mu) / l_sd) ** 2)
    if pd.notna(wwid) and float(wwid) > 0:
        # Wrecks often spread wider after collapse; penalize being much narrower more than wider
        diff_w = float(wwid) - w_mu
        eff_sd = w_sd * 1.4 if diff_w > 0 else w_sd
        morph_ll += -0.35 * ((diff_w / eff_sd) ** 2)

    total_ll = best_spatial_ll + morph_ll
    mag_gain_nm = (d_true_nm - d_mag_nm) if (d_true_nm is not None and d_mag_nm is not None) else 0.0

    return {
        "total_ll": round(total_ll, 3),
        "spatial_ll": round(best_spatial_ll, 3),
        "morph_ll": round(morph_ll, 3),
        "best_mode": best_mode,
        "min_dist_nm": round(min_dist, 2),
        "d_mag_nm": round(d_mag_nm, 2) if d_mag_nm is not None else None,
        "d_true_nm": round(d_true_nm, 2) if d_true_nm is not None else None,
        "d_coord_nm": round(d_coord_nm, 2) if d_coord_nm is not None else None,
        "mag_gain_nm": round(mag_gain_nm, 2),
        "declination_deg": round(decl, 2),
        "proj_mag": [round(proj_mag[0], 5), round(proj_mag[1], 5)] if proj_mag else None,
        "proj_true": [round(proj_true[0], 5), round(proj_true[1], 5)] if proj_true else None,
    }

def run_validation(losses, identified_df):
    """Benchmark our magnetic declination model against ALREADY IDENTIFIED INFOMAR wrecks."""
    id_map = {row["norm_name"]: row for _, row in identified_df.iterrows() if row["norm_name"]}
    results = []
    for loss in losses:
        nn = normalize_name(loss["ship_name"])
        if nn in id_map and loss["bearing_deg"] is not None and loss["landmark_lat"] is not None:
            w = id_map[nn]
            decl = calc_declination(loss["landmark_lat"], loss["landmark_lon"], loss["date"])
            sc = score_pair(loss, w, decl)
            if sc and sc["d_mag_nm"] is not None and sc["d_true_nm"] is not None:
                results.append({
                    "ship": loss["ship_name"],
                    "date": loss["date"],
                    "landmark": loss["landmark"],
                    "dist_nm": loss["dist_nm"],
                    "bearing": loss["bearing_str"],
                    "decl_deg": sc["declination_deg"],
                    "d_mag_nm": sc["d_mag_nm"],
                    "d_true_nm": sc["d_true_nm"],
                    "d_coord_nm": sc["d_coord_nm"],
                    "mag_improved": sc["d_mag_nm"] < sc["d_true_nm"],
                    "mag_gain_nm": sc["mag_gain_nm"],
                })
    return results

def main():
    infomar = load_infomar("shipwreck_engine/data/infomar_wrecks.json")
    losses = json.loads(Path("shipwreck_engine/data/ww1_irish_losses.json").read_text())

    identified = infomar[~infomar["is_unid"]].copy()
    unidentified = infomar[infomar["is_unid"]].copy().reset_index(drop=True)

    # 1. Empirical Validation on Known Wrecks
    val = run_validation(losses, identified)
    print(f"=== VALIDATION BENCHMARK ({len(val)} known WW1 wrecks with landmark bearings) ===")
    if val:
        vdf = pd.DataFrame(val)
        print(f"  Magnetic declination improved accuracy on: {vdf['mag_improved'].sum()}/{len(vdf)} ({100*vdf['mag_improved'].mean():.1f}%)")
        print(f"  Median error (Magnetic-corrected): {vdf['d_mag_nm'].median():.2f} nm vs (Unrotated True): {vdf['d_true_nm'].median():.2f} nm")
        print(vdf[["ship", "date", "landmark", "dist_nm", "bearing", "d_mag_nm", "d_true_nm", "mag_gain_nm"]].head(10).to_string(index=False))

    # 2. Filter out already-identified ships from loss list
    known_names = set(identified["norm_name"].dropna())
    unlocated_losses = [l for l in losses if normalize_name(l["ship_name"]) not in known_names]
    print(f"\n=== GLOBAL BIPARTITE SOLVER ===")
    print(f"  Unlocated WW1 losses: {len(unlocated_losses)} | Unidentified INFOMAR wrecks: {len(unidentified)}")

    # Precompute declinations
    decls = []
    for l in unlocated_losses:
        lat = l["landmark_lat"] if l["landmark_lat"] is not None else l["reported_lat"]
        lon = l["landmark_lon"] if l["landmark_lon"] is not None else l["reported_lon"]
        decls.append(calc_declination(lat, lon, l["date"]))

    # Build sparse candidate matrix & cost matrix for Hungarian assignment
    NULL_LL = -6.5  # Threshold below which leaving unmatched is preferred over forcing a bad match
    n_L = len(unlocated_losses)
    n_W = len(unidentified)
    score_grid = np.full((n_L, n_W), NULL_LL, dtype=float)
    pair_details = {}

    for i, loss in enumerate(unlocated_losses):
        for j in range(n_W):
            sc = score_pair(loss, unidentified.iloc[j], decls[i])
            if sc is not None and sc["total_ll"] > NULL_LL:
                score_grid[i, j] = sc["total_ll"]
                pair_details[(i, j)] = sc

    # Augment cost matrix with dummy "unmatched" columns so Hungarian never forces weak matches
    # Cost = -score_grid; dummy match has cost = -NULL_LL
    cost = np.full((n_L, n_W + n_L), -NULL_LL, dtype=float)
    cost[:, :n_W] = -score_grid

    row_ind, col_ind = linear_sum_assignment(cost)

    assignments = []
    for i, j in zip(row_ind, col_ind):
        if j < n_W and (i, j) in pair_details:
            sc = pair_details[(i, j)]
            # Compute Bayesian posterior P(ship i | wreck j) over all competing ships + null
            col_scores = score_grid[:, j]
            # Log-sum-exp with null hypothesis
            all_ll = np.append(col_scores[col_scores > NULL_LL], NULL_LL)
            max_ll = np.max(all_ll)
            denom = np.sum(np.exp(all_ll - max_ll))
            posterior = float(np.exp(sc["total_ll"] - max_ll) / denom)

            w = unidentified.iloc[j]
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
                "wiki_title": l["wiki_title"],
                "date": l["date"],
                "flag": l["flag"],
                "vessel_type": l["vessel_type"],
                "cause": l["cause"],
                "attacker": l["attacker"],
                "uboat_url": l["uboat_url"],
                "landmark": l["landmark"],
                "dist_nm": l["dist_nm"],
                "bearing_str": l["bearing_str"],
                "reported_lat": l["reported_lat"],
                "reported_lon": l["reported_lon"],
                "description": l["description"],
                "posterior_prob": round(posterior, 3),
                **sc,
            })

    assignments.sort(key=lambda x: (x["total_ll"], x["posterior_prob"]), reverse=True)
    out = {
        "validation_summary": val,
        "total_unlocated_losses": n_L,
        "total_unidentified_wrecks": n_W,
        "total_assignments": len(assignments),
        "assignments": assignments,
    }
    Path("shipwreck_engine/data/pelagos_v1_results.json").write_text(json.dumps(out, indent=2))

    print(f"  Global optimal matches found (above threshold): {len(assignments)}")
    print("\n=== TOP 20 HIGHEST-CONFIDENCE NEW SHIPWRECK ATTRIBUTIONS ===")
    adf = pd.DataFrame(assignments[:20])
    cols = ["ship_name", "date", "wreck_id", "wreck_len_m", "wreck_depth_m", "best_mode", "min_dist_nm", "mag_gain_nm", "posterior_prob", "total_ll"]
    print(adf[cols].to_string(index=False))

    # Highlight Vedamore-class magnetic breakthroughs (where magnetic rotation gained > 2 nm)
    mag_wins = [a for a in assignments if a["best_mode"] == "magnetic_bearing" and a["mag_gain_nm"] >= 2.0]
    mag_wins.sort(key=lambda x: x["total_ll"], reverse=True)
    print(f"\n=== TOP 'MAGNETIC BREAKTHROUGH' MATCHES (Magnetic Rotation Gained >= 2.0 nm: {len(mag_wins)} found) ===")
    if mag_wins:
        mdf = pd.DataFrame(mag_wins[:15])
        cols_m = ["ship_name", "date", "landmark", "dist_nm", "bearing_str", "wreck_id", "wreck_len_m", "d_mag_nm", "d_true_nm", "mag_gain_nm", "posterior_prob"]
        print(mdf[cols_m].to_string(index=False))

if __name__ == "__main__":
    main()
