# Reproducible Geospatial Methodology (English)

## 1. Data Source and Integrity of the Original File

The pipeline processes a single local workbook (`Participaciones Trabajo de Campo Academico y Laboral.xlsx`, kept strictly outside the public repository) containing two worksheets:

* ***Estudios ambientales* (`122` records):** environmental study records linked to `99` site labels. Several names repeat across different permitting study types on the same site; therefore, `122` records must **not** be interpreted as `122` independent projects, clients, or contracts.
* ***Actividad académica* (`82` records):** academic and field activity records (botanical collections, herbarium visits, scientific summer programs, and lab work).
* **Original total:** `204` rows. The source Excel workbook is never modified and is excluded from Git via `.gitignore`.

## 2. Spatial Reference System and Coordinate Cross-Check

* The source spreadsheet stores coordinates in both DMS and decimal degrees **without formally declaring a geodetic datum**.
* The workflow adopts **`EPSG:4326` under a WGS84 working assumption**, explicitly noting that the original datum is unverified in the source.
* `src/01_audit_and_anonymize.py` independently recomputes decimal degrees from DMS fields for all `204` rows, confirming **`0.0°` maximum discrepancy**.

## 3. Geographic QA/QC Corrections (Derived Data Only)

1. **INC-01 (Latitudinal outlier excluded):** *Estudios ambientales* row `67` (Jalisco/Tomatlán recorded above `23°N`) is excluded from clean cartography without inventing a replacement coordinate (`204 → 203` valid records).
2. **INC-02 (Holbox):** *Estudios ambientales* row `102` normalized from `Querétaro` to **`Quintana Roo`**.
3. **INC-03 (Balleza):** Four *Actividad académica* rows (`16–19`) normalized from `Durango` to **`Chihuahua`**.
4. **INC-04 (Morelia):** Four *Actividad académica* rows (`42`, `55`, `72`, `77`) normalized from `Morelia` to **`Michoacán`**.
5. **INC-05 (Spelling):** `San Luís Potosí` normalized to **`San Luis Potosí`** (*Actividad académica* row `59`).
6. **INC-06 (Missing fields):** *Actividad académica* row `69` (empty municipality) and row `79` (empty locality) preserved explicitly as `NA`.

## 4. `0.5° × 0.5°` Geographic Grid & Consistent Frequency Classification

* Valid coordinates are binned into `0.5° × 0.5°` cells via `floor(coord * 2) / 2`, producing exactly **`79` cells** from **`203` valid records**.
* **Geometric clarification:** Cells are defined in **geographic degrees (`0.5° × 0.5°`)**. Their east–west ground width varies with `cos(latitude)` (~53.4 km at 16°N vs. ~48.4 km at 29°N); they are **not** exact 55 km metric squares.
* **Consistent 5-class density scheme:** `1–2`, `3–4`, `5–7`, `8–15`, and `16+` are applied identically across static maps and the interactive Leaflet application. Grouping low-frequency cells (`1–2`, `64` cells) reduces indirect re-identification risk while preserving 100% territorial coverage.

## 5. Exact-Row Deduplication Sensitivity Analysis

Six groups of identical rows (**`8` extra rows**) exist in *Actividad académica* (`0` in *Estudios ambientales*). Because the workbook lacks dates or voucher IDs, identical rows are not assumed to be errors; both statistical views are published transparently:

* **Series A (Original records):** `204` rows → `203` valid coordinates → **`79` cells**, `22` states.
* **Series B (Exact-row deduplication):** `196` rows → `195` valid coordinates → **`79` cells**, `22` states (only `5` northern cells in Chihuahua, Durango, and Sonora change counts by `-1` to `-3`; zero cells disappear).

## 6. Temporal Limitations

Neither worksheet contains a date or year column. Consequently, no dates are inferred from row order, and the previous temporal map was retired from the primary map suite.

## 7. Primary Python Pipeline & Supplementary R Verification

* **Primary pipeline:** `Python 3.12+` (`src/01_audit_and_anonymize.py` → `src/02_generate_maps.py` → `src/03_build_interactive_map.py` → `src/04_quality_control.py`).
* **Supplementary R check:** `R/supplementary_analysis.R` reads directly from `data/public/` to guarantee 100% statistical agreement with Python.
