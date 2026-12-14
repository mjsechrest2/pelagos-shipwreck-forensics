# Pelagos v25.0 — Multi-Theater Maritime Forensic Shipwreck Registry

**[Explore the Live 14-Theater Interactive Map, Catalog & Forensic Dossiers →](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/)**

**Research by Michael Sechrest** · **245 Proposed Shipwreck Attributions (Graded by Confidence Tier, Pending Physical Confirmation) · 8 Reconciled Blind Validations · 738 Published Rejections · 0 Collisions**

Pelagos is an open-source maritime forensic shipwreck attribution engine combining **INFOMAR**, **UKHO ADMIRALTY**, and **NOAA Office of Coast Survey (AWOIS)** hydrographic inventories, **IGRF-14 historical geomagnetic declination rotation** (`ppigrf`), **anchor-locked U-boat patrol kinematics**, **global 1-to-1 Sinkhorn-Knopp optimal assignment**, and **mandatory archival, hydrographic, diver, and magnetometer falsification**.

## 14-Theater Exhausted & Audited Registry (Pelagos v25.0)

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
| 9 | **Skagerrak, Kattegat & Norwegian Coast (`v13.0`)** | UKHO ADMIRALTY | 1 | 20 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/skagerrak_norway.html) |
| 10 | **Iberian Approaches & Strait of Gibraltar (`v14.0`)** | UKHO ADMIRALTY | 0 *(honest null; 1 blind validation)* | 6 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/iberian_gibraltar.html) |
| 11 | **US East Coast "Torpedo Alley" (`v15.0`)** | NOAA AWOIS | 0 *(honest null; 2 blind validations)* | 9 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/us_east_coast.html) |
| 12 | **Central & Eastern Mediterranean (`v16.0`)** | UKHO ADMIRALTY | 1 *(+ 1 blind validation)* | 10 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/central_eastern_med.html) |
| 13 | **Baltic Sea (`v17.0`)** | UKHO ADMIRALTY | 0 *(honest null; 2 blind validations)* | 10 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/baltic_sea.html) |
| 14 | **Southeast Asia, Malacca & South China Sea (`v25.0`)** | UKHO ADMIRALTY | 1 *(Tier 1)* | 5 | [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/se_asia_malacca_scs.html) |
| | **Combined 14-Theater Total** | **INFOMAR + UKHO + NOAA** | **245 Strictly Unique** | **738** | **0 Collisions** |

## Latest Expansion Highlights (`v13.0` – `v25.0`)

- **Theater 14 — Operation Southeast Asia, Malacca Strait & South China Sea (`v25.0`):** Screened `4,631` UKHO records (`1,667` known, `2,964` unnamed live, `62` prime unidentified) against `1,519` WW1/WW2 regional losses (`1,463` unresolved). Verified Tier 1 **`UKHO_64565 → MV Hosei Maru (ex-MV Poseidon)`** (`738 GRT` Japanese coastal tanker ex-Dutch Shell, sunk 10 April 1945 north of Batavia by *HNLMS O 19*; BP Indonesia 2004 pipeline survey `58.0 × 9.0 m` vs. registered `58.46 × 9.27 m` = `-0.8%` L / `-2.9%` W, `2.83 nm`, `P = 0.715`, `LL +2.17`, `0` other prime unnamed wrecks within `15 nm`), alongside `5` rejections (`SEA-R1`–`SEA-R5`).
- **Theater 13 — Operation Baltic Sea (`v17.0`):** Screened `3,778` UKHO records (`532` known, `3,246` unnamed live, `34` prime unidentified) against `860` WW1/WW2 Baltic losses (`815` unresolved). Honest null result (`0` novel, `10` documented rejection groups `BAL-R1`–`BAL-R10`, including `2` blind validations: German minelayer *Königin Luise* on `UKHO_64894` and the 2009 Swedish-charted WW1 submarine on `UKHO_74229`).
- **Theater 12 — Operation Central & Eastern Mediterranean (`v16.0`):** Screened `5,155` UKHO records (`1,271` known, `3,884` unnamed live, `59` prime unidentified) against `2,582` WW1/WW2 Mediterranean losses (`2,327` unresolved). Verified **`UKHO_103888 → German Siebel ferry SF 220`** (Luftwaffe *Siebelfähre 41* catamaran landing craft mined 28 February 1943 between Sicily and Tunis, lying at `292 m` depth, discovered by side-scan sonar in 2024 with a diagnostic `23.5 × 13.7 m` = `1.72:1` catamaran footprint vs. registered `24.3 × 13.9 m` = `1.75:1`, `4.38 nm` WNW of the German naval log fix, `0` other unnamed wrecks within `10 nm`), alongside `10` documented red-team rejections (`MED-R1`–`MED-R10`, including `1` blind diver validation of *SS Caffaro* on `UKHO_63209`).
- **Theater 9 — Operation Skagerrak, Kattegat & Norwegian Coast (`v13.0`):** Verified **`UKHO_33738 → SS Cygnus`** (1,334 GRT Norwegian steamer sunk 3 July 1940 by *HMS Snapper*, `320 m` depth in the Norwegian Trench, `75.0 m` hull + `75 × 100 m` cargo debris field vs. Lloyd's Register `238.9 × 36.4 ft`, `2.29 nm`, `P = 0.853`, `+3.99 LL`, `0` competing wrecks within `8.0 nm`), alongside `20` red-team rejections (`SK-R1`–`SK-R20`).
- **Theater 10 — Operation Iberian Approaches & Strait of Gibraltar (`v14.0`):** Honest null result (`0` novel attributions, `6` red-team rejections `IB-R1`–`IB-R6`) including a blind validation (`IB-R4`) of **SS *Mardinian*** (torpedoed 19 May 1917 by *U-34*) at `1.25 nm` on unnamed `UKHO_66849`, excluded because Spanish divers already identify it as *"El Cacahué"*.
- **Theater 11 — Operation US East Coast "Torpedo Alley" (`v15.0`):** Screened `6,796` NOAA AWOIS records (`1,382` named, `4,920` live unnamed, `135` prime + `349` deep offshore unnamed) against `373` WW1/WW2 East Coast losses (`195` unresolved). Honest null result (`0` novel attributions, `9` red-team rejections `US-R1`–`US-R9`) with **two blind diver validations**: **USS *S-49* (SS-160)** at `0.92 nm` on `AWOIS_2648` (`US-R1`) and **SS *Bosiljka*** at `0.27 nm` on `AWOIS_14771` (`US-R2`).

## Unified 14-Theater Master Datasets (`Pelagos v25.0`)

All **245 strictly unique verified wrecks** across all 21 theaters are published in unified, zero-collision machine-readable formats:
- **Master CSV (245 wrecks):** [`docs/data/pelagos_v25_master_245_wrecks.csv`](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/data/pelagos_v25_master_245_wrecks.csv)
- **Master GeoJSON (245 features):** [`docs/data/pelagos_v25_master_245_wrecks.geojson`](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/data/pelagos_v25_master_245_wrecks.geojson)
- **Master JSON (245 records):** [`docs/data/pelagos_v25_master_245_wrecks.json`](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/data/pelagos_v25_master_245_wrecks.json)
- **All 738 Red-Team Rejections (CSV):** [`docs/data/pelagos_v25_all_738_rejections.csv`](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/data/pelagos_v25_all_738_rejections.csv)
- **All 738 Red-Team Rejections (JSON):** [`docs/data/pelagos_v25_all_738_rejections.json`](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/data/pelagos_v25_all_738_rejections.json)

## Integrity Guarantee

Every release passes an automated cross-theater zero-collision audit enforcing:
- **0** duplicate hydrographic wreck IDs
- **0** duplicate normalized vessel names
- **0** cross-theater spatial collisions (`≤ 0.5 nm`)
- **0** broken local links across all portal pages, PDFs, GeoJSONs, and CSVs

- **Theater 15 — West Africa, Morocco & Canary Islands (`v25.0`, UKHO ADMIRALTY):** 1 Tier 2 Moderate Proposal (*USS Edward Rutledge (AP-52)* -> `UKHO_40854`, Fedala Roads, `P = 76.8%`, NHHC War Damage Report No. 32), 14 documented red-team rejections (`WAFR-R1`–`WAFR-R14`). [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/west_africa_morocco_canaries.html)
- **Theater 16 — Arctic, Northern Norway & Barents Sea (`v25.0`, UKHO ADMIRALTY):** 1 Tier 2 Moderate Proposal (*U-990* Type VIIC -> `UKHO_55267`, `273 m` depth, `P = 71.4%`, KTB transit kinematics lock), 8 documented red-team rejections (`ARC-R1`–`ARC-R8`). [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/arctic_northern_norway.html)
- **Theater 17 — Gulf of Mexico, Florida Straits & Caribbean (`v25.0`, NOAA AWOIS + BOEM/MMS):** Honest-Null Audit (`0` novel proposals across 1,692 AWOIS records & 470 wartime losses), 14 documented red-team rejections (`GULF-R1`–`GULF-R14`). [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/gulf_mexico_caribbean.html)
- **Theater 18 — U.S. West Coast, Alaska & Pacific Approaches (`v25.0`, NOAA AWOIS):** Honest-Null Audit (`0` novel proposals across 866 AWOIS records & 127 wartime losses), **2 independent blind validations** excluded as already known (*ex-USS S-37* `AWOIS_50325` & *USS PC-815* `AWOIS_50331`), 10 total red-team rejections (`USW-R1`–`USW-R10`). [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/us_west_coast_pacific.html)
- **Theater 19 — Red Sea, Gulf of Aden, Arabian Sea & Persian Gulf (`v25.0`, UKHO ADMIRALTY):** Honest-Null Audit (`0` novel proposals across 2,561 live UKHO records & 329 WW1/WW2 losses), 12 red-team rejections (`RSG-R1`–`RSG-R12`). [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/red_sea_arabian_gulf.html)
- **Theater 20 — Black Sea, Sea of Marmara & Aegean (`v25.0`, UKHO ADMIRALTY):** Honest-Null Audit (`0` novel proposals across 1,943 live UKHO records), **Blind Validation #11** excluded as already known (*SS Sulina* 1942 on unnamed `UKHO_40425` off Odessa), 10 total red-team rejections (`BS-R1`–`BS-R10`). [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/black_sea_aegean.html)
- **Theater 21 — South Atlantic, Brazil, River Plate & Falklands (`v25.0`, UKHO ADMIRALTY):** Honest-Null Audit (`0` novel proposals across 1,422 live UKHO records), 10 red-team rejections (`SAT-R1`–`SAT-R10`). [Dossier](https://mjsechrest2.github.io/pelagos-shipwreck-forensics/south_atlantic_falklands.html)
