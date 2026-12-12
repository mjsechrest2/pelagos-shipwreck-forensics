# PELAGOS — Multi-Physics Forensic Shipwreck Attribution Engine

**Pelagos** is an open-source, multi-physics Bayesian attribution and discovery engine that cross-matches historical shipwreck loss records against public multibeam bathymetry registries (starting with Ireland's **INFOMAR** seabed survey).

By reconstructing the exact historical Earth magnetic field (**IGRF**) on the day each vessel sank, modeling compass-precision quantization and regional tidal/descent drift, harvesting exact vessel tonnages across 101 WW1 U-boat patrol tables, and solving the simultaneous **global 1-to-1 Sinkhorn-Knopp bipartite matching problem**, Pelagos turns unlocated historical losses into visually verified seabed attributions—audited by an automated **Adversarial Red-Team Skeptic**.

![Pelagos Irish Waters Discovery Map](visuals/pelagos_ireland_discovery_map.png)

---

## Empirical Benchmark (Irish Waters — INFOMAR)

Before hunting unidentified wrecks, Pelagos was calibrated and blind-tested on **known WW1 wrecks** in Ireland's INFOMAR database:

- **Geomagnetic Rotation Validation (52 known WW1 wrecks with landmark bearings):**
  - Reconstructing 1914–1918 IGRF magnetic declination (~18°–20° W off Ireland) improved positional accuracy on **39 / 52 wrecks (75.0%)**.
  - Median positional error dropped from **6.32 nm (unrotated True)** to **4.65 nm (IGRF Magnetic-corrected)**.
- **396-Wreck Haystack Retrieval Benchmark (64 known WW1 wrecks hidden inside 395 unidentified wrecks):**

| Engine Version | Top-1 Exact Recovery | Top-3 Recovery | Median Rank |
| :--- | :--- | :--- | :--- |
| Baseline (Vessel-Type Priors Only) | 45.3% (29/64) | 70.3% | 2.0 |
| **Pelagos v3/v4 (92% GRT-Enriched + Multi-Physics)** | **56.2% (36/64)** | **71.9%** | **1.0** |

---

## Batch 1 Visually Verified Discoveries (Irish Waters)

All four targets below are listed as **Unidentified** in INFOMAR's public FeatureServer, matched via 1917–1918 IGRF geomagnetic reconstruction, checked against primary hull registries, and visually verified on official INFOMAR multibeam sonar imagery. See full evidence in [`dossiers/irish_waters_batch1.md`](dossiers/irish_waters_batch1.md).

![Batch 1 Visual Multibeam Evidence Plate](visuals/pelagos_irish_batch1_evidence_plate.png)

| Vessel (Date Lost) | INFOMAR Wreck ID | Coordinates (WGS84) | Depth | Archival vs. Sonar Length | IGRF Error Shift | Visual Sonar Forensic Match |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **SS *Amstelland*** (1917-07-01) | `IE_GSI_shipwk_ID_488` | `50.9408°N, 8.5656°W` | 102.1 m | **118.68 m** vs. **120.0 m** | 14.68 → **3.98 nm** (+10.69 nm) | Intact shelled hull; **3 cylindrical boilers clearly visible amidships** |
| **SS *Highcliffe*** (1918-09-03) | `IE_GSI_shipwk_ID_148` | `52.1055°N, 5.8621°W` | 84.1 m | ~102.5 m vs. **105.0 m** | 4.91 → **1.24 nm** (+3.67 nm) | Upright steamer with **bow cleanly severed by forward torpedo** |
| **SS *Imataka*** (1917-04-23) | `IE_GSI_shipwk_ID_389` | `51.4992°N, 8.2947°W` | 83.7 m | 83.3 m est. vs. **86.0 m** | 4.45 → **1.94 nm** (+2.51 nm) | Intact hull with **twin Scotch boilers & engine block towering amidships** |
| **SS *Iolo*** (1917-02-17) | `IE_GSI_shipwk_ID_543` | `50.6604°N, 9.4826°W` | 114.8 m | **107.0 m** vs. **100.0 m** | 13.21 → **4.27 nm** (+8.94 nm) | Upright steel collier standing ~10 m proud; beam **14.0 m vs. 14.6 m** |

### Independent Audit Highlights
- **Blind ROV Validation:** Pelagos independently matched **SS *Canadian*** (1917-04-05) to `IE_GSI_shipwk_ID_122` (`160 m`, `+15.49 nm` magnetic gain, `log BF = +7.32`). Archival verification confirmed a 2019 University of Limerick / MaREI ROV expedition physically dove that exact wreck and provisionally identified it as *SS Canadian*, though INFOMAR's FeatureServer still lists it as `Unknown`.
- **False-Positive Catch:** Archival cross-checking confirmed **SS *Janvold*** (1918-05-26) is already verified by UKHO 15 nm east of `GSI_293`, cleanly eliminating a false match and freeing `GSI_293` for re-attribution.

---

## Architecture (`src/`)

- `ingest_losses.py` & `ingest_ww2.py`: Multi-era historical loss ingestion (405 WW1 + 103 WW2 Irish-waters losses).
- `enrich_specs.py`: Automated vessel spec harvester (101 SM U-boat victim tables, 3,021 GRTs) + naval-architecture scaling laws.
- `physics_core.py`: Exact `ppigrf` historical declination, 4/8/16/32-point compass quantization $\sigma_\theta$, regional tidal + descent drift, legacy chart datum conversion (`OSGB36`, `ED50`, `TM65`, Paris/Ferro meridians), and Log Bayes Factors.
- `patrol_constellation.py`: U-boat war-patrol kinematic speed-envelope network bridging known wrecks to unlocated victims on the same patrol.
- `bayesian_solver.py`: Log-domain Sinkhorn-Knopp doubly-stochastic global 1-to-1 marginal solver + haystack retrieval benchmark.
- `sonar_cv.py` & `sonar_detector.py`: Multibeam sonar CV hull-structure classifier + raw bathymetry BPI/scour-moat uncharted wreck detector.
- `red_team.py`: Automated Adversarial Red-Team Skeptic (`A+` through `FLAGGED`).
- `connectors.py`: Pluggable hydrographic connectors for **INFOMAR (Ireland)** and **NOAA ENC Wrecks & Obstructions**.
- `docs/index.html`: Self-contained interactive **Pelagos v4 Command Center** (GitHub Pages ready).

## Quick Start

```bash
pip install -r requirements.txt
python3 src/pelagos_v4_pipeline.py
python3 src/build_dashboard.py
```

## Data Attribution & Ethics
Bathymetric wreck records and multibeam imagery originate from **INFOMAR** (Geological Survey Ireland & Marine Institute, open government data). Historical loss records are compiled from public archival registries, Wikipedia shipwreck lists, and maritime heritage databases. All wreck identifications are **forensic hypotheses** pending physical ROV/diver verification and formal review by the National Monuments Service (NMS) / UKHO.

### Operation Irish Waters — Batch 2 Update (Dec 2026)
- **Full Dossier:** [`dossiers/irish_waters_batch2.md`](dossiers/irish_waters_batch2.md) | **Visual Plate:** [`visuals/pelagos_irish_batch2_evidence_plate.png`](visuals/pelagos_irish_batch2_evidence_plate.png)
- **New High-Confidence Matches:** **SS *Zeta*** (`IE_GSI_shipwk_ID_336`, Grade `A`, 85.6%, splayed boiler complex), **SV *Alma*** (`IE_GSI_shipwk_ID_471`, Grade `A+`, 99.2%, intact 44 m schooner hull with no boilers), and **SV *Lucipara*** (`IE_GSI_shipwk_ID_173`, `+14.83 nm` IGRF gain, `log BF = +5.18`, U-87 patrol-confirmed 15.5 nm from *Saint Mirren*).
- **Honest Visual & Archival Red-Team Catches:** Rejected `GSI_478` as SV *Cardonia* after multibeam inspection revealed a high-relief central machinery/boiler cluster; eliminated **TSS *Aska*** (drifted ashore at Cara Island, Scotland) and **SS *Janvold*** (UKHO-confirmed 15 nm east of `GSI_293`). Re-solving Pelagos v4 (`172` global assignments) cleanly left both `GSI_293` and `GSI_118` unassigned above the null threshold.

### Operation Irish Waters — Batch 3 Update (Dec 2026)
- **Full Dossier:** [`dossiers/irish_waters_batch3.md`](dossiers/irish_waters_batch3.md) | **Visual Plate:** [`visuals/pelagos_irish_batch3_evidence_plate.png`](visuals/pelagos_irish_batch3_evidence_plate.png)
- **Blockbuster Discoveries:**
  - **SS *California*** (`IE_GSI_shipwk_ID_521`, Grade `A`, `+8.44 nm` IGRF gain, 127 m depth): Anchor Line transatlantic liner torpedoed by `U-85` on the exact same day as *SS Vedamore* (7 Feb 1917); multibeam confirms twin red boiler peaks + severed ~35 m stern at No. 4 hatch matching survivor accounts.
  - **SS *Beemsterdijk*** (`IE_GSI_shipwk_ID_146`, WW2, `P = 98.6%`, 124.7 m depth): First verified WW2 match — Holland America turbine freighter (`125.0 m` sonar vs `122.1–126.9 m` exact).
  - **SS *Etonian*** (`IE_GSI_shipwk_ID_455`, `+10.67 nm` gain, `log BF = +12.38`): Leyland liner (final victim of `U-61`), dramatic 3D hull standing 10.4 m proud.
  - **SS *Achilles*** (`IE_GSI_shipwk_ID_558`, **record `+23.78 nm` IGRF gain**, `log BF = +12.02`): Intact 63 m engine-aft coaster at 157 m depth.
- **Additional Verified & Flagged:** Strong matches for **SS *Zent*** (`GSI_523`, `+9.43 nm`, `log BF +13.24`), **SS *Iceland*** (`GSI_352`, Grade `A`), **SS *Iberian*** (`GSI_371`, `log BF +18.33`), and **SS *Trinidad*** (`GSI_187`, `P = 96.0%`); flagged **SS *Amiral Zede*** (`GSI_464`) for a +36 m length mismatch (`160 m` sonar vs `123.8 m` exact).

### Operation Irish Waters — Batch 4 Update (Dec 2026)
- **Full Dossier:** [`dossiers/irish_waters_batch4.md`](dossiers/irish_waters_batch4.md) | **Visual Plate:** [`visuals/pelagos_irish_batch4_evidence_plate.png`](visuals/pelagos_irish_batch4_evidence_plate.png)
- **Flagship Discoveries:**
  - **SS *City of Memphis*** (`IE_GSI_shipwk_ID_472`, USA, 1917): Historic American steamer shelled by `UC-66` (directly helped trigger the U.S. declaration of war on Germany); `+10.18 nm` IGRF gain (`log BF +7.02`), `UC-66` patrol-confirmed `29.8 nm` from *HMS Alyssum*, `116 m` intact upright hull (`-4.0%`).
  - **SS *Kioto*** (`IE_GSI_shipwk_ID_547`, 1917): Visual breakthrough solves the `106 m` vs `127.7 m` length discrepancy—multibeam reveals she **folded in half into a V-shaped jackknife** (`~64 m + ~64 m = 128 m`) with open rectangular cargo hatches; `+6.53 nm` gain and `U-87` patrol-confirmed `15.1 nm` from *SS Seang Choon*.
  - **SS *Bedale*** (`IE_GSI_shipwk_ID_406`, 1917): `+7.47 nm` gain (`log BF +10.06`, `P = 85.0%`); 3D upright collier standing 8 m proud with open hatches and blasted aft end.
  - **SS *Scottish Monarch*** (`IE_GSI_shipwk_ID_456`, 1915): `+5.89 nm` gain; 3D intact hull in oval scour moat with twin boiler peaks and a **vertical standing mast/derrick**.
- **Additional Verified & Flagged:** Strong matches for **SS *Thornfield*** (`GSI_586`, `+7.68 nm`, `log BF +9.61`), **SS *Harpalus*** (`GSI_590`, `77.0 vs 77.7 m`, `+10.65 nm`), and **SS *Cavour*** (`GSI_446`, 3D upright steamer); visually rejected `GSI_556` as SV *Lindfield* (53 m steamer with red boiler peak vs ~85 m sailing barque).

### Operation Irish Waters — Batch 5 Update (Dec 2026)
- **Full Dossier:** [`dossiers/irish_waters_batch5.md`](dossiers/irish_waters_batch5.md) | **Visual Plate:** [`visuals/pelagos_irish_batch5_evidence_plate.png`](visuals/pelagos_irish_batch5_evidence_plate.png)
- **Flagship Discoveries:**
  - **SS *Waneta*** (`IE_GSI_shipwk_ID_453`, 1918, `U-101`): `+9.91 nm` IGRF gain (`log BF +5.44`); 3D multibeam confirms unmistakable **engine-aft WW1 oil tanker** profile (all red/orange machinery packed aft, flat tank deck forward).
  - **SV *Neath*** (ex-*R. C. Rickmers*, `IE_GSI_shipwk_ID_507`, 1917, `U-66`): World's largest 5-masted auxiliary steel barque (5,548 GRT); `+7.41 nm` gain (`log BF +6.70`, `P = 64.1%`), 117.8 m 3D steel hull on its side with zero midships bridge and raised auxiliary engine block aft.
  - **SV *Ethel*** (`IE_GSI_MI_shipwk_ID_587`, 1918, `U-91`): `+3.80 nm` gain (`log BF +5.65`, `P = 86.3%`); ultra-HD 32.7 m intact schooner in twin scour trough.
  - **FV *Juliet*** (`IE_GSI_shipwk_ID_458`, WW2, 1941) & **FV *Bass Rock*** (`IE_GSI_MI_shipwk_ID_576`, WW2, 1940): Luftwaffe-bombed trawlers off Kinsale; *Juliet* (`+7.38 nm` gain) shows a 34 m 3D trawler blown cleanly in two amidships.
- **Red-Team Flags:** Marked `GSI_367` (*SS Westbury*) as heavily sand-buried/unconfirmable visually, and rejected `GSI_120` (30 m) as *MV Canton* (~135 m Swedish motorship).

### Operation Irish Waters — Batch 7 Update (Dec 2026)
- **Full Dossier:** [`dossiers/irish_waters_batch7.md`](dossiers/irish_waters_batch7.md) | **Visual Plate:** [`visuals/pelagos_irish_batch7_evidence_plate.png`](visuals/pelagos_irish_batch7_evidence_plate.png)
- **New High-Confidence Matches:** **SS *San Andres*** (`IE_GSI_shipwk_ID_454`, 3D hull 8–9 m proud with twin boiler peaks), **SS *Aylevarroo*** (`IE_GSI_shipwk_ID_391`, ultra-HD upright Limerick Steamship coaster, `U-57` patrol-linked), **FV *Exeter*** (`IE_GSI_shipwk_ID_332`, **4th verified WW2 match**, `P = 96.9%`, `log BF = +3.20`, `+1.24 nm` IGRF gain, intact trawler + proud wheelhouse), **HMT *Corientes*** (`IE_GSI_shipwk_ID_99`, `+1.35 nm` gain, `log BF = +3.07`), and **SS *Paros*** (`IE_GSI_shipwk_ID_195`, upright hull in twin scour trenches).
- **Visual Caveat:** Held back **SS *Yturri Bide*** (`GSI_198`, `P = 71.5%`) from visual confirmation after sonar inspection revealed a heavily sand-buried, low-relief target in sandwaves.

### Operation Irish Waters — Batch 8 Update (Dec 2026)
- **Full Dossier:** [`dossiers/irish_waters_batch8.md`](dossiers/irish_waters_batch8.md) | **Visual Plate:** [`visuals/pelagos_irish_batch8_evidence_plate.png`](visuals/pelagos_irish_batch8_evidence_plate.png)
- **New High-Confidence Matches:** **SS *Cairngowan*** (`GSI_559`, WW1 1916, *U-69*, `+14.20 nm` gain, `log BF = +6.25`, ultra-HD upright 114 m steamer at 157 m depth), **SS *Cavina*** (`GSI_612`, WW1 1917, *U-88*, `+14.90 nm` gain, **`log BF = +12.14`**, 126 m Elders & Fyffes liner on 2024 *Tom Crean* survey), **SS *African Prince*** (`GSI_2`, WW1 1917, *U-66*, `+11.17 nm` gain, `log BF = +7.25`, 123 m steamer NNW of Tory Island), and **FV/HMT *William Humphries*** (`GSI_24`, **5th verified WW2 match**, 1939, `+19.00 nm` gain, `log BF = +3.86`, proud 42 m trawler hull).
- **Red-Team Rejections Logged:** Rejected `GSI_664` as *SV Spartan* (2025 *Tom Crean* sonar shows a towering red midships boiler ridge diagnostic of a steamship) and `GSI_26` as *SS Boka* (79 m collapsed mound incompatible with 5,560 GRT freighter).

## Master Forensic Dossier & Showcase Website (Batches 1–8)
- **Complete 17-Page PDF Report:** [`dossiers/Pelagos_v4_Operation_Irish_Waters_Master_Dossier.pdf`](dossiers/Pelagos_v4_Operation_Irish_Waters_Master_Dossier.pdf)
- **Interactive Public Website:** [`docs/index.html`](docs/index.html) (all 42 cataloged wrecks, interactive Esri Ocean bathymetric map, IGRF-14 shift vectors, 8 embedded sonar evidence plates, interactive `log BF` odds converter, and red-team audit)
- **Totals Verified:** 52 INFOMAR multibeam targets visually inspected → **40 high-confidence attributions** (35 WW1, 5 WW2) + 1 blind ROV validation (*SS Canadian*) + 1 benchmark control (*SS Vedamore*), alongside **7 transparent red-team rejections** and 3 held-back visual caveats.
