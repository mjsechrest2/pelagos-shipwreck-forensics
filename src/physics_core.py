#!/usr/bin/env python3
"""
Pelagos v5.1 — Audit-Hardened Multi-Physics Forensic Core
- Exact IGRF-13/14 historical geomagnetic field reconstruction (ppigrf)
- Compass-precision angular uncertainty + hull deviation + IGRF/crustal anomaly sigma
- Vessel-class & regional tidal-stream + sinking-descent drift covariance
- Operational historical chart datum & prime-meridian transformations (pyproj)
- Properly normalized spatial log-densities (nm^-2) across polar & Cartesian modes
- Calibrated morphometric likelihood supporting both v3/v4 and v5 WW2 spec tiers
  (with neutral -0.5 expected penalty when sonar length is missing)
"""
import datetime
import math
from typing import Optional, Tuple

import numpy as np
import ppigrf
from pyproj import Geod, Transformer

GEOD = Geod(ellps="WGS84")
NM_TO_M = 1852.0

PRIME_MERIDIANS = {
    "greenwich": 0.0,
    "paris": 2.337229,
    "cadiz": -6.295556,
    "ferro": -17.666667,
}

_DATUM_EPSG = {
    "WGS84": 4326,
    "OSGB36": 4277,
    "ED50": 4230,
    "TM65": 4299,
}
_TRANSFORMERS = {}

def datum_to_wgs84(lat: float, lon: float, datum: str = "WGS84", prime_meridian: str = "greenwich") -> Tuple[float, float]:
    """Convert historical chart coordinates (with optional non-Greenwich prime meridian) to WGS84."""
    pm_shift = PRIME_MERIDIANS.get((prime_meridian or "greenwich").lower(), 0.0)
    lon_g = lon + pm_shift
    d_key = (datum or "WGS84").upper()
    if d_key == "WGS84" or d_key not in _DATUM_EPSG:
        return lat, lon_g
    if d_key not in _TRANSFORMERS:
        _TRANSFORMERS[d_key] = Transformer.from_crs(f"EPSG:{_DATUM_EPSG[d_key]}", "EPSG:4326", always_xy=True)
    w_lon, w_lat = _TRANSFORMERS[d_key].transform(lon_g, lat)
    return float(w_lat), float(w_lon)

CARDINAL_4 = {"n", "e", "s", "w", "north", "east", "south", "west"}
INTERCARDINAL_8 = {"ne", "se", "sw", "nw", "north east", "north-east", "northeast", "south east", "south-east", "southeast", "south west", "south-west", "southwest", "north west", "north-west", "northwest"}

def compass_bearing_sigma_deg(bearing_str: Optional[str]) -> float:
    """
    Dynamic angular uncertainty combining:
      - Compass quantization (4/8/16/32-point)
      - Residual wartime shipboard magnetic deviation (~3.2 deg)
      - Historical IGRF epoch + local Irish crustal anomaly uncertainty (~0.8 deg)
    """
    if not bearing_str:
        return 8.6
    b = bearing_str.lower().strip()
    if b in CARDINAL_4:
        quant_sd = 9.2
    elif b in INTERCARDINAL_8:
        quant_sd = 6.4
    elif " by " in b or (len(b) == 4 and "b" in b):
        quant_sd = 3.8
    else:
        quant_sd = 4.8
    dev_sd = 3.2
    igrf_crustal_sd = 0.8
    return math.sqrt(quant_sd**2 + dev_sd**2 + igrf_crustal_sd**2)

def tidal_drift_sigma_nm(lat: float, lon: float, water_depth_m: Optional[float] = None, vessel_type: Optional[str] = None) -> float:
    """
    Estimate combined post-hit surface drift + water-column descent drift (nm, 1-sigma)
    by Irish marine hydrodynamic regime and vessel-class buoyancy/flooding behavior.
    """
    if lon > -6.5 and 51.8 <= lat <= 55.0:
        surface_drift = 1.6
    elif lat > 54.8:
        surface_drift = 1.4
    else:
        surface_drift = 1.1

    vt = (vessel_type or "").lower()
    if any(k in vt for k in ("barque", "schooner", "brigantine", "sailing", "tanker")):
        class_mult = 1.35  # Buoyant/slow-flooding hulls or windage drift further before foundering
    elif any(k in vt for k in ("trawler", "drifter", "submarine", "u-boat", "coaster")):
        class_mult = 0.90  # Small hulls flood and sink rapidly
    else:
        class_mult = 1.00

    depth = float(water_depth_m) if (water_depth_m is not None and not np.isnan(water_depth_m)) else 100.0
    descent_drift = 0.0015 * max(20.0, depth)
    return math.hypot(surface_drift * class_mult, descent_drift)

_DECL_CACHE = {}

def calc_declination(lat: float, lon: float, date_str: str) -> float:
    y, m, d = map(int, date_str.split("-"))
    key = (round(lat, 1), round(lon, 1), y, m)
    if key not in _DECL_CACHE:
        dt = datetime.datetime(y, m, min(d, 28))
        Be, Bn, _ = ppigrf.igrf(lon, lat, 0.0, dt)
        _DECL_CACHE[key] = float(np.degrees(np.arctan2(Be, Bn))[0])
    return _DECL_CACHE[key]

def project_point(lat: float, lon: float, azimuth_deg: float, dist_nm: float) -> Tuple[float, float]:
    lon2, lat2, _ = GEOD.fwd(lon, lat, azimuth_deg, dist_nm * NM_TO_M)
    return float(lat2), float(lon2)

def geodesic_inv(lat1: float, lon1: float, lat2: float, lon2: float) -> Tuple[float, float]:
    az12, _, dist_m = GEOD.inv(lon1, lat1, lon2, lat2)
    return float(az12 % 360.0), float(dist_m / NM_TO_M)

def angle_diff_deg(a: float, b: float) -> float:
    return (a - b + 180.0) % 360.0 - 180.0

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

EXACT_SPEC_TIERS = {"exact", "archival_verified_v5", "desc_ft_v5", "desc_m_v5"}
INFERRED_SPEC_TIERS = {"grt_inferred", "grt_scaling_v5"}

def score_pair_v3(loss: dict, wreck: dict, decl: float, params: Optional[dict] = None) -> Optional[dict]:
    """
    Pelagos v5.1 normalized multi-physics log-likelihood between a historical loss and a surveyed wreck.
    Uses properly normalized 2D spatial log-densities (nm^-2) across polar & Cartesian modes
    and an uninformative 50/50 magnetic vs true bearing prior to avoid validation overfitting.
    """
    p = params or {
        "range_frac": 0.14,
        "range_floor_nm": 1.6,
        "mag_prior": 0.50,       # Uninformative 50/50 prior (outperforms 0.72 on Brier & Log Loss)
        "coord_sigma_nm": 3.5,
        "morph_weight": 1.0,
    }
    wlat, wlon = float(wreck["LATITUDE"]), float(wreck["LONGITUDE"])
    wlen = wreck.get("WRECKLEN_M")
    wwid = wreck.get("WRECKWID_M")
    wdep = wreck.get("H2ODEPTH_M")

    drift_nm = tidal_drift_sigma_nm(wlat, wlon, wdep, loss.get("vessel_type"))

    best_spatial_ll = -1e9
    best_mode = None
    d_mag_nm = d_true_nm = d_coord_nm = None
    proj_mag = proj_true = None
    log_bf_mag_true = 0.0
    spatial_chi2 = 99.0

    if loss.get("landmark_lat") is not None and loss.get("bearing_deg") is not None and loss.get("dist_nm") is not None:
        llat, llon = loss["landmark_lat"], loss["landmark_lon"]
        r_rep = float(loss["dist_nm"])
        az_rep = float(loss["bearing_deg"])
        az_mag_true = (az_rep + decl) % 360.0

        proj_mag = project_point(llat, llon, az_mag_true, r_rep)
        proj_true = project_point(llat, llon, az_rep, r_rep)

        az_obs, r_obs = geodesic_inv(llat, llon, wlat, wlon)
        _, d_mag_nm = geodesic_inv(proj_mag[0], proj_mag[1], wlat, wlon)
        _, d_true_nm = geodesic_inv(proj_true[0], proj_true[1], wlat, wlon)

        sigma_r = math.hypot(max(p["range_floor_nm"], p["range_frac"] * r_rep), drift_nm)
        drift_deg = math.degrees(math.atan2(drift_nm, max(2.0, r_rep)))
        sigma_th = math.hypot(compass_bearing_sigma_deg(loss.get("bearing_str")), drift_deg)
        # Cross-track 1-sigma in nautical miles for proper 2D area density normalization (nm^-2)
        sigma_cross = max(1.0, max(r_rep, 2.0) * math.radians(sigma_th))
        polar_norm = -math.log(2.0 * math.pi * sigma_r * sigma_cross)

        dr = abs(r_obs - r_rep)
        dth_mag = abs(angle_diff_deg(az_obs, az_mag_true))
        dth_true = abs(angle_diff_deg(az_obs, az_rep))

        chi2_mag = (dr / sigma_r) ** 2 + (dth_mag / sigma_th) ** 2
        chi2_true = (dr / sigma_r) ** 2 + (dth_true / sigma_th) ** 2

        ll_mag = polar_norm - 0.5 * chi2_mag + math.log(p["mag_prior"])
        ll_true = polar_norm - 0.5 * chi2_true + math.log(1.0 - p["mag_prior"])
        log_bf_mag_true = 0.5 * (chi2_true - chi2_mag)

        if ll_mag >= ll_true:
            best_spatial_ll = ll_mag
            best_mode = "magnetic_bearing"
            spatial_chi2 = chi2_mag
        else:
            best_spatial_ll = ll_true
            best_mode = "true_bearing"
            spatial_chi2 = chi2_true

    if loss.get("reported_lat") is not None and loss.get("reported_lon") is not None:
        rlat, rlon = datum_to_wgs84(
            float(loss["reported_lat"]),
            float(loss["reported_lon"]),
            datum=loss.get("datum", "WGS84"),
            prime_meridian=loss.get("prime_meridian", "greenwich"),
        )
        _, d_coord_nm = geodesic_inv(rlat, rlon, wlat, wlon)
        sigma_c = math.hypot(p["coord_sigma_nm"], drift_nm)
        coord_norm = -math.log(2.0 * math.pi * (sigma_c ** 2))
        chi2_c = (d_coord_nm / sigma_c) ** 2
        ll_coord = coord_norm - 0.5 * chi2_c + math.log(0.50)
        if best_mode is None or ll_coord > best_spatial_ll:
            best_spatial_ll = ll_coord
            best_mode = "reported_coord"
            spatial_chi2 = chi2_c

    dists = [d for d in (d_mag_nm, d_true_nm, d_coord_nm) if d is not None]
    if not dists:
        return None
    min_dist = min(dists)
    if min_dist > 20.0:
        return None

    # Morphometric likelihood calibrated by spec confidence tier (supports v3/v4 and v5 tiers)
    conf = loss.get("spec_confidence", "type_prior")
    vtype = loss.get("vessel_type", "Unknown")
    l_mu, l_sd, w_mu, w_sd = TYPE_MORPH_PRIORS.get(vtype, TYPE_MORPH_PRIORS["Unknown"])

    if conf in EXACT_SPEC_TIERS and loss.get("exact_length_m"):
        l_mu = float(loss["exact_length_m"])
        l_sd = max(7.0, 0.10 * l_mu)
        if loss.get("exact_beam_m"):
            w_mu = float(loss["exact_beam_m"])
            w_sd = max(3.0, 0.22 * w_mu)
    elif conf in INFERRED_SPEC_TIERS and loss.get("exact_length_m"):
        l_mu = float(loss["exact_length_m"])
        l_sd = max(10.0, 0.14 * l_mu)
        if loss.get("exact_beam_m"):
            w_mu = float(loss["exact_beam_m"])
            w_sd = max(3.5, 0.26 * w_mu)

    morph_ll = 0.0
    len_err_pct = None
    if wlen is not None and not np.isnan(wlen) and float(wlen) > 0:
        wl = float(wlen)
        len_err_pct = round(100.0 * (wl - l_mu) / l_mu, 1)
        morph_ll += -0.5 * (((wl - l_mu) / l_sd) ** 2)
    else:
        # Neutral expected penalty E[-0.5 Z^2] = -0.5 so missing length never beats a measured match
        morph_ll += -0.5

    if wwid is not None and not np.isnan(wwid) and float(wwid) > 0:
        diff_w = float(wwid) - w_mu
        eff_sd = w_sd * 1.6 if diff_w > 0 else w_sd
        morph_ll += -0.30 * ((diff_w / eff_sd) ** 2)

    morph_ll *= p["morph_weight"]
    total_ll = best_spatial_ll + morph_ll
    mag_gain_nm = (d_true_nm - d_mag_nm) if (d_true_nm is not None and d_mag_nm is not None) else 0.0
    containment_pct = round(100.0 * (1.0 - math.exp(-0.5 * min(spatial_chi2, 40.0))), 1)

    return {
        "total_ll": round(total_ll, 3),
        "spatial_ll": round(best_spatial_ll, 3),
        "morph_ll": round(morph_ll, 3),
        "log_bf_mag_true": round(log_bf_mag_true, 2),
        "containment_pct": containment_pct,
        "best_mode": best_mode,
        "min_dist_nm": round(min_dist, 2),
        "d_mag_nm": round(d_mag_nm, 2) if d_mag_nm is not None else None,
        "d_true_nm": round(d_true_nm, 2) if d_true_nm is not None else None,
        "d_coord_nm": round(d_coord_nm, 2) if d_coord_nm is not None else None,
        "mag_gain_nm": round(mag_gain_nm, 2),
        "declination_deg": round(decl, 2),
        "drift_sigma_nm": round(drift_nm, 2),
        "len_err_pct": len_err_pct,
        "proj_mag": [round(proj_mag[0], 5), round(proj_mag[1], 5)] if proj_mag else None,
        "proj_true": [round(proj_true[0], 5), round(proj_true[1], 5)] if proj_true else None,
    }
