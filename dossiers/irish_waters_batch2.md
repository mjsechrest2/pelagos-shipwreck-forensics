# Operation Irish Waters — Forensic Dossier (Batch 2)

**Theater:** Irish Continental Shelf & Approaches (Geological Survey Ireland / INFOMAR Multibeam Survey)  
**Pipeline:** Pelagos v4 (IGRF-14 Historical Geomagnetic Rotation + U-Boat Patrol Kinematics + Sinkhorn-Knopp Global 1-to-1 Posteriors + Manual Multibeam Sonar Visual Inspection + Archival Red-Team Screening)  
**Date:** December 12, 2026  

---

## Executive Summary

Batch 2 expands visual multibeam sonar and archival verification across seven additional high-priority INFOMAR targets, while incorporating verified archival exclusions (`SS Janvold`, `TSS Aska`, and ROV-confirmed `SS Canadian`) back into the Pelagos v4 global solver.

- **3 High-Confidence Visual & Geomagnetic Matches:** **SS *Zeta*** (`IE_GSI_shipwk_ID_336`), **SV *Alma*** (`IE_GSI_shipwk_ID_471`), and **SV *Lucipara*** (`IE_GSI_shipwk_ID_173`).
- **2 Cautious / Crowded-Zone Candidates (Held for Further Screening):** **SS *Eugenia*** (`IE_GSI_MI_shipwk_ID_646`, partially buried across sandwaves) and **SS *Bulgarian*** (`IE_GSI_shipwk_ID_563`, `+14.19 nm` IGRF gain at 167.2 m depth, but inside a crowded 5-loss Western Approaches zone).
- **1 Critical Visual Red-Team Rejection:** **`IE_GSI_shipwk_ID_478` ≠ SV *Cardonia*** — despite a clean mathematical match (`+2.45 nm` geomagnetic gain, `+3.0%` length error), direct visual inspection of the INFOMAR multibeam imagery revealed a prominent high-relief central machinery/boiler cluster inconsistent with *Cardonia*'s sail-only rig.
- **1 Archival False Positive Eliminated & Global Re-Solve:** **TSS *Aska*** (WW2, 1940) was confirmed to have drifted ashore onto Cara Island, Scotland (4–10 m depth), eliminating her from `IE_GSI_shipwk_ID_118`. After excluding both *TSS Aska* and *SS Janvold* (UKHO-confirmed 15 nm east of `GSI_293`), the re-solved Pelagos v4 Sinkhorn-Knopp model cleanly left **both `GSI_293` (81 m) and `GSI_118` (143 m) unassigned** rather than forcing a spurious WW1/WW2 match above the null hypothesis threshold (`NULL_LL = -6.2`).

![Batch 2 Multibeam Sonar Evidence Plate](../visuals/pelagos_irish_batch2_evidence_plate.png)

---

## 1. Verified High-Confidence Candidates

### 1.1 SS *Zeta* (1917) → `IE_GSI_shipwk_ID_336` — **STRONG MATCH (Grade A)**
- **Historical Loss:** British steam collier, 2,269 GRT (built J.L. Thompson, 1888), torpedoed/mined by **SM `UC-51`** on **14 September 1917**, reported **8 nm SbyW of Mine Head**, Co. Waterford/Cork. Crew survived.  
  - Sources: [Wrecksite (14 September losses)](https://www.wrecksite.eu/wrecked-on-this-day.aspx?Cj5VvbX2V9t6/XjlNz2THQ==), `uboat.net/wwi/ships_hit/6850.html`.
- **Seabed Target:** `IE_GSI_shipwk_ID_336` at `51.84073°N, -7.58448°W`, depth **61.19 m** (INFOMAR survey `CV12_03`).
- **Geomagnetic & Dimensional Match:**
  - 1917-09-14 IGRF Declination: **`-18.40°`**
  - Bearing error: `d_true = 2.04 nm` → **`d_mag = 1.50 nm`** (`+0.54 nm` magnetic gain, `log BF = +0.50`)
  - Hull length: **100.0 m × 19.0 m** sonar vs **90.6 m** GRT-scaled estimate (`+10.4%`, widened by amidships structural splay)
  - Global Sinkhorn Posterior: **`85.6%`** (`+1.08 LL` over runner-up)
- **Visual Multibeam Sonar Inspection (`UNKNOWN_336.jpg`):** Intact steel steamship hull splayed open amidships with a prominent high-relief red/orange boiler-and-engine complex and strong surrounding seabed scour—directly consistent with a torpedo or mine strike on a late-19th-century collier.
- **Red-Team Caveat:** Mine Head lies in a crowded inshore graveyard (4 other unlocated losses within 6 nm), so ROV/diver verification of builder's plate or engine specs is recommended for formal confirmation.

### 1.2 SV *Alma* (1917) → `IE_GSI_shipwk_ID_471` — **STRONG MATCH (Grade A+)**
- **Historical Loss:** Russian Empire schooner, 335 GRT, shelled and sunk by **SM `U-70`** on **13 March 1917** off Wexford at approximately `51°35'N, 7°35'W`.  
  - Sources: [Wikipedia — List of shipwrecks in March 1917](https://en.wikipedia.org/wiki/List_of_shipwrecks_in_March_1917), [SM U-70](https://en.wikipedia.org/wiki/SM_U-70).
- **Seabed Target:** `IE_GSI_shipwk_ID_471` at `51.45471°N, -7.67900°W`, depth **78.9 m** (INFOMAR survey `MAL18_02`).
- **Spatial & Dimensional Match:**
  - Distance from reported coordinate: **8.52 nm** (no landmark bearing reported)
  - Hull length: **44.0 m × 9.5 m** sonar vs **45.0 m** GRT-scaled estimate (**`-2.2%`** error)
  - Global Sinkhorn Posterior: **`99.2%`** (`+5.00 LL` clean separation over runner-up; 0 competing losses within 6 nm)
- **Visual Multibeam Sonar Inspection (`GSI_471_UNKNOWN.jpg`):** Remarkably intact upright 44 m hull with a pronounced red/yellow raised bow/forecastle peak, clean tapered stern, an open hollow cargo hold bounded by gunwales, and **zero central steam boiler or funnel machinery mound**, strongly matching a sailing schooner.
- **Forensic Note:** Because wooden hulls often degrade faster over a century unless carrying dense cargo or built with iron/composite framing, archival confirmation of *Alma*'s hull construction (iron/composite vs. wood) and cargo is a high-value next check.

### 1.3 SV *Lucipara* (1917) → `IE_GSI_shipwk_ID_173` — **GEOMAGNETIC + PATROL-TRACK MATCH**
- **Historical Loss:** 4-masted iron barque, 1,943 GRT (built Russell & Co., 1885; exact dimensions **`81.4 m × 12.2 m`**), sunk by **SM `U-87`** on **26 May 1917**, reported **45 nm NW of Inishtrahull** (`55°55'N, 8°25'W`) on the same day as *Saint Mirren*.  
  - Sources: [Wikimedia Commons — *Lucipara* (1885)](https://commons.wikimedia.org/wiki/Category:Lucipara_(ship,_1885)), [SM U-87 War Diary (KTB)](https://w.uboatarchive.net/SMU-87/KTBSM87-1.htm).
- **Seabed Target:** `IE_GSI_shipwk_ID_173` at `55.68749°N, -8.45420°W`, depth **97.99 m** (INFOMAR survey `CE03_03`).
- **Geomagnetic, Kinematic & Dimensional Match:**
  - 1917-05-26 IGRF Declination: **`-19.43°`**
  - Bearing error: `d_true = 18.70 nm` → **`d_mag = 3.87 nm`** (**`+14.83 nm` magnetic gain**, **`log BF = +5.18`**)
  - U-Boat Patrol Kinematics: Confirmed **`15.5 nm`** from `U-87`'s already-located same-day victim *Saint Mirren* (`+0.45 LL` kinematic bonus)
  - Hull length: **80.0 m** sonar vs **81.4 m** exact archival length (**`-1.7%`** error)
  - Separation: **`+3.52 LL`** over runner-up; 0 competing losses within 6 nm
- **Visual Multibeam Sonar Inspection (`UNKNOWN_GSI173_3D_4m_600.jpg`):** Long, narrow, low-profile 80 m iron hull with **no central steam boiler mound**—matching an iron sailing barque. The recorded 7.0 m sonar beam (narrower than *Lucipara*'s 12.2 m original beam, likely due to collapsed/buried hull sides) reduced the raw Sinkhorn posterior (`42.2%`), making this an ideal candidate for high-resolution ROV/side-scan confirmation.

---

## 2. Cautious & Crowded-Zone Candidates (Held for Further Screening)

### 2.1 SS *Eugenia* (1917) → `IE_GSI_MI_shipwk_ID_646` — **PARTIALLY BURIED / BEARING DISCREPANCY**
- **Historical Loss:** Italian cargo steamer, 4,835 GRT (**`117.35 m × 15.15 m`**, triple-expansion engine), torpedoed by **SM `U-55`** on **6 August 1917**. Wikipedia lists `7.5 nmi WNW of Fastnet Rock`, whereas [Wrecksite (`59404`)](https://www.wrecksite.eu/wreck.aspx?59404) lists `7–7.5 miles WSW of Fastnet`.
- **Seabed Target:** `IE_GSI_MI_shipwk_ID_646` at `51.34365°N, -9.88348°W`, depth **84.8 m**, sonar **100.0 m × 18.0 m** (`P = 99.0%`, `log BF = +5.05`, Grade `A+` in automated scoring).
- **Visual Sonar Assessment (`CV14_03_Wk13_GSI646_UNKNOWN.jpg`):** The wreck lies heavily embedded and broken across large seabed sandwaves/ridges, which explains the `100 m` exposed length vs `117.35 m` true length (`-14.8%`). Notably, `GSI_646` lies ~10.8 nm WSW of Fastnet, aligning closely with Wrecksite's WSW bearing. Held as a **Plausible / Partially Buried Candidate** pending sub-bottom or diver confirmation.

### 2.2 SS *Bulgarian* (1917) → `IE_GSI_shipwk_ID_563` — **DEEP-WATER GEOMAGNETIC CANDIDATE (Crowded Zone)**
- **Historical Loss:** British cargo steamer (ex-*Clan MacIntyre*, built 1891, Ellerman Lines), 2,515 GRT (**`312 × 39 × 23.5 ft` = `95.1 m × 11.9 m`**), torpedoed by **SM `U-84`** (Walter Roehr) on **20 January 1917**, 50 nm W of Fastnet Rock while carrying iron ore from Cartagena to Garston (14 killed, 9 POWs).  
  - Sources: [Dictionary of Disasters at Sea during the Age of Steam](https://bel-memorial.org/books/Dictionary_of_Disasters_at_Sea_during_the_Age_of_Steam.pdf), [Isle of Wight Memorials (C.F. Fryer)](http://www.isle-of-wight-memorials.org.uk/people_f/fryer_cf.htm), [SM U-84 — Wikipedia](https://en.wikipedia.org/wiki/SM_U-84).
- **Seabed Target:** `IE_GSI_shipwk_ID_563` at `51.10529°N, -10.91458°W`, depth **167.2 m** (INFOMAR `TC22_02`).
- **Geomagnetic & Visual Assessment (`UNKNOWN_TC22_02_GSI_563.jpg`):** 1917-01-20 declination (`-19.32°`) yields a massive **`+14.19 nm` magnetic gain** (`d_true = 16.60 nm` → `d_mag = 2.40 nm`, `log BF = +1.77`). The 3D bathymetric mesh shows a dramatic 84.0 m × 13.0 m deep-water steel hull standing ~8–9 m proud of the seabed (176 m → 167.3 m) with one end collapsed/broken (accounting for the ~11 m shortfall from 95.1 m). However, the Red-Team Auditor flagged **5 unlocated losses within 6 nm** and only `+0.71 LL` margin over the runner-up (`P = 27.5%`, Grade `C`), so this remains a **Deep-Water Candidate** rather than a confirmed attribution.

---

## 3. Visual Red-Team Rejections & Archival Exclusions

### 3.1 Visual Rejection: `IE_GSI_shipwk_ID_478` ≠ SV *Cardonia* (1916)
- **What Math Suggested:** SV *Cardonia* (2,185 GRT, 3-masted steel full-rigged sailing ship, `83.5 m × 12.4 m`, torpedoed by `U-67` 20 nm S of Fastnet on 16 April 1916; [Wrecksite](https://wrecksite.eu/wreck.aspx?207417)) matched `GSI_478` (`86.0 m × 18.0 m`, depth `113.1 m`) with `+2.45 nm` geomagnetic gain and `+3.0%` length match.
- **What Visual Sonar Caught (`UNKNOWN_MAL18_04_GSI478.jpg`):** Directly amidships sits a **distinct high-relief yellow machinery/boiler-like cluster**. Because *Cardonia* was a pure sailing ship with no steam boilers, visual inspection **rejects** `GSI_478` as *Cardonia* and reclassifies `GSI_478` as an ~86 m steamship.

### 3.2 Archival Elimination: TSS *Aska* (1940) ≠ `IE_GSI_shipwk_ID_118`
- **Archival Fact:** The British cargo liner **TSS *Aska*** (8,323 GRT, `135.3 m × 18.6 m`) was bombed off Rathlin Island on 16 September 1940, abandoned burning, and **drifted ashore onto Cara Island, Scotland, sinking in 4–10 m** ([Wrecksite `11485`](https://www.wrecksite.eu/wreck.aspx?11485), [WartimeNI](https://archives.wartimeni.com/person/ernest-almayrac/)). She cannot be `GSI_118` (143 m wreck in 60.2 m depth off Donegal).
- **Global Re-Solve Outcome:** After adding `TSS Aska`, `SS Janvold` (UKHO-confirmed 15 nm E of `GSI_293`), and ROV-confirmed `SS Canadian` (`GSI_122`) to `VERIFIED_OR_EXCLUDED` in `src/pelagos_v4_pipeline.py` and re-running the global Sinkhorn-Knopp solver:
  - Total global assignments updated from `175` → **`172`** (`6 A+`, `7 A`, `53 B`, `75 C`, `31 FLAGGED`).
  - **Both `IE_GSI_shipwk_ID_293` (81 m) and `IE_GSI_shipwk_ID_118` (143 m) returned Unassigned** — confirming that no remaining WW1/WW2 loss in the 508-ship catalog clears the null-hypothesis likelihood floor (`NULL_LL = -6.2`). Both wrecks are strong candidates for pre-1914, peacetime, or uncatalogued WW2 losses.
