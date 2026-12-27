# Guía para Incorporar el Portafolio Geoespacial a LinkedIn y al CV

---

## 1. Descripción Profesional de ~150 Palabras (Español — Lista para LinkedIn / CV)

> **Portafolio Geoespacial de Trabajo de Campo Académico y Profesional en México (Python, GIS, Leaflet)**  
> Desarrollé un flujo geoespacial reproducible y bilingüe para auditar, anonimizar y visualizar 204 registros georreferenciados de actividades de campo en México (122 registros de estudios ambientales —MIA, DTU-CUSTF, ETJ y seguimiento— y 82 registros académicos de colecta botánica y herbarios). Implementé controles de calidad automatizados en Python (`pandas`, `openpyxl`, `matplotlib`, `unittest`) para validar coordenadas GMS/decimales, excluir un outlier latitudinal sin imputación artificial, normalizar entidades federativas (22 estados), preservar valores faltantes y realizar un análisis de sensibilidad por deduplicación exacta de filas (203 registros válidos originales vs. 195 deduplicados en 79 celdas de `0.5° × 0.5°`, `EPSG:4326` bajo supuesto WGS84). El proyecto protege la confidencialidad mediante agregación espacial y agrupación preventiva de celdas de baja frecuencia, integrando cinco mapas temáticos a 300 DPI, una aplicación web interactiva en Leaflet preparada para GitHub Pages y pruebas automatizadas de calidad y privacidad.

*(Extensión verificada: ~149 palabras.)*

---

## 2. Professional Description — ~150 Words (English — Ready for LinkedIn / CV)

> **Geospatial Portfolio of Academic and Professional Fieldwork in Mexico (Python, GIS, Leaflet)**  
> Built a reproducible, bilingual geospatial workflow to audit, anonymize, and visualize 204 georeferenced fieldwork records across Mexico (122 environmental consulting study records—EIA/MIA, forestry land-use change, and compliance—and 82 academic botanical collecting and herbarium records). Implemented automated Python QA/QC pipelines (`pandas`, `openpyxl`, `matplotlib`, `unittest`) to cross-check DMS-to-decimal coordinates, exclude a documented latitudinal outlier without synthetic imputation, normalize state names across 22 Mexican states, preserve missing fields, and run an exact-row deduplication sensitivity analysis (203 original valid records vs. 195 deduplicated records across 79 `0.5° × 0.5°` grid cells in `EPSG:4326` under WGS84 assumption). Privacy is enforced by excluding raw files, exact point coordinates, and client names while grouping low-frequency cells (`1–2`). Deliverables include five 300 DPI thematic maps, a responsive interactive Leaflet web application ready for GitHub Pages, and an automated testing and privacy-audit suite.

*(Verified length: ~147 words.)*

---

## 3. Cómo Incorporarlo a LinkedIn y al CV (Sin Sobredeclarar Alcance)

### En LinkedIn
* **Sección *Proyectos* (Projects):**
  * **Nombre:** `Geospatial Portfolio of Academic and Professional Fieldwork in Mexico`
  * **Descripción:** Pegar la versión en español o inglés de 150 palabras según el idioma principal del perfil.
  * **Aptitudes asociadas:** `GIS`, `Spatial Data Analysis`, `Python`, `Cartography`, `Data Quality Control`, `Environmental Impact Assessment`, `Biodiversity`, `Leaflet`.
  * **Enlace del repositorio público:** `https://github.com/mtzmiglGAMMA/fieldwork-geospatial-portfolio`
  * **Enlace del mapa interactivo (GitHub Pages):** `https://mtzmiglgamma.github.io/fieldwork-geospatial-portfolio/`
* **Sección *Destacado* (Featured):** Subir `figures/map_01_coverage.png` y `figures/map_03_states.png` como vista previa visual ejecutiva.

### En el CV (Bloque *Proyectos Técnicos / Portafolio Geoespacial*)
* **Descripción breve para CV (ES):** *Portafolio Geoespacial Reproducible de Trabajo de Campo en México (Python, GIS, Leaflet):* Flujo automatizado de auditoría QA/QC y anonimización espacial (`204` registros → `203` válidos / `195` en sensibilidad deduplicada; `79` celdas de `0.5° × 0.5°`, `22` estados, `EPSG:4326` bajo supuesto WGS84), cinco mapas temáticos a 300 DPI, aplicación web interactiva lista para GitHub Pages y suite automatizada de calidad y privacidad.
* **Short CV description (EN):** *Reproducible Geospatial Fieldwork Portfolio in Mexico (Python, GIS, Leaflet):* Automated QA/QC and spatial anonymization workflow (`204` records → `203` valid / `195` deduplicated sensitivity; `79` `0.5° × 0.5°` grid cells across `22` states, `EPSG:4326` under WGS84 assumption), five 300 DPI thematic maps, interactive Leaflet web app ready for GitHub Pages, and automated QA/privacy test suite.
* **Metadatos recomendados para GitHub (Secciones 5 y 7):**
  * **Descripción oficial del repositorio:** `Reproducible geospatial portfolio showcasing environmental consulting field records, academic fieldwork, spatial data analysis, GIS and scientific visualization in Mexico.`
  * **Topics recomendados:** `gis`, `geospatial`, `python`, `cartography`, `leaflet`, `biodiversity`, `environmental-impact-assessment`, `spatial-analysis`, `mexico`, `reproducible-research`, `data-quality`, `github-pages`
* **Nota de integridad:** Referirse siempre a *"registros georreferenciados de estudios ambientales y actividades académicas"* (nunca *"122 proyectos independientes"* ni *"cuadrados exactos de 55 km"*).
