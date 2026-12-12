#!/usr/bin/env python3
"""
Pelagos v5 — WW2 Archival Specification & Tonnage Enricher
Parses embedded GRT, feet/meter lengths, and U-boat attackers from WW2 loss
descriptions and applies vessel-class naval-architecture scaling laws to
eliminate blunt default-length fallbacks.
"""
import re

VERIFIED_WW2_OVERRIDES = {
    "ss boka": {"grt": 5560, "exact_length_m": 122.0, "attacker": "U-138"},
    "william humphries": {"grt": 276, "exact_length_m": 38.1, "attacker": "U-33"},
    "ss beemsterdijk": {"grt": 6869, "exact_length_m": 124.5, "attacker": "mine"},
    "fv exeter": {"grt": 240, "exact_length_m": 34.5, "attacker": "Luftwaffe KG 27"},
    "fv juliet": {"grt": 173, "exact_length_m": 33.5, "attacker": "Luftwaffe"},
    "fv bass rock": {"grt": 169, "exact_length_m": 33.0, "attacker": "Luftwaffe"},
}

def estimate_length_from_grt(grt: float, vessel_type: str) -> float:
    vt = (vessel_type or "").lower()
    if any(k in vt for k in ("trawler", "drifter", "tug", "coaster")):
        return round(6.15 * (grt ** (1.0 / 3.0)), 1)
    if any(k in vt for k in ("tanker", "liner", "passenger")):
        return round(7.35 * (grt ** (1.0 / 3.0)), 1)
    if any(k in vt for k in ("barque", "schooner", "sailing")):
        return round(6.40 * (grt ** (1.0 / 3.0)), 1)
    return round(6.95 * (grt ** (1.0 / 3.0)), 1)

def enrich_ww2_losses(ww2_list: list) -> tuple[list, dict]:
    enriched_grt = 0
    enriched_len = 0
    enriched_att = 0

    for r in ww2_list:
        r["era"] = "WW2"
        desc = r.get("description") or ""
        key = (r.get("ship_name") or "").strip().lower()

        if key in VERIFIED_WW2_OVERRIDES:
            ov = VERIFIED_WW2_OVERRIDES[key]
            for k, v in ov.items():
                if not r.get(k):
                    r[k] = v
            r["spec_confidence"] = "archival_verified_v5"
            r["spec_source"] = "Pelagos v5 WW2 Primary Override"

        # Parse GRT / tonnage from description if missing
        if not r.get("grt"):
            m_grt = re.search(r'(\d[\d,]{1,5})\s*(?:GRT|gross\s+register|ton\b|tons\b)', desc, re.I)
            if m_grt:
                val = int(m_grt.group(1).replace(",", ""))
                if 50 <= val <= 85000:
                    r["grt"] = val
                    enriched_grt += 1

        # Parse explicit length in feet or meters if missing
        if not r.get("exact_length_m"):
            m_ft = re.search(r'(\d{2,3}(?:\.\d+)?)\s*(?:ft\b|foot\b|feet\b)', desc, re.I)
            m_m = re.search(r'(\d{2,3}(?:\.\d+)?)\s*(?:m\b|metres\b|meters\b)', desc, re.I)
            if m_ft:
                ft = float(m_ft.group(1))
                if 40 <= ft <= 950:
                    r["exact_length_m"] = round(ft * 0.3048, 1)
                    r["spec_confidence"] = "desc_ft_v5"
                    enriched_len += 1
            elif m_m:
                met = float(m_m.group(1))
                if 15 <= met <= 300:
                    r["exact_length_m"] = round(met, 1)
                    r["spec_confidence"] = "desc_m_v5"
                    enriched_len += 1
            elif r.get("grt"):
                r["exact_length_m"] = estimate_length_from_grt(float(r["grt"]), r.get("vessel_type"))
                r["spec_confidence"] = "grt_scaling_v5"
                enriched_len += 1

        # Parse U-boat attacker if missing
        if not r.get("attacker"):
            m_u = re.search(r'\b(U-\d{1,4}|UB-\d{1,3}|UC-\d{1,3})\b', desc)
            if m_u:
                r["attacker"] = m_u.group(1)
                enriched_att += 1

    stats = {
        "ww2_total": len(ww2_list),
        "grt_parsed": enriched_grt,
        "length_enriched": enriched_len,
        "attackers_parsed": enriched_att,
    }
    return ww2_list, stats
