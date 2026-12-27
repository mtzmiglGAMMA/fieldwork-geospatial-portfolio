# Metodología Geoespacial Reproducible (Español)

## 1. Fuente de Datos e Integridad del Archivo Original

El flujo toma como única fuente el libro local `Participaciones Trabajo de Campo Academico y Laboral.xlsx` (externo al repositorio público), conformado por dos hojas:

* **Estudios ambientales (`122` registros):** registros de estudios ambientales asociados a `99` denominaciones de sitio. Varios nombres aparecen repetidos por distintos tipos de trámite ambiental sobre un mismo sitio, por lo que los `122` registros **no** deben interpretarse como `122` proyectos independientes, clientes ni contratos.
* **Actividad académica (`82` registros):** registros de actividad académica y de campo (colectas botánicas, visitas a herbarios, veranos científicos y laboratorio).
* **Total original:** `204` filas. El archivo fuente permanece intacto, fuera del repositorio y bloqueado mediante `.gitignore`.

## 2. Sistema de Referencia Espacial y Validación de Coordenadas

* El archivo fuente registra coordenadas en grados, minutos y segundos (GMS) junto con grados decimales, **sin declarar formalmente su datum geodésico**.
* El flujo adopta **`EPSG:4326` bajo el supuesto operativo WGS84**, documentando expresamente que el datum original no está verificado en la fuente.
* Como control de calidad interno, `src/01_audit_and_anonymize.py` recalcula de forma independiente cada latitud y longitud a partir de las columnas GMS y comprueba su concordancia frente a los grados decimales (`diferencia máxima = 0.0°`).

## 3. Control de Calidad Geográfico sobre Datos Derivados

Las correcciones se ejecutan únicamente en memoria y en las salidas derivadas (sin alterar jamás el Excel fuente):

1. **INC-01 (Outlier latitudinal excluido):** Fila `67` de *Estudios ambientales* (Jalisco, Tomatlán registrada por encima de `23°N`). Excluida de la cartografía limpia sin inventar la coordenada correcta (`204 → 203` registros válidos).
2. **INC-02 (Holbox):** Fila `102` de *Estudios ambientales* normalizada de `Querétaro` a **`Quintana Roo`** por ubicación y coordenadas verificadas.
3. **INC-03 (Balleza):** Cuatro registros de *Actividad académica* (filas `16–19`) normalizados de `Durango` a **`Chihuahua`**.
4. **INC-04 (Morelia):** Cuatro registros de *Actividad académica* (filas `42`, `55`, `72`, `77`) normalizados de `Morelia` a **`Michoacán`**.
5. **INC-05 (Ortografía):** Normalización de `San Luís Potosí` a **`San Luis Potosí`** (fila `59` de *Actividad académica*).
6. **INC-06 (Campos faltantes):** Fila `69` (*Actividad académica*, municipio vacío) y fila `79` (*Actividad académica*, localidad vacía) preservados como `NA` sin imputación.

## 4. Agregación en Cuadrícula de `0.5° × 0.5°` y Clasificación de Densidad

* Cada coordenada válida se asigna a su celda geográfica mediante `floor(coord * 2) / 2`, reproduciendo exactamente **`79` celdas** para los **`203` registros válidos**.
* **Aclaración geométrica:** La cuadrícula está definida en **grados geográficos (`0.5° × 0.5°`)**; mientras su extensión norte–sur es casi constante (~55.6 km), su extensión este–oeste varía con el coseno de la latitud (~53.4 km a 16°N frente a ~48.4 km a 29°N). Por ello **no** se describe como cuadrados métricos exactos de 55 km.
* **Clasificación de frecuencia consistente:** Se emplean 5 clases continuas (`1–2`, `3–4`, `5–7`, `8–15`, `16+`) tanto en los mapas estáticos como en la aplicación interactiva. Agrupar `1–2` en una sola clase de baja frecuencia mitiga el riesgo de identificación indirecta en `64` celdas de baja densidad sin suprimir el 81% de la cobertura cartográfica.

## 5. Análisis de Sensibilidad por Deduplicación Exacta

Se identificaron **6 grupos de filas completamente idénticas en *Actividad académica*** (`8` filas adicionales por repetición exacta; `0` en *Estudios ambientales*). Al carecer de fechas o identificadores de voucher, no se asume que correspondan a errores; se reportan ambas series de manera transparente:

* **Serie A (Registros originales):** `204` filas → `203` coordenadas válidas → **`79` celdas**, `22` estados.
* **Serie B (Deduplicación exacta de filas):** `196` filas → `195` coordenadas válidas → **`79` celdas**, `22` estados (`5` celdas en Chihuahua, Durango y Sonora reducen su conteo en `1–3` registros; ninguna celda desaparece).

## 6. Limitación Temporal

El archivo fuente no incluye columna de fecha ni año en ninguna de sus dos hojas. En consecuencia, no se atribuyen fechas a los `204` registros ni se mantiene un mapa temporal dentro del conjunto cartográfico principal.

## 7. Flujo Principal (Python) y Análisis Complementario (R)

* **Flujo principal:** `Python 3.12+` (`src/01_audit_and_anonymize.py` → `src/02_generate_maps.py` → `src/03_build_interactive_map.py` → `src/04_quality_control.py`).
* **Análisis complementario:** `R/supplementary_analysis.R` consume exclusivamente las capas ya generadas en `data/public/` para validar concordancia (`79` celdas, `203` originales, `195` deduplicados, `22` estados) y evitar divergencias entre dos flujos independientes.
