# Pelagos v5.0 — Operation Irish Waters Shipwreck Forensics

**[Explore the Live Interactive Map, Catalog & 14 Sonar Evidence Plates →](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/)**

Pelagos v5.0 is an open-source maritime forensic shipwreck discovery engine combining **IGRF-14 historical geomagnetic declination rotation**, **global 1-to-1 Sinkhorn-Knopp Bayesian assignment**, **U-boat patrol kinematics**, and **direct visual verification on official Geological Survey Ireland / INFOMAR multibeam sonar imagery**.

## Current Campaign Totals (Batches 1–14)
- **88** official INFOMAR multibeam targets audited
- **74** cataloged shipwrecks:
  - **71** visually verified attributions (**56 WW1 · 15 WW2**)
  - **2** independent blind physical validations (**SS *Canadian*** `GSI_122`, ROV-confirmed 2023; **HMS *Marmora*** `GSI_540`, diver-confirmed by Darkstar in late 2024 at `P = 99.0%`)
  - **1** benchmark control (**SS *Vedamore*** `GSI_551`)
- **10** transparent Red-Team rejections & provisional holds (including freed re-attributions *GSI_664 → SS Bissen*, *GSI_538 → SS Erik Boye*, and *GSI_506 → MV Italia*)

## Repository Layout
- `docs/index.html` — Self-contained GitHub Pages interactive showcase (Leaflet bathymetry map, IGRF-14 shift vectors, searchable 74-wreck catalog, 14 embedded multibeam evidence plates, interactive `log BF` odds converter, and Red-Team Audit log)
- `docs/.nojekyll` — Disables Jekyll processing for direct static serving on GitHub Pages
- `src/` — Pelagos v5.0 pipeline (`pelagos_v5_pipeline.py`, `sonar_morphology_v5.py`, `ww2_enricher_v5.py`)
- `dossiers/` — Per-batch forensic Markdown dossiers (`irish_waters_batch1.md` through `irish_waters_batch14.md`)
- `visuals/` — High-resolution INFOMAR visual evidence plates (`pelagos_irish_batch1_evidence_plate.png` through `pelagos_irish_batch14_evidence_plate.png`)

## Enabling GitHub Pages
1. Open **Settings → Pages** in this repository.
2. Under **Build and deployment → Source**, choose **Deploy from a branch**.
3. Select branch **`main`** and folder **`/docs`**, then click **Save**.
4. Your live site will publish at `https://mjsechrest2.github.io/pelagos-shipwreck-forensics/`.
