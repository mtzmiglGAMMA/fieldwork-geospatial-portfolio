# Portafolio Geoespacial de Trabajo de Campo Académico y Profesional en México

![Python](https://img.shields.io/badge/Python-3.12%2B-1b365d?style=flat-square&logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-2.2%2B-0f766e?style=flat-square)
![Matplotlib](https://img.shields.io/badge/Matplotlib-3.8%2B-1d4ed8?style=flat-square)
![Leaflet](https://img.shields.io/badge/Leaflet-1.9.4-199900?style=flat-square)
![CRS](https://img.shields.io/badge/CRS-EPSG%3A4326%20(WGS84%20assumption)-475569?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-334155?style=flat-square)

> **English version:** [README_EN.md](README_EN.md) · **Interactive Web Map (GitHub Pages):** [https://mtzmiglgamma.github.io/fieldwork-geospatial-portfolio/](https://mtzmiglgamma.github.io/fieldwork-geospatial-portfolio/)

---

## 1. Presentación del Proyecto

**Geospatial Portfolio of Academic and Professional Fieldwork in Mexico** (*Environmental Consulting, Biodiversity Research and Spatial Data Analysis*) es un proyecto geoespacial reproducible, bilingüe y diseñado bajo privacidad por defecto (*privacy by design*) que documenta, audita y visualiza la cobertura territorial de **204 registros georreferenciados de actividades académicas y de estudios ambientales en México** (**203 coordenadas válidas** agregadas en **79 celdas de `0.5° × 0.5°`** y **22 entidades federativas**).

El repositorio demuestra competencias verificables en control de calidad geoespacial (QA/QC), automatización en Python, análisis de sensibilidad ante duplicados exactos, cartografía temática de publicación (300 DPI) y desarrollo de aplicaciones cartográficas interactivas web.

## 2. Objetivos

1. Auditar y normalizar una base georreferenciada heterogénea sin alterar el archivo fuente original.
2. Transformar registros de campo en evidencia cartográfica pública, transparente y libre de información confidencial.
3. Reproducir de extremo a extremo la agregación en cuadrícula de `0.5° × 0.5°`, los cinco mapas estáticos y la aplicación web interactiva mediante código versionado y pruebas automatizadas.
4. Evaluar de manera explícita la sensibilidad espacial de duplicados exactos y el riesgo de identificación indirecta en celdas de baja frecuencia.

## 3. Alcance Territorial

* **Entidades federativas cubiertas:** **`22` de `32`** estados de México (`7` estados en registros de estudios ambientales *Bios y Agro* y `19` estados en registros de actividades académicas *CUCBA*, con traslape territorial en `4` entidades).
* **Cuadrícula geográfica activa:** **`79` celdas** de `0.5° × 0.5°` (`23` exclusivamente de estudios ambientales, `48` exclusivamente académicas y `8` de cobertura mixta).
* **Principales concentraciones:** Jalisco (`115` registros válidos en `23` celdas), Nayarit (`16` registros en `7` celdas), Chihuahua (`15` originales / `9` deduplicados en `7` celdas) y Durango (`9` originales / `8` deduplicados en `7` celdas).

## 4. Características de los Datos

Los datos derivados provienen de un libro local externo al repositorio (`204` filas en dos hojas):

* **Registros de estudios ambientales de la hoja `Bios y Agro` (`122` filas originales; `121` válidas):** corresponden a `99` denominaciones de proyecto/localidad asociadas a distintos tipos de trámite ambiental (MIA, DTU-CUSTF, ETJ, seguimiento de condicionantes, modificaciones, exenciones y estudios de daños). **No** equivalen a `122` proyectos independientes, clientes ni contratos.
* **Registros de actividades académicas y de campo de la hoja `CUCBA` (`82` filas originales; `74` tras deduplicación exacta):** colectas botánicas, consultas de herbarios, veranos científicos y trabajo de laboratorio.
* **Archivo de ejemplo:** [data/examples/synthetic_sample.csv](data/examples/synthetic_sample.csv) ilustra el esquema con datos 100% sintéticos.

## 5. Metodología Geoespacial

* **Agregación en cuadrícula `0.5° × 0.5°`:** calculada en grados geográficos (`floor(coord * 2) / 2`). Su extensión longitudinal varía con la latitud (~53.4 km a 16°N frente a ~48.4 km a 29°N); **no** corresponde a cuadrados métricos exactos de 55 km.
* **Sistema de referencia espacial:** se emplea **`EPSG:4326` bajo el supuesto operativo WGS84**, dado que la hoja original no declara formalmente su datum.
* **Clasificación consistente de frecuencia:** 5 clases continuas (`1–2`, `3–4`, `5–7`, `8–15`, `16+`) en todos los mapas estáticos y en la aplicación web, agrupando `1–2` como clase preventiva de baja frecuencia.
* Documentación completa en [methodology/methodology_es.md](methodology/methodology_es.md) y [methodology/data_dictionary.md](methodology/data_dictionary.md).

## 6. Proceso de Control de Calidad (QA/QC)

Se aplicaron y documentaron seis reglas de control de calidad únicamente sobre los datos derivados ([methodology/data_quality_report.md](methodology/data_quality_report.md)):

| Incidencia | Hallazgo | Tratamiento Aplicado |
| :---: | :--- | :--- |
| **INC-01** | Fila `67` (*Bios y Agro*): Jalisco/Tomatlán capturado por encima de `23°N` (inconsistencia geográfica). | Excluida de la cartografía limpia sin inventar coordenada (`204 → 203` válidas). |
| **INC-02** | Fila `102` (*Bios y Agro*): `Holbox` atribuido a `Querétaro`. | Normalizado a **`Quintana Roo`**. |
| **INC-03** | Filas `16–19` (*CUCBA*): `4` registros en `Balleza` atribuidos a `Durango`. | Normalizados a **`Chihuahua`**. |
| **INC-04** | Filas `42, 55, 72, 77` (*CUCBA*): `Morelia` en columna de estado. | Normalizados a **`Michoacán`**. |
| **INC-05** | Fila `59` (*CUCBA*): ortografía `San Luís Potosí`. | Normalizado a **`San Luis Potosí`**. |
| **INC-06** | Filas `69` (municipio vacío) y `79` (localidad vacía) en *CUCBA*. | Conservados como `NA` sin imputar valores. |

* **Validación GMS vs. grados decimales:** diferencia máxima verificada de **`0.0°`** en las 204 filas.
* **Sensibilidad por deduplicación exacta:** `6` grupos de filas idénticas en *CUCBA* (`8` filas extra; `0` en *Bios y Agro*). Serie A: `204` filas (`203` válidas, `79` celdas). Serie B (deduplicación exacta de filas): `196` filas (`195` válidas, `79` celdas; solo `5` celdas del norte reducen su frecuencia sin perder cobertura).

## 7. Herramientas Utilizadas

* **Flujo principal:** Python 3.12 (`pandas`, `openpyxl`, `numpy`, `matplotlib`, `unittest`).
* **Aplicación web interactiva:** HTML5, CSS3, JavaScript y `Leaflet 1.9.4` con límites estatales de dominio público (*Natural Earth*).
* **Verificación complementaria:** Script en R (`R/supplementary_analysis.R` con `sf`, `dplyr`, `readr`) que consume estrictamente `data/public/` para garantizar consistencia con Python.

## 8. Mapas y Resultados

### Mapa 1 — Cobertura Geográfica General (`0.5° × 0.5°`)
![Mapa 1: Cobertura geográfica general](figures/map_01_coverage.png)

### Mapa 2 — Densidad de Registros por Celda (5 Clases de Frecuencia)
![Mapa 2: Densidad por celda](figures/map_02_density.png)

### Mapa 3 — Cobertura por Entidad Federativa (`22 / 32`)
![Mapa 3: Cobertura por entidad federativa](figures/map_03_states.png)

### Mapa 4 — Distribución por Origen y Tipo de Actividad
![Mapa 4: Distribución por tipo de actividad](figures/map_04_activity_types.png)

### Mapa 5 — Comparación Original (`n = 203`) vs. Deduplicación Exacta (`n = 195`)
![Mapa 5: Sensibilidad por deduplicación exacta](figures/map_05_deduplication_comparison.png)

## 9. Aplicación Web Interactiva

La aplicación interactiva se encuentra en [docs/index.html](docs/index.html) y está lista para desplegarse mediante **GitHub Pages** (rama `main`, carpeta `/docs`) o visualizarse localmente en cualquier navegador moderno. Permite alternar entre cobertura por origen, densidad (5 clases), sensibilidad por deduplicación, coroplético estatal y filtros por categoría, e incluye la sección **Methods and Data Quality**.

*URL pública publicada en GitHub Pages:* [https://mtzmiglgamma.github.io/fieldwork-geospatial-portfolio/](https://mtzmiglgamma.github.io/fieldwork-geospatial-portfolio/) *(desplegada desde la rama `main`, carpeta `/docs`).*

## 10. Reproducibilidad

```bash
# 1. Instalar dependencias de Python (Windows / Linux / macOS)
pip install -r requirements.txt

# 2. (Opcional, solo con copia local del Excel fuera del repositorio) Regenerar data/public/
python src/01_audit_and_anonymize.py --source "/ruta/local/Participaciones Trabajo de Campo Academico y Laboral.xlsx"

# 3. Regenerar los 5 mapas estáticos (300 DPI) a partir de data/public/
python src/02_generate_maps.py

# 4. Regenerar la aplicación web interactiva docs/index.html
python src/03_build_interactive_map.py

# 5. Ejecutar auditoría automatizada de calidad y privacidad + suite de pruebas
python src/04_quality_control.py
python -m unittest discover -s tests -v
```

Consulte instrucciones detalladas para Windows (incluyendo entorno Python de QGIS 3.34 LTS), Linux y macOS en [methodology/installation_and_github_guide.md](methodology/installation_and_github_guide.md).

## 11. Limitaciones

* **Sin dimensión temporal:** el archivo original carece de columna de fechas o años; no se asignan años individuales ni se incluye un mapa temporal en la serie principal.
* **Datum no declarado en origen:** `EPSG:4326` (WGS84) se documenta como supuesto de trabajo.
* **Duplicados exactos sin voucher:** las `8` filas repetidas en *CUCBA* no pueden clasificarse concluyentemente como errores ni como visitas distintas sin identificadores de colecta o fecha.
* **Interpretación de registros:** los conteos de *Bios y Agro* reflejan filas de estudios/trámites registrados, no proyectos únicos ni contratos firmados.

## 12. Privacidad y Tratamiento de Datos

* El archivo Excel fuente, las coordenadas puntuales exactas, los nombres de clientes, proyectos privados y datos personales están **estrictamente excluidos** mediante `.gitignore` y verificados automáticamente por `src/04_quality_control.py`.
* Las `64` celdas con `1` o `2` registros se agrupan en una única clase de baja frecuencia (`1–2`) dentro de polígonos de `0.5° × 0.5°`, reduciendo el riesgo de identificación indirecta sin sacrificar la cobertura territorial.

## 13. Créditos y Autoría

* **Autor:** Dr. Miguel Ángel García Martínez — Doctor en Ciencias en Biosistemática, Ecología y Manejo de Recursos Naturales (UDG) | ORCID: [0000-0002-8472-7295](https://orcid.org/0000-0002-8472-7295)
* **Límites administrativos base:** Natural Earth (dominio público).
* **Licencia (alcance estricto):** La licencia MIT ([LICENSE](LICENSE)) aplica **exclusivamente al código original y documentación** elaborados por el autor. No se asigna licencia de código abierto a datos de terceros ni a información privada fuente; los límites administrativos de *Natural Earth* son de dominio público. Metadatos de citación en [CITATION.cff](CITATION.cff).
