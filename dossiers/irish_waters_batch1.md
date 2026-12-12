# Irish Waters — Forensic Attribution Dossier (Batch 1)

**Engine:** Pelagos v4 (IGRF Geomagnetic Reconstruction + Sinkhorn Global Marginals + Multibeam Sonar CV + Adversarial Red-Team Audit)  
**Seabed Dataset:** Geological Survey Ireland / Marine Institute — INFOMAR Shipwrecks FeatureServer (WGS84)  
**Date Compiled:** December 12, 2026

---

## 1. SS *Amstelland* (1917-07-01) → `IE_GSI_shipwk_ID_488`

- **Historical Vessel:** Dutch passenger/cargo steamer, built 1900, owned by Koninklijke Hollandsche Lloyd (Royal Holland Lloyd), 4,334 GRT.
- **Archival Dimensions & Machinery:** **118.68 m** registered length (118.8 m LOA) × **15.57 m** beam × 7.70 m depth; single triple-expansion steam engine with **3 single cylindrical boilers** (*Stichting Maritiem Historische Data* / *Wrecksite*).
- **Loss Circumstance:** Sunk by gunfire (shelled) by German submarine **SM *UC-31*** on 30 June / 1 July 1917, reported **35 nm South of Galley Head**, en route Buenos Aires to Belfast (0 casualties).
- **INFOMAR Survey Target (`CV19_04`):** `IE_GSI_shipwk_ID_488` at **`50.94080° N, 8.56561° W`**, water depth **`102.1 m`**, measured sonar length **`120.0 m`** × width `25.0 m` (with seabed scour).
- **Geomagnetic Proof:** 1917 IGRF declination at Galley Head = **`-18.97°` (18.97° W)**.
  - Unrotated True-bearing projection error: **14.68 nm**
  - 1917 Magnetic-corrected projection error: **3.98 nm** (**+10.69 nm magnetic gain**, `log BF = +2.52`)
- **Visual Multibeam Verification:** Official INFOMAR image (`UNKNOWN_CV1904_GSI488.jpg`) reveals an **intact 120 m steel hull** (consistent with gunfire sinking rather than midships torpedo breakup) with **three distinct high-relief cylindrical boilers sitting abreast amidships**—directly matching *Amstelland*'s archival 3-boiler engineering plant.
- **Status:** Strong unattributed discovery candidate (no prior dive/INFOMAR identification found).

---

## 2. SS *Highcliffe* (1918-09-03) → `IE_GSI_shipwk_ID_148`

- **Historical Vessel:** British cargo steamer, 3,238 GRT, built 1909 by John Readhead & Sons (Yard No. 409), South Shields, for Cliffe Steamship Co. (~102.5 m class length).
- **Loss Circumstance:** Torpedoed and sunk Sept 3, 1918 (1 life lost), reported **13 nm South-East of Tuskar Rock**. *(Distinct from the later 1940 SS Highcliffe wrecked in Shetland.)*
- **INFOMAR Survey Target:** `IE_GSI_shipwk_ID_148` at **`52.10551° N, 5.86207° W`**, water depth **`84.07 m`**, measured sonar length **`105.0 m`** × width **`12.0 m`**.
- **Geomagnetic Proof:** 1918 IGRF declination at Tuskar Rock = **`-17.60°`**.
  - Unrotated True-bearing error: **4.91 nm**
  - 1918 Magnetic-corrected error: **1.24 nm** (**+3.67 nm gain**, Global Marginal Posterior **`91.2%`**, Red-Team Grade **`A+`**)
- **Visual Multibeam Verification:** Official INFOMAR plan-view image (`UNKNOWN_GSI148.jpg`) displays a classic 105 m three-island tramp steamer lying upright with its **bow section cleanly severed forward of the bridge** and surrounded by a deep tidal scour pit—consistent with a forward torpedo strike.

---

## 3. SS *Imataka* (1917-04-23) → `IE_GSI_shipwk_ID_389`

- **Historical Vessel:** British defensively armed cargo steamer (Liverpool), 1,776 GRT (GRT-scaled length ≈ **83.3 m**), carrying frozen meat, rum, and sugar from Demerara to Le Havre.
- **Loss Circumstance:** Torpedoed and sunk by **SM *UC-47*** on April 23, 1917, reported **15 nm SSW of Daunt Rock Lightship** (crew survived).
- **INFOMAR Survey Target (`CV16_04`):** `IE_GSI_shipwk_ID_389` at **`51.49917° N, 8.29467° W`**, water depth **`83.7 m`**, measured sonar length **`86.0 m`** × width `20.0 m`.
- **Geomagnetic Proof:** 1917 IGRF declination = **`-18.72°`**.
  - Unrotated True-bearing error: **4.45 nm**
  - 1917 Magnetic-corrected error: **1.94 nm** (**+2.51 nm gain**, `log BF = +2.63`, Global Marginal Posterior **`99.7%`**, Red-Team Grade **`A+`**)
- **Visual Multibeam Verification:** Official INFOMAR 3D bathymetry (`CV16_04_389_Unknown.PNG`) shows an intact 86 m steel cargo hull with **twin Scotch boilers and triple-expansion engine block towering amidships**.

---

## 4. SS *Iolo* (1917-02-17) → `IE_GSI_shipwk_ID_543`

- **Historical Vessel:** British steam collier, 3,840 GRT, built 1899 by Richardson, Duck & Co., Stockton, for Evan Thomas, Radcliffe & Co., Cardiff.
- **Archival Dimensions:** **351 ft × 48 ft** (**`107.0 m × 14.6 m`**).
- **Loss Circumstance:** Sunk by **SM *U-60*** (Karl Georg Schuster) on Feb 17, 1917, carrying coal from Cardiff to La Spezia, reported **40 nm SbyW of Fastnet Rock** (2 crew lost).
- **INFOMAR Survey Target (`CV21_03`):** `IE_GSI_shipwk_ID_543` at **`50.66037° N, 9.48255° W`**, water depth **`114.8 m`** (128.3 m seabed, ~10 m vertical relief), measured sonar **`100.0 m × 14.0 m`** (beam within 0.6 m).
- **Geomagnetic Proof:** 1917 IGRF declination = **`-19.31°`**.
  - Unrotated True-bearing error: **13.21 nm**
  - 1917 Magnetic-corrected error: **4.27 nm** (**+8.94 nm gain**, `log BF = +5.40`, Global Marginal Posterior **`92.8%`**, Red-Team Grade **`A+`**)
- **Visual Multibeam Verification:** Official INFOMAR 3D render (`UNKNOWN_CV2103_GSI543.jpg`) shows an upright steel bulk collier standing nearly 10 m proud of the flat seabed with distinct fore and aft cargo holds.

---

## 5. Audit & Validation Controls

- **Blind Real-World Validation (`SS Canadian` → `IE_GSI_shipwk_ID_122`):** Independently matched by Pelagos (`160 m`, `51.58657° N, 10.80560° W`, `+15.49 nm` magnetic gain, `log BF = +7.32`). Confirmed against 2019 University of Limerick / MaREI ROV expedition reports that physically dove this exact site and provisionally identified it as *SS Canadian* (INFOMAR's older FeatureServer table still lists it as `Unknown`).
- **False-Positive Elimination (`SS Janvold` ≠ `IE_GSI_shipwk_ID_293`):** Archival audit confirmed *SS Janvold* (1918) is already located and verified by UKHO at `52° 51.95' N, 5° 19.38' W` (15 nm east of `GSI_293`). *Janvold* is excluded from unlocated targets, freeing `GSI_293` (81 m wreck) for Batch 2 re-attribution.
