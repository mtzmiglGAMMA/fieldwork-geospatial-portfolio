# Geospatial Portfolio of Academic and Professional Fieldwork in Mexico

![Python](https://img.shields.io/badge/Python-3.12%2B-1b365d?style=flat-square&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.2%2B-0f766e?style=flat-square)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.8%2B-1d4ed8?style=flat-square)
![Leaflet](https://img.shields.io/badge/Leaflet-1.9.4-199900?style=flat-square)
![CRS](https://img.shields.io/badge/CRS-EPSG%3A4326%20(WGS84%20assumption)-475569?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-334155?style=flat-square)

> **Versión en español:** [README.md](README.md) · **Live Interactive Web Map (GitHub Pages):** [https://mtzmiglgamma.github.io/fieldwork-geospatial-portfolio/](https://mtzmiglgamma.github.io/fieldwork-geospatial-portfolio/)

---

## 1. Project Overview

**Geospatial Portfolio of Academic and Professional Fieldwork in Mexico** (*Environmental Consulting, Biodiversity Research and Spatial Data Analysis*) is a reproducible, bilingual, privacy-hardened spatial portfolio summarizing **204 georeferenced academic and environmental consulting fieldwork records in Mexico** (**203 valid coordinates** aggregated across **79 `0.5° × 0.5°` grid cells** and **22 Mexican states**).

It demonstrates verifiable skills in geospatial QA/QC, Python automation, exact-row deduplication sensitivity analysis, publication-grade 300 DPI thematic cartography, and interactive web mapping.

## 2. Objectives

1. Audit and standardize a multi-source georeferenced fieldwork dataset without altering the original spreadsheet.
2. Transform raw field records into public, privacy-safe spatial evidence containing zero confidential client or site data.
3. Provide a fully reproducible Python pipeline generating `0.5° × 0.5°` grid aggregations, five 300 DPI maps, an interactive Leaflet app, and automated tests.
4. Transparently evaluate exact-row deduplication sensitivity and indirect re-identification risk in low-frequency cells.

## 3. Territorial Scope

* **Mexican federal states covered:** **`22` of `32`** (`7` states in *Estudios ambientales* and `19` states in *Actividad académica*).
* **Active geographic grid:** **`79` cells** at `0.5° × 0.5°` (`23` *Estudios ambientales*, `48` *Actividad académica*, and `8` mixed).
* **Highest concentrations:** Jalisco (`115` valid records across `23` cells), Nayarit (`16` across `7` cells), Chihuahua (`15` original / `9` deduplicated across `7` cells), and Durango (`9` original / `8` deduplicated across `7` cells).

## 4. Data Characteristics

Derived public datasets originate from a local workbook kept outside the repository (`204` rows across two worksheets):

* ***Estudios ambientales* (`122` original rows; `121` valid):** environmental study records linked to `99` site labels across permitting categories (EIA/MIA, forestry land-use change DTU/ETJ, compliance monitoring, modifications, exemptions, and environmental damage studies). These **do not** represent `122` independent projects, clients, or contracts.
* ***Actividad académica* (`82` original rows; `74` after exact-row deduplication):** botanical collecting, herbarium visits, scientific summer campaigns, and lab work.
* **Synthetic example:** [data/examples/synthetic_sample.csv](data/examples/synthetic_sample.csv) provides a 100% fictional schema sample.

## 5. Geospatial Methodology

* **`0.5° × 0.5°` geographic grid:** computed in geographic degrees (`floor(coord * 2) / 2`). Longitudinal ground width varies with latitude (~53.4 km at 16°N vs. ~48.4 km at 29°N); cells are **not** exact 55 km metric squares.
* **Working CRS:** **`EPSG:4326` under a WGS84 assumption**, explicitly noting that the original spreadsheet does not formally declare a datum.
* **Consistent 5-class frequency scheme:** `1–2`, `3–4`, `5–7`, `8–15`, `16+` across all static maps and the web app, grouping `1–2` into a single low-frequency privacy class.
* Full documentation: [methodology/methodology_en.md](methodology/methodology_en.md) and [methodology/data_dictionary.md](methodology/data_dictionary.md).

## 6. Data Quality Control (QA/QC)

Six documented QA/QC rules are applied strictly to derived data ([methodology/data_quality_report.md](methodology/data_quality_report.md)):

| Code | Source Finding | Action Taken on Derived Data |
| :---: | :--- | :--- |
| **INC-01** | *Estudios ambientales* row `67`: Jalisco/Tomatlán recorded above `23°N` (latitudinal inconsistency). | Excluded from clean maps without inventing a coordinate (`204 → 203` valid). |
| **INC-02** | *Estudios ambientales* row `102`: `Holbox` listed under `Querétaro`. | Normalized to **`Quintana Roo`**. |
| **INC-03** | *Actividad académica* rows `16–19`: `4` `Balleza` records listed under `Durango`. | Normalized to **`Chihuahua`**. |
| **INC-04** | *Actividad académica* rows `42, 55, 72, 77`: `Morelia` entered as state name. | Normalized to **`Michoacán`**. |
| **INC-05** | *Actividad académica* row `59`: spelling `San Luís Potosí`. | Normalized to **`San Luis Potosí`**. |
| **INC-06** | *Actividad académica* row `69` (empty municipality) & row `79` (empty locality). | Preserved as `NA` with zero imputation. |

* **DMS vs. Decimal Degrees cross-check:** `0.0°` maximum discrepancy across all `204` rows.
* **Exact-row deduplication sensitivity:** `6` identical row groups in *Actividad académica* (`8` extra rows; `0` in *Estudios ambientales*). Series A (`204` rows → `203` valid, `79` cells) vs. Series B (`196` rows → `195` valid, `79` cells; only `5` northern cells reduce frequency, `0` cells disappear).

## 7. Tools Used

* **Primary pipeline:** Python 3.12 (`pandas`, `openpyxl`, `numpy`, `matplotlib`, `unittest`).
* **Interactive web app:** HTML5, CSS3, JavaScript, `Leaflet 1.9.4`, and public-domain Natural Earth state boundaries.
* **Supplementary R check:** `R/supplementary_analysis.R` (`sf`, `dplyr`, `readr`) reading directly from `data/public/` to guarantee consistency with Python.

## 8. Static Maps & Results

![Map 1: General 0.5° grid coverage](figures/map_01_coverage.png)
![Map 2: Record density by grid cell](figures/map_02_density.png)
![Map 3: Coverage by Mexican state](figures/map_03_states.png)
![Map 4: Distribution by activity type](figures/map_04_activity_types.png)
![Map 5: Original vs. exact-row deduplication sensitivity](figures/map_05_deduplication_comparison.png)

## 9. Interactive Web Application

Open [docs/index.html](docs/index.html) locally in any modern browser or serve it via **GitHub Pages** (`main` branch, `/docs` folder). Users can toggle coverage, density, deduplication sensitivity, and state choropleth layers, filter by category, inspect aggregated cell totals, and review the **Methods and Data Quality** section.

*Live GitHub Pages URL:* [https://mtzmiglgamma.github.io/fieldwork-geospatial-portfolio/](https://mtzmiglgamma.github.io/fieldwork-geospatial-portfolio/) *(deployed from `main` branch, `/docs` folder).*

## 10. Reproducibility

```bash
pip install -r requirements.txt
python src/01_audit_and_anonymize.py --source "/local/path/Participaciones Trabajo de Campo Academico y Laboral.xlsx"
python src/02_generate_maps.py
python src/03_build_interactive_map.py
python src/04_quality_control.py
python -m unittest discover -s tests -v
```

See Windows (including QGIS 3.34 LTR Python), Linux, and macOS setup instructions in [methodology/installation_and_github_guide.md](methodology/installation_and_github_guide.md).

## 11. Limitations

* **No temporal field:** Neither source sheet includes dates or years; no timeline is fabricated from row order.
* **Unverified original datum:** `EPSG:4326` (WGS84) is explicitly documented as a working assumption.
* **Unlabeled exact duplicates:** Without voucher IDs or dates, identical rows in *Actividad académica* are evaluated via sensitivity analysis rather than assumed to be errors.
* **Record-level granularity:** Environmental study rows reflect recorded permitting activities rather than independent contracts or clients.

## 12. Privacy and Data Protection

* The source Excel workbook, exact coordinates, client names, private project titles, and personal identifiers are strictly excluded via `.gitignore` and verified by `src/04_quality_control.py`.
* Low-frequency cells (`n ≤ 2`, `64` of `79` cells) are grouped into a single `1–2` class within broad `0.5° × 0.5°` cells to mitigate indirect re-identification risk while maintaining territorial completeness.

## 13. Credits and Authorship

* **Author:** Dr. Miguel Ángel García Martínez — PhD in Biosystematics, Ecology, and Natural Resource Management (UDG) | ORCID: [0000-0002-8472-7295](https://orcid.org/0000-0002-8472-7295)
* **Base administrative boundaries:** Natural Earth (Public Domain).
* **License (strict scope):** The MIT License ([LICENSE](LICENSE)) applies **exclusively to original code and documentation** authored by the project creator. No open-source license is assigned to third-party or private source data; *Natural Earth* administrative boundaries are Public Domain. Citation metadata: [CITATION.cff](CITATION.cff).
