#!/usr/bin/env python3
"""
Pelagos v3 — Pluggable Multi-Theater Hydrographic Connectors
Standardizes open seabed shipwreck/obstruction APIs into a single schema
for the Pelagos physics core & Bayesian solver.
"""
from dataclasses import dataclass, asdict
from typing import List, Optional
import requests

HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
}

@dataclass
class WreckRecord:
    wreck_id: str
    theater: str
    lat: float
    lon: float
    length_m: Optional[float]
    width_m: Optional[float]
    depth_m: Optional[float]
    vessel_name: Optional[str]
    is_unidentified: bool
    survey_id: Optional[str] = None
    url_image: Optional[str] = None
    url_pdf: Optional[str] = None
    raw_notes: Optional[str] = None

class InfomarConnector:
    ENDPOINT = "https://gsi.geodata.gov.ie/server/rest/services/Marine/IE_GSI_MI_Shipwrecks_IE_Waters_WGS84_LAT/FeatureServer/0/query"

    def fetch(self, where: str = "1=1", limit: int = 2000) -> List[WreckRecord]:
        r = requests.get(
            self.ENDPOINT,
            params={"where": where, "outFields": "*", "returnGeometry": "true", "outSR": "4326", "f": "json", "resultRecordCount": limit},
            headers=HEADERS, timeout=30,
        )
        r.raise_for_status()
        out = []
        for f in r.json().get("features", []):
            a = f["attributes"]
            name = a.get("VESSELNAME")
            unid = (not name) or any(k in str(name).lower() for k in ("unknown", "unidentified"))
            out.append(WreckRecord(
                wreck_id=str(a.get("SHIPWK_ID")),
                theater="INFOMAR_IRELAND",
                lat=float(a["LATITUDE"]),
                lon=float(a["LONGITUDE"]),
                length_m=float(a["WRECKLEN_M"]) if a.get("WRECKLEN_M") is not None else None,
                width_m=float(a["WRECKWID_M"]) if a.get("WRECKWID_M") is not None else None,
                depth_m=float(a["H2ODEPTH_M"]) if a.get("H2ODEPTH_M") is not None else None,
                vessel_name=name,
                is_unidentified=unid,
                survey_id=a.get("SURVEY_ID"),
                url_image=a.get("URL_IMAGE"),
                url_pdf=a.get("URL_PDF"),
                raw_notes=a.get("COMMENTS"),
            ))
        return out

class NoaaWrecksConnector:
    """NOAA Northeast / Mid-Atlantic Ocean Data & ENC Wrecks and Obstructions ArcGIS Feature/Map Service."""
    ENDPOINT = "https://services.northeastoceandata.org/arcgis1/rest/services/RecreationAndCulture/MapServer/23/query"

    def fetch_bbox(self, min_lon: float, min_lat: float, max_lon: float, max_lat: float, limit: int = 1000) -> List[WreckRecord]:
        r = requests.get(
            self.ENDPOINT,
            params={
                "where": "1=1",
                "geometry": f"{min_lon},{min_lat},{max_lon},{max_lat}",
                "geometryType": "esriGeometryEnvelope",
                "inSR": "4326", "outSR": "4326",
                "outFields": "*", "returnGeometry": "true",
                "f": "json", "resultRecordCount": limit,
            },
            headers=HEADERS, timeout=30,
        )
        r.raise_for_status()
        out = []
        for f in r.json().get("features", []):
            a = f.get("attributes", {})
            g = f.get("geometry", {})
            if "x" not in g or "y" not in g:
                continue
            name = a.get("vesslterms") or a.get("VESSLTERMS") or a.get("feature_type")
            unid = (not name) or any(k in str(name).lower() for k in ("unknown", "unidentified", "obstruction", "submerged"))
            depth = a.get("depth") or a.get("DEPTH")
            out.append(WreckRecord(
                wreck_id=f"NOAA_{a.get('recrd') or a.get('OBJECTID')}",
                theater="NOAA_US_ATLANTIC",
                lat=float(g["y"]),
                lon=float(g["x"]),
                length_m=None,
                width_m=None,
                depth_m=float(depth) if depth is not None else None,
                vessel_name=name,
                is_unidentified=unid,
                raw_notes=str(a.get("history") or a.get("HISTORY") or "")[:300],
            ))
        return out

if __name__ == "__main__":
    # Quick connectivity smoke test for NOAA connector (Cape Hatteras / Mid-Atlantic box)
    noaa = NoaaWrecksConnector()
    try:
        sample = noaa.fetch_bbox(-76.0, 34.5, -74.5, 36.0, limit=25)
        unid = sum(1 for s in sample if s.is_unidentified)
        print(f"NOAA Mid-Atlantic Connector OK: fetched {len(sample)} records ({unid} unidentified) in test bbox")
        if sample:
            print("  Sample:", asdict(sample[0]))
    except Exception as e:
        print("NOAA Connector check note:", e)
