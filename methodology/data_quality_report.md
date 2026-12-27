# Informe de Control de Calidad, Privacidad y Reproducibilidad

**Fecha de auditoría:** 2026-12-27  
**Repositorio:** `fieldwork-geospatial-portfolio`  
**Fuente auditada (externa al repositorio):** `Participaciones Trabajo de Campo Academico y Laboral.xlsx` (`204` filas en `2` hojas; archivo original intacto y excluido).

---

## 1. Inventario y Comparativa frente a la Versión Inicial (`04_PROYECTO_GITHUB`)

Se respaldó íntegra la versión inicial de Prompt 3 (`22` archivos) con manifiesto SHA-256 en `03_PORTAFOLIO_GEOESPACIAL/04_RESPALDO_VERSION_INICIAL_PROMPT3/`. La auditoría de la versión inicial detectó seis hallazgos que fueron corregidos en esta implementación definitiva:

1. **Corrupción de bytes nulos (`\x00`)** en `README.md`, `README_EN.md` y `docs/diccionario_datos.md` → reescritos íntegramente en UTF-8 limpio (`0` bytes nulos).
2. **Inconsistencia de totales en `state_summary_public.csv`:** la versión inicial sumaba `204` registros (incluyendo el outlier excluido de Jalisco = `116`) mientras la cuadrícula sumaba `203` → corregido para concordancia exacta `203 = 203` (Serie A) y `195 = 195` (Serie B) entre CSV, GeoJSON, resumen estatal y resumen de actividades.
3. **Ausencia de análisis de sensibilidad por deduplicación (`204 → 196` / `203 → 195`)** → implementado y graficado en `figures/map_05_deduplication_comparison.png` y en `docs/index.html`.
4. **Presencia de mapa temporal no respaldado por fechas en el Excel** (`Mapa_05_Linea_Temporal...`) y referencia inexacta a *"~55 km"* → mapa temporal retirado del conjunto principal; dimensión longitudinal variable por latitud documentada en todos los mapas y textos.
5. **Scripts fragmentados con dependencias no instaladas (`geopandas`, `folium`) y error en `03_analysis_and_maps.R` (`sum(grid_sf)`)** → flujo Python consolidado y ejecutado de extremo a extremo con `pandas`, `openpyxl`, `numpy` y `matplotlib`; script R corregido para consumir únicamente `data/public/`.
6. **Falta de pruebas automatizadas y de auditoría automática de privacidad** → implementados `src/04_quality_control.py` y `tests/test_geospatial_pipeline.py`.

---

## 2. Bitácora de Incidencias Geográficas QA/QC (`INC-01` a `INC-06`)

| Código | Hoja y Fila(s) | Hallazgo en Fuente Original | Tratamiento en Datos Derivados | Impacto Estadístico |
| :---: | :--- | :--- | :--- | :--- |
| **INC-01** | `Estudios ambientales`, fila `67` | Registro en Jalisco/Tomatlán con latitud por encima de `23°N` (inconsistencia geográfica severa respecto a Jalisco). | **Excluido** de la cartografía limpia sin inventar la coordenada correcta. | `204 → 203` registros válidos (`122 → 121` en *Estudios ambientales*). |
| **INC-02** | `Estudios ambientales`, fila `102` | Entidad capturada como `Querétaro` para localidad `Holbox` (coordenadas en Quintana Roo). | Normalizado a **`Quintana Roo`** en datos derivados. | *Estudios ambientales*: `7` estados reales (no `8`). |
| **INC-03** | `Actividad académica`, filas `16–19` | `4` registros en `Balleza` atribuidos a `Durango` (geográficamente Chihuahua). | Normalizados a **`Chihuahua`** en datos derivados. | Chihuahua `+4`, Durango `-4`. |
| **INC-04** | `Actividad académica`, filas `42, 55, 72, 77` | `4` registros con `Morelia` en la columna de entidad federativa (incl. municipio Hidalgo / Los Azufres). | Normalizados a **`Michoacán`** en datos derivados. | Michoacán = `4` registros válidos. |
| **INC-05** | `Actividad académica`, fila `59` | Ortografía `San Luís Potosí` (tilde indebida). | Normalizado a **`San Luis Potosí`**. | Consistencia nominal en `22` estados. |
| **INC-06** | `Actividad académica`, filas `69` y `79` | Fila `69`: municipio vacío (Chiapas). Fila `79`: localidad vacía (Jalisco, Tecalitlán). | Preservados como **`NA`** sin imputar valores. | `0` localidades ni municipios inventados. |

*(Observación complementaria registrada sin alterar la regla de las 6 incidencias: la fila `15` de Actividad académica menciona "Hidalgo del Parral" capturado en Durango; se deja constancia para revisión futura del candidato con libreta de campo.)*

---

## 3. Análisis de Sensibilidad por Deduplicación Exacta (`204 → 196` / `203 → 195`)

* **Grupos idénticos en *Actividad académica*:** `6` grupos (`8` filas adicionales por repetición exacta). **En *Estudios ambientales*:** `0` filas duplicadas exactas.
* **Efecto espacial:** Las **`79` celdas** y **`22` estados** permanecen **100% activos**. Únicamente **`5` celdas** ajustan su frecuencia:

| Celda `0.5° × 0.5°` | Entidad(es) | Serie A (Original) | Serie B (Deduplicación Exacta) | Δ |
| :--- | :--- | :---: | :---: | :---: |
| `MX_26.5N_106.5W` | Chihuahua; Durango | `5` | `2` | `-3` |
| `MX_29.0N_107.0W` | Chihuahua | `4` | `2` | `-2` |
| `MX_28.0N_109.0W` | Chihuahua; Sonora | `5` | `4` | `-1` |
| `MX_23.5N_106.0W` | Durango | `2` | `1` | `-1` |
| `MX_27.0N_108.0W` | Chihuahua | `2` | `1` | `-1` |

---

## 4. Auditoría de Privacidad y Riesgo de Identificación Indirecta

* **Elementos prohibidos verificados (`0` hallazgos):** Excel original (`.xlsx`), coordenadas exactas, nombres de clientes, nombres de proyectos privados, RFC/CURP, domicilios, contratos y documentos confidenciales.
* **Evaluación de celdas de baja frecuencia (`n ≤ 2`):**
  * Del total de `79` celdas activas, `49` presentan `n = 1` y `15` presentan `n = 2` (`64` celdas = `81.0%` del total de celdas, concentrando `79` registros = `38.9%` de los registros válidos).
  * **Decisión documentada:** Suprimir las `64` celdas de baja frecuencia destruiría el `81%` de la cobertura territorial del portafolio. Dado que cada celda abarca `0.5° × 0.5°` (~2,600 a 2,900 km²) y carece por completo de coordenadas puntuales, fechas, clientes y nombres de proyecto, el riesgo de reidentificación puntual ya es muy bajo; como salvaguarda adicional, **todas las representaciones de densidad agrupan `1` y `2` en una sola clase de baja frecuencia (`1–2`)** en mapas estáticos y en la aplicación interactiva.
* **Protección preventiva:** `.gitignore` excluye explícitamente `*.xlsx`, `*.xls`, `*.doc`, `*.docx`, `*.pdf`, `data/raw/`, `data/private/` y `01_DATOS_FUENTE/`.
