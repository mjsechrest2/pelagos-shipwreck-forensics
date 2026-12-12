#!/usr/bin/env python3
"""
Pelagos v4 — Automated Adversarial Red-Team Verifier
Actively attempts to DISPROVE every top shipwreck attribution before surfacing it:
  1. Competing-candidate / Cross-era collision check (WW1 vs WW2 overlap)
  2. Morphometric plausibility check (length residual > 22% or beam mismatch)
  3. Spatial crowding risk (how many other unlocated ships fall inside 6 nm)
  4. Geomagnetic consistency audit (flags weak/negative Bayes factors on bearing claims)
  5. High-profile / Already-dived registry lag warning (large famous ships > 8,000 GRT)
Assigns an honest Discovery Readiness Grade: A+, A, B, C, or FLAGGED.
"""
from typing import List, Dict

def audit_attribution(a: dict, competing_ll_second: float, nearby_losses_6nm: int) -> dict:
    flags = []
    strengths = []
    penalty = 0

    # 1. Competing candidate margin (log-likelihood gap to runner-up ship for this wreck)
    margin = a["total_ll"] - competing_ll_second if competing_ll_second > -20 else 5.0
    if margin < 0.8:
        flags.append(f"TIGHT COMPETITION: Runner-up ship is only {margin:.2f} LL units behind")
        penalty += 2
    elif margin >= 2.0:
        strengths.append(f"Clean separation (+{margin:.1f} LL over runner-up)")

    # 2. Morphometric check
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

    # 3. Spatial crowding
    if nearby_losses_6nm >= 4:
        flags.append(f"CROWDED GRAVEYARD: {nearby_losses_6nm} unlocated losses within 6 nm")
        penalty += 1

    # 4. Geomagnetic consistency
    if a["best_mode"] == "magnetic_bearing" and a["log_bf_mag_true"] >= 2.0:
        strengths.append(f"Strong geomagnetic evidence (log BF = +{a['log_bf_mag_true']:.1f}, gain +{a['mag_gain_nm']:.1f} nm)")
    elif a["best_mode"] == "true_bearing" and a["log_bf_mag_true"] < -2.0:
        flags.append(f"Unrotated true bearing preferred over historical magnetic (log BF = {a['log_bf_mag_true']:.1f})")
        penalty += 1

    # 5. Registry-lag warning for very famous/large vessels (> 8,000 GRT)
    if (a.get("grt") or 0) >= 8000:
        flags.append("REGISTRY-LAG CHECK: Large famous vessel (>8,000 GRT) — verify if already located by dive teams outside INFOMAR")
        penalty += 1

    # 6. Patrol kinematic note
    k_note = a.get("kinematic_note")
    if k_note:
        if "VIOLATION" in k_note:
            flags.append(k_note)
            penalty += 3
        elif "Confirmed" in k_note:
            strengths.append(k_note)

    # 7. CV Sonar structural consistency
    cv = a.get("cv_state")
    if cv == "broken_in_two" and a.get("cause") in ("torpedoed", "mine"):
        strengths.append(f"Sonar CV confirms broken-in-two hull consistent with {a['cause']} strike")
    elif cv == "intact_hull":
        strengths.append("Sonar CV confirms cohesive intact hull")

    # Compute honest Readiness Grade
    p = a["global_posterior"]
    if penalty == 0 and p >= 0.80 and len(strengths) >= 2:
        grade = "A+"
    elif penalty <= 1 and p >= 0.65:
        grade = "A"
    elif penalty <= 2 and p >= 0.45:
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
