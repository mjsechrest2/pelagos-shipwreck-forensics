# Operation Irish Waters — Batch 13 Forensic Dossier (Pelagos v5.0)

**Date:** 2026-12-12  
**Engine:** Pelagos v5.0 (63 Locked Anchors · 48 Bridged U-Boat Patrols · HSV Sonar Relief Classifier · WW2 Cubic-Root Enricher)  
**Targets Audited:** 6 INFOMAR Multibeam Wrecks (`GSI_210`, `GSI_546`, `GSI_121`, `GSI_515`, `GSI_18`, `GSI_463`)  
**Outcome:** **5 Visually Verified Attributions** (4 WW1 · 1 WW2) + **1 Transparent Red-Team Rejection** (*Johnny Toole* on `GSI_463`)  
**Cumulative Irish Waters Totals:** **82 INFOMAR Targets Inspected → 68 Cataloged Wrecks** (65 Visually Verified: **52 WW1 · 13 WW2** + **3 Ground-Truth Controls & Blind Validations**) & **10 Red-Team Audits**

---

## 1. Visually Verified Batch 13 Attributions

### 1.1 SS *Manchester Inventor* (1917) — `GSI_121` (WW1 · `+14.36 nm` IGRF-14 Gain)
- **Historical Loss:** 18 January 1917 · 4,112 GRT British cargo steamer, torpedoed and sunk by *U-57*.
- **INFOMAR Target:** `51.5672°N, -10.8291°W` · Depth `159.5 m` · Sonar `98.0 m × 22.0 m` vs archival `111.1 m` (`-11.8%`).
- **Pelagos v5 Metrics:** **`+14.36 nm` IGRF-14 magnetic gain (`log BF = +7.70`)**, `2.87 nm` from rotated fix, `P = 45.1%`, Grade `B`.
- **Visual Multibeam Forensic Read:** Deep-water 3D multibeam grid confirming a 98 m steel steamer with a proud red-orange midships engine/boiler superstructure and clean forward/aft hull sections.

### 1.2 SS *Copeland* (1917) — `GSI_210` (WW1)
- **Historical Loss:** 3 December 1917 · 1,184 GRT British cargo steamer, torpedoed and sunk by *U-57*.
- **INFOMAR Target (`KRY17_02`):** `52.0756°N, -6.2428°W` · Depth `71.6 m` · Sonar `70.0 m × 12.0 m` vs archival `72.6 m` (**`-3.6%`**).
- **Pelagos v5 Metrics:** `P = 45.0%`, Grade `B`, **`+3.92 LL` clean separation**, `0` competing losses within 6 nm, `2.83 nm` from fix.
- **Visual Multibeam Forensic Read:** Intact upright steel steamer with a glowing aft/midships machinery block, pointed bow with deep scour pit, and sweeping tidal sand ribbons.

### 1.3 SV *Eugène Pergeline* (1917) — `GSI_546` (WW1 · Textbook Steel Barque)
- **Historical Loss:** 15 March 1917 · 2,203 GRT French 3-masted steel barque, sunk by *U-54*.
- **INFOMAR Target (`KRY21_03`):** `51.0864°N, -9.6418°W` · Depth `112.5 m` · Sonar `75.0 m × 16.0 m` vs archival `83.0 m` (`-9.6%`).
- **Pelagos v5 Metrics:** `P = 47.8%`, Grade `B`, `2.22 nm` from reported fix.
- **Visual Multibeam Forensic Read:** Textbook steel sailing barque — completely hollow open-hold hull outline with crisp gunwales and **zero midships boilers or engine superstructure**.

### 1.4 SV *Mabella* (1917) — `GSI_515` (WW1 · Steel Barque)
- **Historical Loss:** 1 March 1917 · 1,637 GRT Norwegian 3-masted steel barque, sunk by *UC-43*.
- **INFOMAR Target (`KRY20_02`):** `51.3011°N, -8.7070°W` · Depth `94.1 m` · Sonar `66.0 m × 12.0 m` vs archival `81.1 m` (`-18.6%`).
- **Pelagos v5 Metrics:** `P = 47.9%`, Grade `B`, **`+2.70 LL` clean separation**, `0` competing losses within 6 nm.
- **Visual Multibeam Forensic Read:** Low-relief (`~2.5 m` off seabed) sailing hull lacking any central boiler stack, showing only low forecastle and poop end-peaks.

### 1.5 SS *Betty* (1940) — `GSI_18` (**WW2 #13**)
- **Historical Loss:** 14 August 1940 · British cargo steamer sunk NW of Ireland.
- **INFOMAR Target:** `55.8468°N, -8.2918°W` · Depth `155.2 m` · Sonar `69.0 m × 20.0 m` · `2.31 nm` from fix.
- **Pelagos v5 Metrics:** `P = 46.8%`, Grade `B`, `+1.96 LL` separation, `0` competing losses within 6 nm.
- **Visual Multibeam Forensic Read:** Deep-water 3D grid showing a broken 69 m steel hull with two distinct elevated sections separated by a breakup trough *(archival GRT verification pending)*.

---

## 2. Red-Team Audit / Rejection #10

### 2.1 *Johnny Toole* (1918) on `GSI_463` — **REJECTED (Wooden Ketch vs. Metallic Hull)**
- **Forensic Basis:** Archival records confirm *Johnny Toole* (shelled by *U-105* 3 nm S of Tuskar Rock on 29 April 1918) was an **84-ton wooden Newport coal ketch** (~21–24 m), which cannot survive a century intact in strong Wexford tidal sandwaves. `GSI_463` is a coherent, proud **32 m metallic hull** sitting across deep sandwaves — a clear hull-material and size mismatch.
