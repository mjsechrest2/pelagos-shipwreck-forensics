#!/usr/bin/env python3
"""
Pelagos v5.1 — Audit-Hardened Adversarial Red-Team Verifier
Actively attempts to DISPROVE every shipwreck candidate before surfacing it:
  1. Competing-candidate separation check
  2. Morphometric plausibility + specification-tier check (penalizes type_prior-only & missing length)
  3. Spatial crowding risk (>=3 blocks A+, >=4 caps at B)
  4. Geomagnetic consistency audit
  5. High-profile registry-lag warning (> 8,000 GRT)
  6. Mandatory sonar inspection gating (missing CV penalized; blocks A+/A)
  7. Explicit UNRESOLVED / ABSTAIN disposition when evidence is insufficient
"""
from typing import Dict

def audit_attribution(a: dict, competing_ll_second: float, nearby_losses_6nm: int) -> dict:
    flags = []
    strengths = []
    penalty = 0

    margin = a["total_ll"] - competing_ll_second if competing_ll_second > -20 else 5.0
    if margin < 0.8:
        flags.append(f"TIGHT COMPETITION: Runner-up ship is only {margin:.2f} LL units behind")
        penalty += 2
    elif margin >= 2.0:
        strengths.append(f"Clean separation (+{margin:.1f} LL over runner-up)")

    lep = a.get("len_err_pct")
    if lep is not None:
        if abs(lep) <= 10.0:
            strengths.append(f"Tight hull length match ({lep:+.1f}%)")
        elif abs(lep) > 22.0:
            flags.append(f"MORPHOMETRIC TENSION: Sonar length differs by {lep:+.1f}% from expected hull")
            penalty += 2
    else:
        flags.append("No sonar length measurement available")
        penalty += 1

    if a.get("spec_confidence", "type_prior") == "type_prior":
        flags.append("SPEC UNCERTAINTY: Vessel dimensions rely on generic type prior only")
        penalty += 1

    if nearby_losses_6nm >= 4:
        flags.append(f"CROWDED GRAVEYARD: {nearby_losses_6nm} unlocated losses within 6 nm")
        penalty += 2
    elif nearby_losses_6nm == 3:
        flags.append(f"MODERATE CROWDING: {nearby_losses_6nm} unlocated losses within 6 nm")
        penalty += 1

    if a["best_mode"] == "magnetic_bearing" and a["log_bf_mag_true"] >= 2.0:
        strengths.append(f"Strong geomagnetic evidence (log BF = +{a['log_bf_mag_true']:.1f}, gain +{a['mag_gain_nm']:.1f} nm)")
    elif a["best_mode"] == "true_bearing" and a["log_bf_mag_true"] < -2.0:
        flags.append(f"Unrotated true bearing preferred over historical magnetic (log BF = {a['log_bf_mag_true']:.1f})")
        penalty += 1

    if (a.get("grt") or 0) >= 8000:
        flags.append("REGISTRY-LAG CHECK: Large famous vessel (>8,000 GRT) — verify if already located outside INFOMAR")
        penalty += 1

    k_note = a.get("kinematic_note")
    if k_note:
        if "VIOLATION" in k_note:
            flags.append(k_note)
            penalty += 3
        elif "Confirmed" in k_note:
            strengths.append(k_note)

    # Mandatory sonar inspection gating: missing sonar CV/relief inspection is explicitly penalized
    cv_ok = (a.get("cv_status") == "ok") or bool(a.get("morph_v5_checked"))
    cv = a.get("cv_state")
    if not cv_ok:
        flags.append("NO SONAR INSPECTION: Automated sonar CV / morphology check not completed")
        penalty += 2
    elif cv == "broken_in_two" and a.get("cause") in ("torpedoed", "mine"):
        strengths.append(f"Sonar CV confirms broken-in-two hull consistent with {a['cause']} strike")
    elif cv == "intact_hull":
        strengths.append("Sonar CV confirms cohesive intact hull")

    p_cal = a.get("calibrated_prob", a.get("global_posterior", 0.0))
    if penalty >= 4 or p_cal < 0.30:
        grade = "UNRESOLVED"
    elif penalty == 0 and p_cal >= 0.72 and len(strengths) >= 2 and cv_ok:
        grade = "A+"
    elif penalty <= 1 and p_cal >= 0.60 and cv_ok:
        grade = "A"
    elif penalty <= 2 and p_cal >= 0.45:
        grade = "B"
    elif penalty <= 3:
        grade = "C"
    else:
        grade = "FLAGGED"

    return {
        "red_team_grade": grade,
        "red_team_flags": flags,
        "red_team_strengths": strengths,
        "runner_up_margin_ll": round(margin, 2),
        "nearby_losses_6nm": nearby_losses_6nm,
    }
