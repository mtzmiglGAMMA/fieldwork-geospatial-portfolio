# Guía de Instalación, Reproducción, Vista Previa Local y Publicación en GitHub

---

## 1. Requisitos e Instalación del Entorno

### Opción A — Windows usando el Python ya instalado con QGIS 3.34 LTS (Sin instalaciones adicionales)

En este equipo ya existe un entorno Python 3.12 funcional con `pandas`, `openpyxl`, `numpy` y `matplotlib` dentro de `C:\Program Files\QGIS 3.34.10\`:

```bat
"C:\Program Files\QGIS 3.34.10\bin\o4w_env.bat"
cd /d "<RUTA_LOCAL>\fieldwork-geospatial-portfolio"

python src\01_audit_and_anonymize.py --source "<RUTA_LOCAL_FUENTE>\Participaciones Trabajo de Campo Academico y Laboral.xlsx"
python src\02_generate_maps.py
python src\03_build_interactive_map.py
python src\04_quality_control.py
python -m unittest discover -s tests -v
```

### Opción B — Windows / Linux / macOS con Python 3.12+ estándar

```bash
# Crear y activar entorno virtual
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# Linux / macOS:      source .venv/bin/activate

pip install -r requirements.txt

# Ejecutar flujo completo (el Excel fuente siempre se pasa como parámetro externo)
python src/01_audit_and_anonymize.py --source "/ruta/local/Participaciones Trabajo de Campo Academico y Laboral.xlsx"
python src/02_generate_maps.py
python src/03_build_interactive_map.py
python src/04_quality_control.py
python -m unittest discover -s tests -v
```

---

## 2. Visualización Local de la Aplicación Web Interactiva (`docs/index.html`)

1. **Directamente desde el Explorador de Archivos:** Haz doble clic en `docs/index.html` para abrirlo en Chrome, Edge o Firefox (los datos GeoJSON públicos están embebidos, por lo que funciona sin errores CORS).
2. **Mediante servidor local HTTP (recomendado para simular GitHub Pages):**
   ```bat
   "C:\Program Files\QGIS 3.34.10\bin\o4w_env.bat"
   cd /d "<RUTA_LOCAL>\fieldwork-geospatial-portfolio\docs"
   python -m http.server 8000
   ```
   Luego abre `http://localhost:8000` en tu navegador.

---

## 3. Conexión y Publicación Segura en GitHub (Visibilidad Inicial PRIVADA)

> **Estado verificado del equipo:** Actualmente no existen credenciales de GitHub conectadas en Antigravity ni `git`/`gh` CLI instalados en el sistema operativo. Por ello el repositorio se construyó **100% en local** sin publicación remota automática.

### Pasos exactos para subirlo como repositorio PRIVADO en `github.com/mtzmiglGAMMA`:

1. Instala **Git for Windows** (`https://git-scm.com/download/win`) y opcionalmente **GitHub CLI (`gh`)** (`https://cli.github.com/`).
2. Verifica una última vez que `04_quality_control.py` pase sin errores (`passed: true`) y que no haya ningún `.xlsx` dentro de la carpeta.
3. Inicializa Git y sube el repositorio en modo **PRIVADO**:

```bash
cd "<RUTA_LOCAL>/fieldwork-geospatial-portfolio"

git init -b main
git config user.name "Miguel Ángel García Martínez"
git config user.email "<tu-correo-verificado-en-github>"

# Revisar que .gitignore excluya archivos privados antes de hacer commit
git status
git add .
git commit -m "feat: initial reproducible geospatial fieldwork portfolio (QA/QC + 5 maps + interactive app)"

# Crear repositorio PRIVADO en GitHub (vía GitHub CLI autenticado con 'gh auth login'):
gh repo create mtzmiglGAMMA/fieldwork-geospatial-portfolio --private --source=. --remote=origin --push
```

*(Alternativa sin `gh`: crea manualmente el repositorio **Private** llamado `fieldwork-geospatial-portfolio` en `https://github.com/new` sin inicializar README/.gitignore, y luego ejecuta `git remote add origin https://github.com/mtzmiglGAMMA/fieldwork-geospatial-portfolio.git` y `git push -u origin main`.)*

---

## 4. Condiciones de GitHub Pages Antes de Activarlo

Antes de activar **GitHub Pages** (`Settings → Pages → Source: Deploy from a branch → main /docs`), considera las reglas vigentes de GitHub:

* **Cuenta GitHub Free:** GitHub Pages **únicamente permite sitios públicos en repositorios públicos** (no está habilitado en repositorios privados en el plan gratuito).
* **Cuenta GitHub Pro / Team / Enterprise:** Permite desplegar GitHub Pages también desde repositorios privados (y en Enterprise con control de acceso).
* **Recomendación de seguridad:** Mantén el repositorio **PRIVADO** mientras revisas manualmente todos los archivos y textos. Únicamente cuando tú autorices expresamente hacerlo público (o si cuentas con GitHub Pro), activa GitHub Pages sobre `main` → `/docs`.

---

## 5. Cómo Actualizar el Portafolio en el Futuro

1. Actualiza tu copia local de `Participaciones Trabajo de Campo Academico y Laboral.xlsx` (siempre **fuera** de `fieldwork-geospatial-portfolio/`).
2. Ejecuta los 4 scripts en orden (`01` → `02` → `03` → `04`) y `python -m unittest discover -s tests -v`.
3. Revisa visualmente los 5 PNG en `figures/` y `docs/index.html`, y haz `git commit` + `git push`.
