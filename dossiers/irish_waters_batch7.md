# Operation Irish Waters — Batch 7 Multibeam Verification Dossier

**Platform:** Pelagos v4 (IGRF-14 Geomagnetic Declination Rotation + Global Sinkhorn-Knopp Assignment + INFOMAR Multibeam Visual Verification)  
**Data Source:** Geological Survey Ireland (GSI) / Marine Institute INFOMAR Shipwreck Database (`IE_GSI_MI_Shipwrecks_IE_Waters_WGS84_LAT`)  
**Evidence Plate:** `visuals/pelagos_irish_batch7_evidence_plate.png`

## Summary

Six additional unidentified INFOMAR multibeam targets were downloaded and visually inspected directly against official GSI sonar imagery:

- **5 High-Confidence Visual Matches** (4 WW1, 1 WW2 — bringing the WW2 total to 4 verified matches)
- **1 Visual Caveat Flag** (*SS Yturri Bide*, `GSI_198` — heavily sand-buried low-relief target in sandwaves; held back from visual confirmation)

---

## Verified Batch 7 Attributions

| Vessel | Era & Date | Flag / Type / Sinker | INFOMAR ID | Coords & Depth | Sonar vs. Est. Length | Key Metrics | Visual Sonar Verification |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **SS *San Andres*** | WW1 (1918-05-11) | Norwegian cargo ship (1,656 GRT) · *U-86* (2 lost) | `IE_GSI_shipwk_ID_454` (`GSI_454`) | 51.302°N, 7.877°W · 86.2 m | 85.0 m vs. 81.4 m (+4.4%) | `P = 58.7%` · Grade `B` · 0 red-team flags | Crisp 3D hull 8–9 m proud with twin towering orange/red boiler peaks amidships and pointed bow (`CV18_03_454_Unknown.PNG`). |
| **SS *Aylevarroo*** | WW1 (1917-10-08) | Irish coaster, Limerick Steamship Co. (908 GRT) · *U-57* (all 20 lost) | `IE_GSI_shipwk_ID_391` (`GSI_391`) | 51.642°N, 7.890°W · 74.6 m | 63.7 m vs. 66.3 m (-3.9%) | `P = 57.6%` · Grade `B` · 14.4 nm from *U-57* victim *SS East Wales* | Ultra-HD 3D upright coaster with raised red forecastle, midships bridge/machinery, and stern house (`CV16_04_391_Unknown.PNG`). |
| **FV *Exeter*** | **WW2** (1941-03-29) | British fishing trawler · Luftwaffe He 111s (KG 27), 5 nm SW of Ballycotton (all hands lost) | `IE_GSI_shipwk_ID_332` (`GSI_332`) | 51.722°N, 7.961°W · 66.64 m | 26.6 m sonar | `P = 96.9%` · `log BF = +3.20` (~25× odds) · `+1.24 nm` IGRF-14 gain · Grade `B` | Water-column multibeam profile showing intact trawler hull + proud wheelhouse ~6–7 m off seabed (`UNKNOWN_332.jpg`). **4th verified WW2 match.** |
| **HMT *Corientes*** | WW1 (1917-06-23) | Royal Navy naval trawler (280 GRT) · mined 4 nm NE of Malin Head (13 lost) | `IE_GSI_shipwk_ID_99` (`GSI_99`) | 55.532°N, 7.535°W · 69.97 m | 35.0 m vs. 40.9 m | `P = 63.4%` · `log BF = +3.07` (~22× odds) · `+1.35 nm` IGRF-14 gain · Grade `B` | Sharp upright 3D hull standing proud in bathymetric mesh (`UNKNOWN_GSI99_3D_2m_unproc_600.jpg`). |
| **SS *Paros*** | WW1 (1915-08-17) | British cargo ship (3,596 GRT) · *U-38*, 30 nm W of Bardsey Island | `IE_GSI_shipwk_ID_195` (`GSI_195`) | 52.636°N, 5.844°W · 66.14 m | 95.0 m vs. 106.1 m (-10.5%) | `P = 67.1%` · `+0.61 nm` IGRF-14 gain · Grade `B` | Crisp upright hull seated in twin tidal scour trenches (`UNKNOWN_195.jpg`). |

---

## Visual Caveat Flag (Held Back from Confirmation)

- **SS *Yturri Bide*** (`IE_GSI_shipwk_ID_198` / `GSI_198`, WW1 1918-05-16, Spanish coaster, 582 GRT, 56.9 m est., sunk by *UB-118*; 56.0 m sonar, `P = 71.5%`): While the statistical match and length agreement are strong, direct inspection of `UNKNOWN_198.jpg` reveals a heavily sand-buried, low-relief target embedded in mobile sandwaves. In keeping with Pelagos v4's visual-honesty standard, it is logged in Section 4's caution list rather than promoted to visual confirmation without ROV or magnetometer follow-up.
