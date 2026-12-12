#!/usr/bin/env python3
"""
Pelagos v4 — Multi-Era WW2 (Sep 1939 - May 1945) Irish-Waters Loss Ingestion
Scrapes Wikipedia's monthly WW2 shipwreck lists + enriches exact GRT from
WW2 German U-boat Wikipedia tables (German submarine U-XXX).
Eliminates cross-era false positives and unlocks Battle of the Atlantic discoveries.
"""
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import requests

from ingest_losses import (
    HEADERS, LANDMARKS, COMPASS_32, COMPASS_PATTERN, LANDMARK_PATTERN,
    MONTHS, IRISH_KEYWORDS, extract_ship_info, clean_desc, parse_coord_tag,
    extract_templates, parse_item
)
from enrich_specs import normalize_name, grt_to_dimensions, fetch_wiki_batch, parse_uboat_victims_table

def fetch_ww2_month(year: int, month: str):
    title = f"List of shipwrecks in {month} {year}"
    url = "https://en.wikipedia.org/w/api.php"
    params = {
        "action": "query", "titles": title, "prop": "revisions",
        "rvprop": "content", "rvslots": "main", "format": "json"
    }
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=20)
        if r.status_code != 200:
            return []
        pages = r.json().get("query", {}).get("pages", {})
        page = next(iter(pages.values()))
        if "revisions" not in page:
            return []
        wikitext = page["revisions"][0]["slots"]["main"]["*"]
    except Exception:
        return []

    records = []
    current_day = 1
    month_num = MONTHS.index(month) + 1
    sections = re.split(r"(==\s*\d{1,2}\s+" + month + r"\s*==)", wikitext, flags=re.I)

    for sec in sections:
        dm = re.match(r"==\s*(\d{1,2})\s+" + month + r"\s*==", sec, flags=re.I)
        if dm:
            current_day = int(dm.group(1))
            continue
        tmpl_items = extract_templates(sec)
        for raw_ship, raw_flag, raw_desc in tmpl_items:
            rec = parse_item(raw_ship, raw_flag, raw_desc, year, month_num, current_day, title)
            if rec:
                rec["era"] = "WW2"
                records.append(rec)
        if not tmpl_items:
            for row in re.split(r"\n\|-", sec):
                lines = [ln.strip() for ln in row.split("\n") if ln.strip().startswith("|")]
                cells = []
                for ln in lines:
                    ln_c = ln.lstrip("|").strip()
                    if "||" in ln_c:
                        cells.extend([c.strip() for c in ln_c.split("||")])
                    else:
                        cells.append(ln_c)
                if len(cells) >= 3:
                    rec = parse_item(cells[0], cells[1], " ".join(cells[2:]), year, month_num, current_day, title)
                    if rec:
                        rec["era"] = "WW2"
                        records.append(rec)
    return records

def main():
    tasks = []
    for y in range(1939, 1946):
        for m in MONTHS:
            if y == 1939 and m in MONTHS[:8]:
                continue
            if y == 1945 and m in MONTHS[5:]:
                continue
            tasks.append((y, m))

    all_recs = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(fetch_ww2_month, y, m) for y, m in tasks]
        for fut in as_completed(futs):
            all_recs.extend(fut.result())

    # Enrich WW2 GRTs from Wikipedia "German submarine U-XXX" articles
    uboat_titles = sorted({f"German submarine {r['attacker']}" for r in all_recs if r.get("attacker")})
    batches = [uboat_titles[i:i+40] for i in range(0, len(uboat_titles), 40)]
    wiki_texts = {}
    with ThreadPoolExecutor(max_workers=8) as ex:
        for fut in as_completed([ex.submit(fetch_wiki_batch, b) for b in batches]):
            wiki_texts.update(fut.result())

    grt_map = {}
    for wt in wiki_texts.values():
        grt_map.update(parse_uboat_victims_table(wt))

    enriched = 0
    for r in all_recs:
        nn = normalize_name(r["ship_name"])
        grt = r.get("grt") or grt_map.get(nn)
        if grt and 15 <= grt <= 80000:
            est_l, est_b = grt_to_dimensions(grt, r.get("vessel_type", ""))
            r["grt"] = grt
            r["exact_length_m"] = est_l
            r["exact_beam_m"] = est_b
            r["spec_source"] = f"WW2 U-boat Table GRT ({grt:,} t)"
            r["spec_confidence"] = "grt_inferred"
            enriched += 1
        else:
            r["spec_confidence"] = "type_prior"

    all_recs.sort(key=lambda r: (r["date"], r["ship_name"]))
    out_path = Path("shipwreck_engine/data/ww2_irish_losses_enriched.json")
    out_path.write_text(json.dumps(all_recs, indent=2))
    print(f"WW2 Irish-waters losses scraped (Sep 1939 - May 1945): {len(all_recs)}")
    print(f"  With landmark+bearing: {sum(1 for r in all_recs if r['bearing_deg'] is not None)}")
    print(f"  With reported coords:  {sum(1 for r in all_recs if r['reported_lat'] is not None)}")
    print(f"  GRT-enriched via WW2 U-boat tables ({len(wiki_texts)}/{len(uboat_titles)} pages): {enriched}")

if __name__ == "__main__":
    main()
