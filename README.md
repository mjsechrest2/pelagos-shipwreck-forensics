# Pelagos v12.0 — Multi-Theater Maritime Forensic Shipwreck Registry

**[Explore the Live 8-Theater Interactive Map, Catalog & Forensic Dossiers →](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/)**

**Research by Michael Sechrest** · **240 Strictly Unique Verified Wrecks · 600 Red-Team Rejections · 0 Collisions**

Pelagos is an open-source maritime forensic shipwreck attribution engine combining **INFOMAR** and **UKHO ADMIRALTY** hydrographic inventories, **IGRF-14 historical geomagnetic declination rotation** (`ppigrf`), **anchor-locked U-boat patrol kinematics**, **global 1-to-1 Sinkhorn-Knopp optimal assignment**, and **mandatory archival, hydrographic, diver, and magnetometer falsification**.

## 8-Theater Exhausted & Audited Registry (Pelagos v12.0)

| # | Theater | Hydrographic Source | Verified Wrecks | Red-Team Rejections | Live Dossier |
|---|---|---|---:|---:|---|
| 1 | **Irish Waters (`v5.2`)** | GSI / INFOMAR | 154 | 57 | [Live Portal](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/) |
| 2 | **Western Approaches (`v6.0` / `v11.1`)** | UKHO ADMIRALTY | 33 | 63 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/western_approaches.html) |
| 3 | **English Channel & Dover Strait (`v7.0`)** | UKHO ADMIRALTY | 11 | 22 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/channel_dover.html) |
| 4 | **North Sea (`v8.0`)** | UKHO ADMIRALTY | 18 | 125 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/north_sea.html) |
| 5 | **Northern Isles — Orkney & Shetland (`v9.0`)** | UKHO ADMIRALTY | 20 | 162 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/northern_isles.html) |
| 6 | **Irish Sea (`v10.0`)** | UKHO ADMIRALTY | 1 | 106 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/irish_sea.html) |
| 7 | **Bay of Biscay & French Atlantic (`v11.0`)** | UKHO ADMIRALTY | 2 | 11 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/bay_of_biscay.html) |
| 8 | **Dutch, Belgian & German Bight (`v12.0`)** | UKHO ADMIRALTY | 1 | 54 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/dutch_german_bight.html) |
| | **Combined 8-Theater Total** | **INFOMAR + UKHO** | **240** | **600** | **0 Collisions** |

### Independent Blind Physical Validations
- **SS *Canadian*** (`GSI_122`, ROV-confirmed 2023)
- **HMS *Marmora*** (`GSI_540`, diver-confirmed late 2024 at `P = 99.0%`)
- **French Destroyer *Siroco* (T62)** (`UKHO_15469`, blindly recovered to **15 meters** from an unnamed UKHO freighter record; excluded from the novel count as already diver-identified via Wrecksite #43)

## Repository Layout
- `docs/index.html` — Live GitHub Pages interactive showcase (Leaflet bathymetry map, IGRF-14 shift vectors, searchable catalog, INFOMAR multibeam evidence plates, and 8-theater navigation)
- `docs/*.html` — Exhausted per-theater attribution dossiers and complete Red-Team falsification logs
- `docs/data/` — Downloadable GeoJSON, CSV, and publication-ready PDF dossiers for every theater
- `src/` — Core Pelagos forensic pipeline (`pelagos_v5_pipeline.py`, `sonar_morphology_v5.py`, `ww2_enricher_v5.py`, `connectors.py`, `sonar_detector.py`)

## Scientific & Reproducibility Standards (v5.1 – v12.0)
- **Normalized Spatial Densities & Empirical Platt Calibration:** 2D area-density normalization (`nm^-2`), uninformative 50/50 magnetic prior, neutral missing-length handling, and logistic Platt calibration fitted on 49 strictly confirmed INFOMAR WW1 wrecks (`57.1%` Top-1 in a 444-wreck haystack; Brier score reduced from `0.2459` to `0.2076`).
- **Strict 1-to-1 Global Uniqueness & Zero-Collision Auditing:** Every release is audited across all theaters for `0` duplicate vessel names, `0` duplicate hydrographic IDs, and `0` cross-theater spatial collisions (`<= 0.5 nm`).
- **Scientific Status:** All novel attributions are **Candidate Identifications** pending physical ROV or diver artifact confirmation.
