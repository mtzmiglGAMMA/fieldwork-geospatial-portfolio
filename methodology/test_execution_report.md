# Informe Final de Ejecución de Pruebas Automatizadas y Auditoría de Privacidad

**Fecha de ejecución:** 2026-12-27  
**Entorno ejecutado:** `Python 3.12.5` (`QGIS 3.34.10 LTR / OSGeo4W`), `pandas 2.2.2`, `openpyxl`, `numpy`, `matplotlib 3.8.4`, `unittest`  
**Fuente verificada (externa al repositorio):** `Participaciones Trabajo de Campo Academico y Laboral.xlsx` — SHA-256 intacto: `CED45946DFAA970722BF3792CD62E448C58D2251E8FFE236A56DF8EFDE28B965`

---

## 1. Resultados de la Suite de Pruebas (`python -m unittest discover -s tests -v`)

**Resumen:** **`10 / 10` pruebas ejecutadas y APROBADAS (`OK`, duración `12.912 s`, código de salida `0`)**.

| # | Prueba Ejecutada | Verificación Cubierta | Resultado |
| :-: | :--- | :--- | :---: |
| 1 | `test_01_source_two_sheets_and_204_rows` | Lectura de ambas hojas (*Estudios ambientales* `122` y *Actividad académica* `82`) = `204` filas originales. | **PASS** |
| 2 | `test_02_exact_duplicates_8_extra_rows` | Identificación de `6` grupos idénticos (`8` filas extra) → `196` filas totales (`195` válidas). | **PASS** |
| 3 | `test_03_outlier_exclusion_and_missing_fields_preserved` | Exclusión del outlier latitudinal fila `67` (`203` válidas) y preservación como `NA` de filas `69` y `79` en *Actividad académica*. | **PASS** |
| 4 | `test_04_state_normalizations_inc02_to_inc05` | Normalización de Holbox (`1`), Balleza (`4`), Morelia (`4`) y San Luis Potosí (`1`). | **PASS** |
| 5 | `test_05_dms_to_decimal_degree_consistency` | Recálculo independiente GMS → grados decimales (`diferencia máxima = 0.0° < 1e-6`). | **PASS** |
| 6 | `test_06_grid_generation_79_cells` | Generación exacta de `79` celdas `0.5° × 0.5°` tanto en Serie A (`203`) como en Serie B (`195`), con `5` celdas afectadas. | **PASS** |
| 7 | `test_07_csv_geojson_state_exact_agreement` | Concordancia exacta entre `grid_05deg_aggregated.csv`, `grid_05deg_aggregated.geojson`, `state_summary_public.csv` y `activity_type_summary_public.csv` (`203 = 203`, `195 = 195`, `79 = 79`, `22` estados). | **PASS** |
| 8 | `test_08_interactive_map_html_integrity` | Verificación de estructura, título/subtítulo oficial, sección *Methods and Data Quality*, filtros y selector de series en `docs/index.html`. | **PASS** |
| 9 | `test_09_privacy_and_zero_confidential_files` | Ejecución completa de `src/04_quality_control.py`: `0` archivos prohibidos, `0` fugas de privacidad, `0` bytes nulos. | **PASS** |
| 10 | `test_10_map_reproducibility_from_public_data` | Reproducción desde cero en directorio temporal aislado de los `5` mapas PNG (cabecera `\x89PNG` y tamaño >100 KB verificados). | **PASS** |

---

## 2. Resultados de la Auditoría Automatizada de Calidad y Privacidad (`src/04_quality_control.py`)

* **Estatus global:** **`passed: true`** (`issues: []`)
* **Archivos prohibidos (`.xlsx`, `.xls`, `.doc`, `.docx`, `.pdf`):** **`0`**
* **Archivos de texto escaneados:** **`26+`** (`0` fugas de nombres privados/coordenadas exactas; `0` archivos con corrupción de bytes nulos)
* **Nota de control de calidad en proceso:** En la primera corrida el auditor detectó una coordenada literal en un comentario de `src/01_audit_and_anonymize.py`, la cual fue eliminada de inmediato; la segunda corrida completa confirmó **`0` hallazgos de privacidad**.
* **Cobertura de prueba no ejecutada en este equipo:** `R/supplementary_analysis.R` fue validado sintáctica y lógicamente para consumir exclusivamente `data/public/`, pero **no fue ejecutado** en esta máquina al no estar instalado `Rscript` en el entorno local.
