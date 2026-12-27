# Diccionario de Datos / Data Dictionary

**Proyecto:** Geospatial Portfolio of Academic and Professional Fieldwork in Mexico  
**Sistema de referencia de trabajo:** `EPSG:4326` bajo supuesto `WGS84` *(el datum original no está declarado formalmente en el libro fuente)*.  
**Política de privacidad:** Ningún archivo en `data/public/` contiene coordenadas exactas, nombres de clientes, nombres de proyectos privados ni datos personales.

---

## 1. `data/public/grid_05deg_aggregated.csv` y `grid_05deg_aggregated.geojson`

Cada fila/polígono representa una celda geográfica de **`0.5° × 0.5°`** (en grados geográficos; su ancho longitudinal varía con la latitud) con al menos un registro válido (`79` celdas activas en total).

| Campo CSV | Propiedad GeoJSON | Tipo | Descripción |
| :--- | :--- | :---: | :--- |
| `Cell_ID` | `cell_id` | String | Identificador único de la celda basado en su esquina suroeste (`MX_<LatMin>N_<LonMin>W`). |
| `Lat_Min`, `Lat_Max` | Geometría `Polygon` | Float | Límites sur y norte de la celda en grados decimales (`Lat_Max = Lat_Min + 0.5`). |
| `Lon_Min`, `Lon_Max` | Geometría `Polygon` | Float | Límites oeste y este de la celda en grados decimales (`Lon_Max = Lon_Min + 0.5`). |
| `Centroid_Lat`, `Centroid_Lon` | Derivado de polígono | Float | Centro geométrico aproximado de la celda (`+0.25°`), no corresponde a ningún sitio real. |
| `Total_Registros_Original` | `total` | Integer | Conteo de registros con coordenadas válidas en la Serie A (total nacional = `203`). |
| `Estudios_Ambientales_BiosAgro` | `ambiental` | Integer | Registros válidos procedentes de la hoja *Bios y Agro* (`121` válidos de `122`). |
| `Actividades_Academicas_CUCBA` | `academico` | Integer | Registros válidos procedentes de la hoja *CUCBA* (`82` registros). |
| `Total_Registros_Deduplicado` | `total_dedup` | Integer | Conteo en Serie B tras deduplicación exacta de filas en el archivo fuente (total = `195`). |
| `Academico_Deduplicado` | `academico_dedup` | Integer | Registros de *CUCBA* en Serie B tras deduplicación exacta (`74` registros). |
| `Delta_Deduplicacion` | `delta_dedup` | Integer | Diferencia `Total_Registros_Original - Total_Registros_Deduplicado` (`0` en `74` celdas; `1–3` en `5` celdas). |
| `Clase_Frecuencia` | `clase_frec` | String | Clase de densidad consistente en 5 niveles (`1–2`, `3–4`, `5–7`, `8–15`, `16+`); agrupa baja frecuencia `1–2`. |
| `Clase_Frecuencia_Deduplicada` | `clase_frec_dedup` | String | Clase de densidad correspondiente a la Serie B deduplicada. |
| `Clase_Privacidad_BajaFrec` | `clase_priv` | String | Etiqueta de evaluación preventiva de baja frecuencia (`1–2 (agrupada baja frecuencia)` para `n ≤ 2`). |
| `Baja_Frecuencia_n_le_2` | `baja_frec` | Boolean | Indicador lógico `True` si la celda contiene `1` o `2` registros (`64` de `79` celdas). |
| `Categoria_Dominante` | `categoria` | String | Origen de los registros en la celda: `Estudios ambientales`, `Actividades académicas` o `Mixta`. |
| `MIA_y_Exenciones`, `CUSTF_DTU_y_ETJ`, `Seguimiento_Mod_Otros` | `mia_exencion`, `custf_dtu_etj`, `seg_mod_otros` | Integer | Desglose público agregado por grandes rubros de trámites ambientales (*Bios y Agro*). |
| `Colecta_Botanica`, `Herbarios_y_Lab`, `Verano_Cientifico` | `colecta_botanica`, `herbarios_lab`, `verano_cientifico` | Integer | Desglose público agregado por grandes rubros académicos (*CUCBA*). |
| `Estados_Cubiertos` | `estados` | String | Entidad(es) federativa(s) normalizada(s) asociada(s) a los registros de la celda. |

---

## 2. `data/public/state_summary_public.csv`

Resumen agregado por entidad federativa normalizada (`22` filas; `Σ Total_Registros_Original = 203`; `Σ Total_Registros_Deduplicado = 195`).

| Campo | Tipo | Descripción |
| :--- | :---: | :--- |
| `Estado` | String | Nombre oficial normalizado de la entidad federativa mexicana. |
| `Total_Registros_Original` | Integer | Registros con coordenadas válidas en la entidad (Serie A). |
| `Estudios_Ambientales_BiosAgro` | Integer | Registros válidos de la hoja *Bios y Agro* en la entidad. |
| `Actividades_Academicas_CUCBA` | Integer | Registros de la hoja *CUCBA* en la entidad. |
| `Total_Registros_Deduplicado` | Integer | Registros válidos tras deduplicación exacta de filas (Serie B). |
| `Academico_Deduplicado` | Integer | Registros de *CUCBA* tras deduplicación exacta. |
| `Delta_Deduplicacion` | Integer | Filas exactas descontadas en la entidad (`Chihuahua: 6`, `Durango: 1`, `Sonora: 1`). |
| `Celdas_05deg_Cubiertas` | Integer | Número de celdas `0.5° × 0.5°` distintas donde aparecen registros de la entidad. |
| `Municipios_Registrados_NoNulos` | Integer | Número de nombres de municipio no nulos registrados (conserva valores faltantes como `NA`). |

---

## 3. `data/public/activity_type_summary_public.csv` y `audit_summary_public.json`

* `activity_type_summary_public.csv`: Agrega los `203` registros válidos (y `195` deduplicados) por categoría pública de actividad y origen de hoja (`Bios y Agro` vs. `CUCBA`).
* `audit_summary_public.json`: Resumen estructurado de métricas QA/QC, incidencias corregidas (`INC-01` a `INC-06`), sensibilidad de deduplicación y evaluación de celdas de baja frecuencia.
* `data/examples/synthetic_sample.csv`: Archivo **100% sintético** para inspección de esquema sin exponer datos reales.
