#!/usr/bin/env python3
"""
Pelagos Shipwreck Attribution Engine - Historical Loss Ingestion v2
Fetches and parses WW1 (Aug 1914 - Nov 1918) shipwrecks in Irish waters from
Wikipedia's structured monthly shipwreck lists via the MediaWiki API.
Handles both {{shipwreck list item}} templates and wikitable rows.
"""
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
}

# Comprehensive gazetteer of Irish & Celtic/Irish Sea navigational landmarks (WGS84)
LANDMARKS = {
    "fastnet rock": (51.3889, -9.6033, "Fastnet Rock"),
    "fastnet": (51.3889, -9.6033, "Fastnet Rock"),
    "old head of kinsale": (51.6042, -8.5333, "Old Head of Kinsale"),
    "kinsale": (51.6042, -8.5333, "Old Head of Kinsale"),
    "galley head": (51.5297, -8.9522, "Galley Head"),
    "daunt rock": (51.7167, -8.2583, "Daunt Rock Lightship"),
    "daunt": (51.7167, -8.2583, "Daunt Rock Lightship"),
    "ballycotton island": (51.8258, -7.9844, "Ballycotton Island"),
    "ballycotton": (51.8258, -7.9844, "Ballycotton Island"),
    "mine head": (51.9922, -7.5858, "Mine Head"),
    "hook head": (52.1239, -6.9297, "Hook Head"),
    "coningbeg lightship": (52.0367, -6.6550, "Coningbeg Lightship"),
    "coningbeg": (52.0367, -6.6550, "Coningbeg Lightship"),
    "saltee islands": (52.1167, -6.6167, "Saltee Islands"),
    "saltee": (52.1167, -6.6167, "Saltee Islands"),
    "barrels rock": (52.1117, -6.4100, "Barrels Rock Lightship"),
    "tuskar rock": (52.2031, -6.2072, "Tuskar Rock"),
    "tuskar": (52.2031, -6.2072, "Tuskar Rock"),
    "lucifer shoals": (52.3550, -6.1550, "Lucifer Shoals Lightship"),
    "lucifer": (52.3550, -6.1550, "Lucifer Shoals Lightship"),
    "blackwater bank": (52.4500, -6.0833, "Blackwater Bank Lightship"),
    "arklow lightship": (52.7167, -5.9500, "Arklow Lightship"),
    "arklow": (52.7167, -5.9500, "Arklow Lightship"),
    "codling bank": (53.0583, -5.7417, "Codling Bank Lightship"),
    "codling": (53.0583, -5.7417, "Codling Bank Lightship"),
    "kish lightship": (53.3117, -5.9250, "Kish Lightship"),
    "kish": (53.3117, -5.9250, "Kish Lightship"),
    "rockabill": (53.5972, -6.0044, "Rockabill"),
    "st john's point": (54.2267, -5.6583, "St John's Point"),
    "south rock lightship": (54.4050, -5.3667, "South Rock Lightship"),
    "south rock": (54.4050, -5.3667, "South Rock Lightship"),
    "skulmartin lightship": (54.5417, -5.4250, "Skulmartin Lightship"),
    "skulmartin": (54.5417, -5.4250, "Skulmartin Lightship"),
    "mew island": (54.6989, -5.5133, "Mew Island"),
    "copeland islands": (54.6950, -5.5250, "Copeland Islands"),
    "copeland": (54.6950, -5.5250, "Copeland Islands"),
    "maidens": (54.9292, -5.7275, "The Maidens"),
    "rathlin island": (55.3014, -6.2806, "Rathlin Island"),
    "rathlin": (55.3014, -6.2806, "Rathlin Island"),
    "inistrahull": (55.4342, -7.2439, "Inishtrahull"),
    "inishtrahull": (55.4342, -7.2439, "Inishtrahull"),
    "malin head": (55.3833, -7.3722, "Malin Head"),
    "tory island": (55.2633, -8.2483, "Tory Island"),
    "aranmore": (55.0150, -8.5583, "Aranmore"),
    "eagle island": (54.2833, -10.0917, "Eagle Island"),
    "blackrock": (54.0683, -10.3200, "Blackrock (Mayo)"),
    "slyne head": (53.4000, -10.2333, "Slyne Head"),
    "loop head": (52.5608, -9.9319, "Loop Head"),
    "tearaght": (52.0758, -10.6606, "Tearaght Island"),
    "blasket": (52.0950, -10.5300, "Blasket Islands"),
    "skelligs": (51.7711, -10.5406, "Skelligs"),
    "skellig": (51.7711, -10.5406, "Skelligs"),
    "bull rock": (51.5922, -10.3008, "Bull Rock"),
    "mizen head": (51.4500, -9.8194, "Mizen Head"),
    "brow head": (51.4417, -9.7667, "Brow Head"),
    "smalls": (51.7217, -5.6683, "Smalls Lighthouse"),
    "south stack": (53.3067, -4.6983, "South Stack"),
    "bardsey": (52.7500, -4.7983, "Bardsey Island"),
    "calf of man": (54.0533, -4.8250, "Calf of Man"),
    "chicken rock": (54.0383, -4.8383, "Chicken Rock"),
    "queenstown": (51.8490, -8.2940, "Queenstown (Cobh)"),
    "waterford": (52.1239, -6.9297, "Waterford / Hook Head"),
    "dublin": (53.3440, -6.1500, "Dublin Bay"),
    "belfast": (54.6989, -5.5133, "Belfast Lough"),
    "lough swilly": (55.2800, -7.5200, "Lough Swilly"),
}

COMPASS_32 = {
    "north": 0.0, "n": 0.0,
    "north by east": 11.25, "nbe": 11.25,
    "north north east": 22.5, "north-north-east": 22.5, "north-northeast": 22.5, "nne": 22.5,
    "north east by north": 33.75, "northeast by north": 33.75, "nebn": 33.75,
    "north east": 45.0, "north-east": 45.0, "northeast": 45.0, "ne": 45.0,
    "north east by east": 56.25, "northeast by east": 56.25, "nebe": 56.25,
    "east north east": 67.5, "east-north-east": 67.5, "east-northeast": 67.5, "ene": 67.5,
    "east by north": 78.75, "ebn": 78.75,
    "east": 90.0, "e": 90.0,
    "east by south": 101.25, "ebs": 101.25,
    "east south east": 112.5, "east-south-east": 112.5, "east-southeast": 112.5, "ese": 112.5,
    "south east by east": 123.75, "southeast by east": 123.75, "sebe": 123.75,
    "south east": 135.0, "south-east": 135.0, "southeast": 135.0, "se": 135.0,
    "south east by south": 146.25, "southeast by south": 146.25, "sebs": 146.25,
    "south south east": 157.5, "south-south-east": 157.5, "south-southeast": 157.5, "sse": 157.5,
    "south by east": 168.75, "sbe": 168.75,
    "south": 180.0, "s": 180.0,
    "south by west": 191.25, "sbw": 191.25,
    "south south west": 202.5, "south-south-west": 202.5, "south-southwest": 202.5, "ssw": 202.5,
    "south west by south": 213.75, "southwest by south": 213.75, "swbs": 213.75,
    "south west": 225.0, "south-west": 225.0, "southwest": 225.0, "sw": 225.0,
    "south west by west": 236.25, "southwest by west": 236.25, "swbw": 236.25,
    "west south west": 247.5, "west-south-west": 247.5, "west-southwest": 247.5, "wsw": 247.5,
    "west by south": 258.75, "wbs": 258.75,
    "west": 270.0, "w": 270.0,
    "west by north": 281.25, "wbn": 281.25,
    "west north west": 292.5, "west-north-west": 292.5, "west-northwest": 292.5, "wnw": 292.5,
    "north west by west": 303.75, "northwest by west": 303.75, "nwbw": 303.75,
    "north west": 315.0, "north-west": 315.0, "northwest": 315.0, "nw": 315.0,
    "north west by north": 326.25, "northwest by north": 326.25, "nwbn": 326.25,
    "north north west": 337.5, "north-north-west": 337.5, "north-northwest": 337.5, "nnw": 337.5,
    "north by west": 348.75, "nbw": 348.75,
}

COMPASS_PATTERN = "|".join(sorted(COMPASS_32.keys(), key=len, reverse=True))
LANDMARK_PATTERN = "|".join(sorted(LANDMARKS.keys(), key=len, reverse=True))
MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December"
]
IRISH_KEYWORDS = (
    "ireland", "irish", "fastnet", "kinsale", "tuskar", "coningbeg", "mine head",
    "daunt", "ballycotton", "galley head", "rathlin", "inishtrahull", "inistrahull",
    "tory", "malin", "skulmartin", "south rock", "kish", "codling", "arklow",
    "bull rock", "skellig", "mizen", "brow head", "blasket", "loop head", "slyne",
    "eagle island", "saltee", "hook head", "barrels rock", "lucifer", "rockabill",
    "st john's point", "copeland", "mew island", "maidens", "smalls", "st george",
    "queenstown", "waterford", "cork", "kerry", "wexford", "donegal"
)

def extract_ship_info(raw_ship: str):
    """Extract clean ship name, prefix, build year, and wiki link if any."""
    build_year = None
    wiki_title = None
    # Match {{SS|Vedamore|1896|2}} or {{HMS|...}} or {{ship|...}}
    m = re.search(r"\{\{(SS|HMS|SMS|MV|RMS|HMHS|HMT|SM|USS|SY|SV|PS|TS|TSS|ship)\|([^\}]+)\}\}", raw_ship)
    if m:
        prefix = m.group(1)
        parts = [p.strip() for p in m.group(2).split("|")]
        if prefix == "ship":
            name = " ".join(p for p in parts[:2] if p)
            if len(parts) >= 3 and re.match(r"^\d{4}$", parts[2]) and 1800 <= int(parts[2]) <= 1945:
                build_year = int(parts[2])
        else:
            name = f"{prefix} {parts[0]}" if parts else prefix
            if len(parts) >= 2 and re.match(r"^\d{4}$", parts[1]) and 1800 <= int(parts[1]) <= 1945:
                build_year = int(parts[1])
        wiki_title = f"{name} ({build_year})" if build_year else name
        return name.strip(), build_year, wiki_title

    link_m = re.search(r"\[\[([^\]\|]+)(?:\|([^\]]+))?\]\]", raw_ship)
    if link_m:
        wiki_title = link_m.group(1).strip()
        name = (link_m.group(2) or link_m.group(1)).strip()
        name = re.sub(r"'{2,}", "", name)
        return name, build_year, wiki_title

    name = re.sub(r"\{\{[^\}]*\}\}", "", raw_ship)
    name = re.sub(r"'{2,}", "", name).strip()
    if "|" in name:
        name = name.split("|")[-1].strip()
    return name, build_year, wiki_title

def clean_desc(s: str):
    # Extract uboat.net url before removing refs
    uboat_url = None
    um = re.search(r"https?://(?:www\.)?uboat\.net/wwi/ships_hit/\d+\.html", s)
    if um:
        uboat_url = um.group(0)
    # Extract attacker from {{SMU|U-85||6}} or {{SMUC|UC-65||6}} etc.
    attacker = None
    am = re.search(r"\{\{SM(?:U|UB|UC)\|([^|\}]+)", s)
    if am:
        attacker = am.group(1).strip()

    s = re.sub(r"<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"<ref[^/>]*/>", "", s)
    s = re.sub(r"\{\{convert\|([0-9\.]+)\|([^|\}]+)[^\}]*\}\}", r"\1 \2", s, flags=re.I)
    def repl_coord(m):
        parts = [p.strip() for p in m.group(1).split("|") if "=" not in p]
        return f" [COORD:{'|'.join(parts)}] "
    s = re.sub(r"\{\{coord\|([^\}]+)\}\}", repl_coord, s, flags=re.I)
    s = re.sub(r"\{\{SM(?:U|UB|UC)\|([^|\}]+)[^\}]*\}\}", r"\1", s)
    s = re.sub(r"\{\{(?:SS|HMS|SMS|MV|RMS|HMHS|HMT|SM|ship)\|([^\}]+)\}\}", lambda m: " ".join(p for p in m.group(1).split("|")[:2] if p and "=" not in p), s)
    s = re.sub(r"\{\{navy\|([^|\}]+)[^\}]*\}\}", r"\1", s)
    s = re.sub(r"\{\{[^\}]*\}\}", "", s)
    s = re.sub(r"\[\[[^\]\|]+\|([^\]]+)\]\]", r"\1", s)
    s = re.sub(r"\[\[([^\]]+)\]\]", r"\1", s)
    s = re.sub(r"'{2,}", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    if not attacker:
        am2 = re.search(r"\b(U-\d+|UB-\d+|UC-\d+)\b", s)
        if am2:
            attacker = am2.group(1)
    return s, attacker, uboat_url

def parse_coord_tag(text: str):
    m = re.search(r"\[COORD:([^\]]+)\]", text)
    if not m:
        return None, None
    parts = m.group(1).split("|")
    try:
        if len(parts) >= 6 and parts[2] in ("N", "S") and parts[5] in ("E", "W"):
            lat = float(parts[0]) + float(parts[1]) / 60.0
            if parts[2] == "S": lat = -lat
            lon = float(parts[3]) + float(parts[4]) / 60.0
            if parts[5] == "W": lon = -lon
            return round(lat, 5), round(lon, 5)
        elif len(parts) >= 8 and parts[3] in ("N", "S") and parts[7] in ("E", "W"):
            lat = float(parts[0]) + float(parts[1]) / 60.0 + float(parts[2]) / 3600.0
            if parts[3] == "S": lat = -lat
            lon = float(parts[4]) + float(parts[5]) / 60.0 + float(parts[6]) / 3600.0
            if parts[7] == "W": lon = -lon
            return round(lat, 5), round(lon, 5)
        elif len(parts) >= 2:
            return round(float(parts[0]), 5), round(float(parts[1]), 5)
    except Exception:
        pass
    return None, None

def extract_templates(section_text: str):
    """Extract {{shipwreck list item ...}} blocks with balanced braces."""
    items = []
    idx = 0
    low = section_text.lower()
    while True:
        pos = low.find("{{shipwreck list item", idx)
        if pos == -1:
            break
        depth = 0
        i = pos
        end = len(section_text)
        while i < len(section_text) - 1:
            if section_text[i:i+2] == "{{":
                depth += 1
                i += 2
            elif section_text[i:i+2] == "}}":
                depth -= 1
                i += 2
                if depth == 0:
                    end = i
                    break
            else:
                i += 1
        block = section_text[pos:end]
        idx = end
        # Parse |ship= |flag= |desc=
        ship_m = re.search(r"\|\s*ship\s*=\s*(.*?)(?=\n\s*\|\s*(?:flag|desc)\s*=|\Z)", block, flags=re.S)
        flag_m = re.search(r"\|\s*flag\s*=\s*(.*?)(?=\n\s*\|\s*(?:ship|desc)\s*=|\Z)", block, flags=re.S)
        desc_m = re.search(r"\|\s*desc\s*=\s*(.*?)(?=\}\}\s*$)", block, flags=re.S)
        if ship_m and desc_m:
            items.append((
                ship_m.group(1).strip(),
                flag_m.group(1).strip() if flag_m else "",
                desc_m.group(1).strip(),
            ))
    return items

def parse_item(raw_ship, raw_flag, raw_desc, year, month_num, current_day, title):
    desc_lower = raw_desc.lower()
    if not any(k in desc_lower for k in IRISH_KEYWORDS):
        return None
    if not any(w in desc_lower for w in ("sunk", "sank", "torpedoed", "mined", "scuttled", "shelled", "foundered", "lost")):
        return None
    if "damaged" in desc_lower and not any(w in desc_lower for w in ("sunk", "sank", "scuttled", "foundered", "total loss")):
        return None

    ship_name, build_year, wiki_title = extract_ship_info(raw_ship)
    if not ship_name or len(ship_name) < 2:
        return None
    flag = re.sub(r"\{\{flag(?:country|icon)?\|([^|\}]+)[^\}]*\}\}", r"\1", raw_flag)
    flag = re.sub(r"[\[\]\{\}]", "", flag).strip()
    desc, attacker, uboat_url = clean_desc(raw_desc)
    lat, lon = parse_coord_tag(desc)

    bearing_m = re.search(
        r"(\d+(?:\.\d+)?)\s*(?:nmi|nautical miles?|miles?)\s+(" + COMPASS_PATTERN + r")\s+(?:of|from)\s+(?:the\s+)?(" + LANDMARK_PATTERN + r")",
        desc, flags=re.I
    )
    dist_nm = bearing_str = bearing_deg = landmark_name = landmark_lat = landmark_lon = None
    if bearing_m:
        dist_nm = float(bearing_m.group(1))
        bearing_str = bearing_m.group(2).lower().strip()
        bearing_deg = COMPASS_32.get(bearing_str)
        lk = bearing_m.group(3).lower().strip()
        if lk in LANDMARKS:
            landmark_lat, landmark_lon, landmark_name = LANDMARKS[lk]
    else:
        lm_m = re.search(r"(?:off|near|of)\s+(?:the\s+)?(" + LANDMARK_PATTERN + r")", desc, flags=re.I)
        if lm_m:
            lk = lm_m.group(1).lower().strip()
            if lk in LANDMARKS:
                landmark_lat, landmark_lon, landmark_name = LANDMARKS[lk]

    if dist_nm is not None and dist_nm > 75:
        return None
    if lat is not None and lon is not None:
        if not (50.0 <= lat <= 56.5 and -12.0 <= lon <= -4.8):
            return None
    # Must have either a bearing+landmark OR reported coordinates
    if bearing_deg is None and lat is None:
        return None

    grt = None
    grt_m = re.search(r"(\d{1,2},?\d{3}|\d{2,4})\s*(?:GRT|grt|tons?|t\b)", desc)
    if grt_m:
        try:
            grt = int(grt_m.group(1).replace(",", ""))
        except Exception:
            pass

    vtype = "Unknown"
    for vt in ("ocean liner", "passenger ship", "liner", "tanker", "cargo ship", "collier", "coaster", "steamer", "trawler", "schooner", "barque", "brigantine", "destroyer", "sloop", "cruiser", "submarine", "u-boat", "minesweeper", "drifter", "sailing vessel", "tug", "barge", "fishing vessel"):
        if vt in desc.lower():
            vtype = vt
            break

    cause = "unknown"
    for c in ("torpedoed", "mine", "shelled", "scuttled", "collided", "foundered"):
        if c in desc.lower():
            cause = c
            break

    return {
        "ship_name": ship_name,
        "build_year": build_year,
        "wiki_title": wiki_title,
        "flag": flag,
        "date": f"{year:04d}-{month_num:02d}-{current_day:02d}",
        "year": year,
        "month": month_num,
        "day": current_day,
        "vessel_type": vtype,
        "grt": grt,
        "cause": cause,
        "attacker": attacker,
        "uboat_url": uboat_url,
        "reported_lat": lat,
        "reported_lon": lon,
        "landmark": landmark_name,
        "landmark_lat": landmark_lat,
        "landmark_lon": landmark_lon,
        "dist_nm": dist_nm,
        "bearing_str": bearing_str,
        "bearing_deg": bearing_deg,
        "description": desc[:500],
        "source_page": title,
    }

def fetch_month_page(year: int, month: str):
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

        # 1. Template-based items
        tmpl_items = extract_templates(sec)
        for raw_ship, raw_flag, raw_desc in tmpl_items:
            rec = parse_item(raw_ship, raw_flag, raw_desc, year, month_num, current_day, title)
            if rec:
                records.append(rec)

        # 2. Fallback wikitable rows if no templates in this section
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
                        records.append(rec)
    return records

def main():
    tasks = []
    for y in (1914, 1915, 1916, 1917, 1918):
        for m in MONTHS:
            if y == 1914 and m in MONTHS[:7]:
                continue
            if y == 1918 and m == "December":
                continue
            tasks.append((y, m))

    all_records = []
    with ThreadPoolExecutor(max_workers=10) as ex:
        futs = {ex.submit(fetch_month_page, y, m): (y, m) for y, m in tasks}
        for fut in as_completed(futs):
            all_records.extend(fut.result())

    all_records.sort(key=lambda r: (r["date"], r["ship_name"]))
    out_path = Path("shipwreck_engine/data/ww1_irish_losses.json")
    out_path.write_text(json.dumps(all_records, indent=2))
    with_bearing = sum(1 for r in all_records if r["bearing_deg"] is not None)
    with_coord = sum(1 for r in all_records if r["reported_lat"] is not None)
    with_uboat = sum(1 for r in all_records if r["uboat_url"] is not None)
    print(f"Total WW1 Irish-waters losses scraped (Aug 1914 - Nov 1918): {len(all_records)}")
    print(f"  With explicit landmark + bearing + distance: {with_bearing}")
    print(f"  With reported lat/lon coordinates: {with_coord}")
    print(f"  With uboat.net reference URL: {with_uboat}")
    veds = [r for r in all_records if "vedamore" in r["ship_name"].lower()]
    print("  Vedamore benchmark record:", json.dumps(veds, indent=2))

if __name__ == "__main__":
    main()
