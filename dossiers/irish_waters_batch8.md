# Operation Irish Waters — Batch 8 Multibeam Verification Dossier

**Platform:** Pelagos v4 (IGRF-14 Geomagnetic Declination Rotation + Global Sinkhorn-Knopp Assignment + INFOMAR Multibeam Visual Verification)  
**Data Source:** Geological Survey Ireland (GSI) / Marine Institute INFOMAR Shipwreck Database (`IE_GSI_MI_Shipwrecks_IE_Waters_WGS84_LAT`)  
**Evidence Plate:** `visuals/pelagos_irish_batch8_evidence_plate.png`

## Summary

Six additional deep-water and northwestern approaches INFOMAR targets were downloaded and visually inspected directly against official GSI sonar imagery:

- **4 High-Confidence Visual Matches** (3 WW1, 1 WW2 — bringing cumulative Irish Waters totals to **52 inspected → 40 verified matches: 35 WW1, 5 WW2**)
- **2 Transparent Red-Team Rejections** (*SV Spartan* `GSI_664` and *SS Boka* `GSI_26` — bringing cumulative red-team rejections to **7**)

---

## Verified Batch 8 Attributions

| Vessel | Era & Date | Flag / Type / Sinker | INFOMAR ID | Coords & Depth | Sonar vs. Est. Length | Key Metrics | Visual Sonar Verification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **SS *Cairngowan*** | WW1 (1916-04-20) | British cargo steamer (4,017 GRT) · *U-69* (shelled 55 nm W by N of Fastnet) | `IE_GSI_shipwk_ID_559` (`GSI_559`) | 51.262°N, 11.155°W · 157.0 m | 114.0 m vs. 110.2 m (+3.4%) | `+14.20 nm` IGRF-14 gain · `log BF = +6.25` (~518× odds) · `P = 24.6%` | Ultra-HD upright steel steamer on flat abyssal seabed; red midships bridge, twin funnel/mast stubs, raised forecastle/stern, and open cargo holds (`UNKNOWN_TC22_02_GSI559.jpg`). |
| **SS *Cavina*** | WW1 (1917-06-01) | British refrigerated cargo liner, Elders & Fyffes (6,539 GRT) · *U-88* (45 nm W by S of Fastnet) | `IE_GSI_shipwk_ID_612` (`GSI_612`) | 50.895°N, 10.604°W · 153.2 m | 126.0 m vs. 130.2 m (-3.2%) | `+14.90 nm` IGRF-14 gain · **`log BF = +12.14`** (~187,000× odds) · `P = 29.1%` | 2024 *Tom Crean* survey; clean elongated 126 m hull with pronounced orange-gold central bridge/machinery island (`TC24_01_WK4_GSI612_UNKNOWN.jpg`). |
| **SS *African Prince*** | WW1 (1917-07-21) | British cargo steamer, Prince Line (4,916 GRT) · *U-66* (60 nm NNW of Tory Island) | `IE_GSI_shipwk_ID_2` (`GSI_2`) | 55.806°N, 9.227°W · 137.2 m | 123.0 m vs. 118.1 m (+4.1%) | `+11.17 nm` IGRF-14 gain · **`log BF = +7.25`** (~1,408× odds) · `P = 42.2%` | Full-length upright steel steamer with prominent central orange/yellow engine-boiler peak and intact fore/aft hull (`UNKNOWN_GSI2_3D_2_5m_600.jpg`). |
| **FV / HMT *William Humphries*** | **WW2** (1939-11-21) | British former Admiralty naval trawler (276 GRT, 125 ft / 38.1 m) · shelled off Donegal (all 13 lost) | `IE_GSI_shipwk_ID_24` (`GSI_24`) | 55.803°N, 8.364°W · 130.2 m | 42.0 m vs. 38.1 m (125 ft) | **`+19.00 nm`** IGRF-14 gain · `log BF = +3.86` (~47× odds) | Compact proud 3D trawler hull with twin red wheelhouse/engine casing peaks on flat seabed (`UNKNOWN_GSI24_3D_3m_600.jpg`). **5th verified WW2 match.** |

---

## Batch 8 Red-Team Rejections (Logged Transparently)

- **SV *Spartan*** (`GSI_664`, WW1 1917-03-09, Norwegian steel barque, 2,287 GRT, `84.5 vs 84.0 m`): **Visual Morphology Rejection.** Direct inspection of the 2025 *Tom Crean* multibeam render (`TC25_02_Wk5_GSI664_UNKNOWN.jpg`) reveals a towering red-orange central machinery/boiler ridge amidships—diagnostic of a steamship, ruling out a sailing barque.
- **SS *Boka*** (`GSI_26`, WW2 1940-09-20, Panamanian freighter, 5,560 GRT, Convoy OB-216, sunk by *U-138*): **Archival GRT / Morphometric Rejection.** Primary convoy records confirm *SS Boka* was 5,560 GRT (~120–125 m), whereas `GSI_26` (`UNKNOWN_GSI26_3D_1_5m_600.jpg`) measures only 79.0 m and appears as a collapsed central mound, leaving a ~40 m shortfall incompatible with an intact attribution.
