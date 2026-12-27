#!/usr/bin/env python3
"""
03_build_interactive_map.py
===============================================================================
Builds the standalone, responsive, bilingual (EN/ES) interactive geospatial web
application in docs/index.html directly from data/public/ and the public-domain
Natural Earth Mexican state boundaries in docs/assets/mexico_states_ne.geojson.

Works both on GitHub Pages (HTTPS) and locally via file:/// preview (zero CORS
blockers because public aggregated GeoJSON layers are embedded cleanly).

Author: Dr. Miguel Ángel García Martínez (ORCID: 0000-0002-8472-7295)
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Geospatial Portfolio of Academic and Professional Fieldwork in Mexico</title>
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" crossorigin="" />
  <style>
    :root {
      --navy: #1b365d;
      --navy-dark: #10233f;
      --accent: #0f766e;
      --blue: #1d4ed8;
      --purple: #7c3aed;
      --amber: #d97706;
      --bg: #f8fafc;
      --card: #ffffff;
      --border: #e2e8f0;
      --text: #1e293b;
      --muted: #64748b;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.55;
    }
    header {
      background: linear-gradient(135deg, var(--navy-dark) 0%, var(--navy) 65%, #234e70 100%);
      color: #fff;
      padding: 2rem 1.5rem 1.75rem;
      border-bottom: 4px solid var(--accent);
    }
    .container { max-width: 1240px; margin: 0 auto; padding: 0 1.25rem; }
    .hero-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-start; gap: 1rem; }
    .hero-title h1 { font-size: clamp(1.45rem, 2.6vw, 2.05rem); font-weight: 700; letter-spacing: -0.01em; }
    .hero-title p.subtitle { font-size: 1.02rem; color: #cbd5e1; margin-top: 0.35rem; font-weight: 500; }
    .hero-meta { margin-top: 0.8rem; font-size: 0.86rem; color: #94a3b8; display: flex; flex-wrap: wrap; gap: 0.75rem; }
    .hero-meta a { color: #7dd3fc; text-decoration: none; }
    .hero-meta a:hover { text-decoration: underline; }
    .nav-links { display: flex; flex-wrap: wrap; gap: 0.5rem; margin-top: 0.25rem; }
    .nav-links a {
      background: rgba(255,255,255,0.12); color: #fff; padding: 0.42rem 0.85rem;
      border-radius: 6px; text-decoration: none; font-size: 0.84rem; font-weight: 600;
      border: 1px solid rgba(255,255,255,0.2); transition: background 0.15s;
    }
    .nav-links a:hover { background: rgba(255,255,255,0.24); }
    .bilingual-intro {
      display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 1rem;
      margin-top: 1.25rem; padding-top: 1.1rem; border-top: 1px solid rgba(255,255,255,0.16);
      font-size: 0.9rem; color: #e2e8f0;
    }
    .intro-box strong { color: #7dd3fc; display: block; margin-bottom: 0.25rem; font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.06em; }

    main { padding: 1.5rem 0 3rem; }
    .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(195px, 1fr)); gap: 0.9rem; margin-bottom: 1.4rem; }
    .kpi-card {
      background: var(--card); border: 1px solid var(--border); border-radius: 10px;
      padding: 1rem 1.15rem; box-shadow: 0 1px 3px rgba(15,23,42,0.04);
    }
    .kpi-val { font-size: 1.65rem; font-weight: 700; color: var(--navy); line-height: 1.15; }
    .kpi-label { font-size: 0.82rem; font-weight: 600; color: var(--text); margin-top: 0.2rem; }
    .kpi-sub { font-size: 0.76rem; color: var(--muted); margin-top: 0.2rem; }

    .workspace { display: grid; grid-template-columns: 320px 1fr; gap: 1.1rem; align-items: start; }
    @media (max-width: 920px) { .workspace { grid-template-columns: 1fr; } }
    .panel {
      background: var(--card); border: 1px solid var(--border); border-radius: 10px;
      padding: 1.1rem; box-shadow: 0 1px 3px rgba(15,23,42,0.05);
    }
    .panel h2 { font-size: 1rem; color: var(--navy); margin-bottom: 0.75rem; border-bottom: 2px solid #e2e8f0; padding-bottom: 0.4rem; }
    .control-group { margin-bottom: 1rem; }
    .control-group label.group-title { display: block; font-size: 0.78rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--muted); margin-bottom: 0.4rem; }
    .btn-stack { display: flex; flex-direction: column; gap: 0.35rem; }
    .btn-row { display: grid; grid-template-columns: 1fr 1fr; gap: 0.35rem; }
    button.ctrl-btn {
      text-align: left; padding: 0.48rem 0.7rem; font-size: 0.83rem; font-weight: 600;
      border-radius: 7px; border: 1px solid var(--border); background: #f8fafc; color: var(--text);
      cursor: pointer; transition: all 0.14s;
    }
    button.ctrl-btn:hover { border-color: var(--navy); background: #eff6ff; }
    button.ctrl-btn.active { background: var(--navy); color: #fff; border-color: var(--navy); }
    .check-row { display: flex; align-items: center; gap: 0.5rem; font-size: 0.84rem; margin-bottom: 0.35rem; cursor: pointer; }
    .legend-box { background: #f8fafc; border: 1px solid var(--border); border-radius: 8px; padding: 0.7rem 0.8rem; font-size: 0.8rem; }
    .legend-item { display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.3rem; }
    .swatch { width: 14px; height: 14px; border-radius: 3px; border: 1px solid #334155; flex-shrink: 0; }

    .map-shell { background: var(--card); border: 1px solid var(--border); border-radius: 10px; overflow: hidden; box-shadow: 0 1px 4px rgba(15,23,42,0.06); }
    .map-toolbar {
      display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 0.5rem;
      padding: 0.65rem 1rem; background: #f1f5f9; border-bottom: 1px solid var(--border); font-size: 0.82rem; color: var(--text);
    }
    #map { width: 100%; height: 590px; background: #e6f0f8; }
    @media (max-width: 640px) { #map { height: 430px; } }
    .selection-bar {
      padding: 0.75rem 1rem; background: #fff; border-top: 1px solid var(--border);
      font-size: 0.84rem; color: var(--text); min-height: 52px;
    }

    section.content-section {
      background: var(--card); border: 1px solid var(--border); border-radius: 10px;
      padding: 1.4rem 1.5rem; margin-top: 1.4rem; box-shadow: 0 1px 3px rgba(15,23,42,0.04);
    }
    section.content-section h2 { font-size: 1.2rem; color: var(--navy); margin-bottom: 0.85rem; border-bottom: 2px solid var(--navy); padding-bottom: 0.35rem; }
    section.content-section h3 { font-size: 0.96rem; color: var(--navy); margin: 0.9rem 0 0.4rem; }
    .methods-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(275px, 1fr)); gap: 1rem; }
    .method-card { background: #f8fafc; border: 1px solid var(--border); border-radius: 8px; padding: 0.95rem 1rem; font-size: 0.86rem; }
    .method-card h3 { margin-top: 0; color: var(--navy); }
    .method-card ul { padding-left: 1.15rem; margin-top: 0.35rem; }
    .method-card li { margin-bottom: 0.28rem; }

    .table-wrap { overflow-x: auto; margin-top: 0.75rem; }
    table { width: 100%; border-collapse: collapse; font-size: 0.84rem; }
    th, td { padding: 0.55rem 0.7rem; border-bottom: 1px solid var(--border); text-align: left; }
    th { background: var(--navy); color: #fff; font-weight: 600; position: sticky; top: 0; }
    tr:nth-child(even) td { background: #f8fafc; }
    .num { text-align: right; font-variant-numeric: tabular-nums; }
    .badge { display: inline-block; padding: 0.12rem 0.45rem; border-radius: 999px; font-size: 0.75rem; font-weight: 600; }
    .badge-warn { background: #fef3c7; color: #92400e; }
    .badge-ok { background: #dcfce7; color: #166534; }

    footer {
      margin-top: 2rem; padding: 1.25rem 0; border-top: 1px solid var(--border);
      text-align: center; font-size: 0.82rem; color: var(--muted);
    }
  </style>
</head>
<body>
  <header>
    <div class="container">
      <div class="hero-top">
        <div class="hero-title">
          <h1>Geospatial Portfolio of Academic and Professional Fieldwork in Mexico</h1>
          <p class="subtitle">Environmental Consulting, Biodiversity Research and Spatial Data Analysis.</p>
          <div class="hero-meta">
            <span><strong>Dr. Miguel Ángel García Martínez</strong></span>
            <span>ORCID: <a href="https://orcid.org/0000-0002-8472-7295" target="_blank" rel="noopener">0000-0002-8472-7295</a></span>
            <span>CRS: EPSG:4326 (WGS84 assumption)</span>
            <span>Updated: __GEN_DATE__</span>
          </div>
        </div>
        <nav class="nav-links" aria-label="Section navigation">
          <a href="#interactive-map">Interactive Map</a>
          <a href="#state-summary">States (22)</a>
          <a href="#methods-data-quality">Methods &amp; Data Quality</a>
        </nav>
      </div>
      <div class="bilingual-intro">
        <div class="intro-box">
          <strong>English — Executive Overview</strong>
          Reproducible, privacy-hardened spatial portfolio summarizing 204 georeferenced fieldwork records (203 valid coordinates across 79 0.5° × 0.5° cells and 22 Mexican states) from environmental consulting studies (<em>Bios y Agro</em>) and academic botanical research (<em>CUCBA</em>). All outputs use aggregated grids with zero exact coordinates or client names.
        </div>
        <div class="intro-box">
          <strong>Español — Resumen Ejecutivo</strong>
          Portafolio geoespacial reproducible y anonimizado que sintetiza 204 registros georreferenciados de actividades de campo (203 coordenadas válidas en 79 celdas de 0.5° × 0.5° y 22 entidades federativas), diferenciando registros de estudios ambientales (<em>Bios y Agro</em>) y actividades académicas (<em>CUCBA</em>), sin exponer coordenadas exactas ni nombres privados.
        </div>
      </div>
    </div>
  </header>

  <main class="container">
    <section class="kpi-grid" aria-label="Key indicators">
      <div class="kpi-card">
        <div class="kpi-val" id="kpi-valid">203</div>
        <div class="kpi-label">Registros válidos / Valid records</div>
        <div class="kpi-sub">De 204 originales (1 outlier excluido)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-val" id="kpi-cells">79</div>
        <div class="kpi-label">Celdas 0.5° × 0.5° / Grid cells</div>
        <div class="kpi-sub">23 ambientales · 48 académicas · 8 mixtas</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-val">22 / 32</div>
        <div class="kpi-label">Entidades federativas / States</div>
        <div class="kpi-sub">7 en Bios y Agro · 19 en CUCBA</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-val">195</div>
        <div class="kpi-label">Sensibilidad deduplicada / Deduplicated</div>
        <div class="kpi-sub">196 filas (−8 exactas en CUCBA; 79 celdas)</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-val">0</div>
        <div class="kpi-label">Datos privados / Private disclosures</div>
        <div class="kpi-sub">Sin coordenadas exactas ni clientes</div>
      </div>
    </section>

    <div class="workspace" id="interactive-map">
      <aside class="panel" aria-label="Map controls">
        <h2>Controles y Filtros / Controls</h2>

        <div class="control-group">
          <label class="group-title">1. Modo de visualización / Symbology</label>
          <div class="btn-stack">
            <button class="ctrl-btn active" data-mode="category">Cobertura por origen / By Source Category</button>
            <button class="ctrl-btn" data-mode="density">Densidad (5 clases) / Frequency Density</button>
            <button class="ctrl-btn" data-mode="dedup">Sensibilidad deduplicación / Dedup Sensitivity</button>
          </div>
        </div>

        <div class="control-group">
          <label class="group-title">2. Serie estadística / Dataset Series</label>
          <div class="btn-row">
            <button class="ctrl-btn active" data-series="original">A. Original (203)</button>
            <button class="ctrl-btn" data-series="dedup">B. Deduplicado (195)</button>
          </div>
        </div>

        <div class="control-group">
          <label class="group-title">3. Filtro por categoría / Category Filter</label>
          <div class="btn-stack">
            <button class="ctrl-btn active" data-cat="ALL">Todas las celdas / All cells (79)</button>
            <button class="ctrl-btn" data-cat="ENV">Estudios ambientales — Bios y Agro (31)</button>
            <button class="ctrl-btn" data-cat="ACAD">Actividades académicas — CUCBA (56)</button>
            <button class="ctrl-btn" data-cat="MIXED">Solo cobertura mixta / Mixed only (8)</button>
          </div>
        </div>

        <div class="control-group">
          <label class="group-title">4. Capas visibles / Layer Toggles</label>
          <label class="check-row"><input type="checkbox" id="toggle-grid" checked /> Cuadrícula agregada 0.5° × 0.5°</label>
          <label class="check-row"><input type="checkbox" id="toggle-states" checked /> Límites estatales (Natural Earth)</label>
          <label class="check-row"><input type="checkbox" id="toggle-choropleth" /> Coroplético por entidad federativa</label>
          <label class="check-row"><input type="checkbox" id="toggle-basemap" checked /> Mapa base (OpenStreetMap)</label>
        </div>

        <div class="control-group">
          <label class="group-title">Leyenda / Legend</label>
          <div class="legend-box" id="legend-box"></div>
        </div>
      </aside>

      <div class="map-shell">
        <div class="map-toolbar">
          <span id="status-text"><strong>Vista activa:</strong> 79 celdas visibles | 203 registros válidos (Serie A — Original)</span>
          <span>Haz clic en una celda o estado / Click any cell or state</span>
        </div>
        <div id="map" role="region" aria-label="Interactive Mexico 0.5 degree grid map"></div>
        <div class="selection-bar" id="selection-bar">
          <strong>Inspector de celda / Cell inspector:</strong> Selecciona cualquier celda 0.5° × 0.5° o entidad federativa en el mapa para consultar cantidades agregadas, desglose por origen y efecto de deduplicación.
        </div>
      </div>
    </div>

    <section class="content-section" id="state-summary">
      <h2>Cobertura por Entidad Federativa / State-Level Aggregated Summary (22 / 32 States)</h2>
      <p style="font-size:0.88rem;color:var(--muted);">
        Conteos estrictamente agregados sobre los 203 registros con coordenadas válidas tras la normalización geográfica QA/QC (Serie A: original; Serie B: análisis de sensibilidad tras deduplicación exacta de 8 filas en CUCBA). Los registros de <em>Bios y Agro</em> representan registros de estudios ambientales asociados a 99 denominaciones de proyecto/localidad, no 122 proyectos independientes.
      </p>
      <div class="table-wrap">
        <table id="states-table">
          <thead>
            <tr>
              <th>Entidad Federativa</th>
              <th class="num">Total Original (A)</th>
              <th class="num">Estudios Ambientales (Bios y Agro)</th>
              <th class="num">Actividades Académicas (CUCBA)</th>
              <th class="num">Total Deduplicado (B)</th>
              <th class="num">Δ Dedup.</th>
              <th class="num">Celdas 0.5°</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </section>

    <section class="content-section" id="methods-data-quality">
      <h2>Methods and Data Quality / Metodología y Control de Calidad</h2>
      <div class="methods-grid">
        <div class="method-card">
          <h3>1. 0.5° × 0.5° Geographic Grid &amp; CRS</h3>
          <ul>
            <li>Aggregation uses geographic degrees (<strong>0.5° × 0.5°</strong>). Longitudinal ground width varies with latitude (~53.4 km at 16°N to ~48.4 km at 29°N); cells are <strong>not</strong> exact 55 km metric squares.</li>
            <li>Working CRS: <strong>EPSG:4326</strong> under a <strong>WGS84 assumption</strong>. The original spreadsheet stores DMS and decimal degrees without formally declaring its datum; this limitation is preserved explicitly.</li>
            <li>DMS-to-decimal-degree cross-validation confirmed <strong>0.0° maximum discrepancy</strong> across all 204 rows.</li>
          </ul>
        </div>
        <div class="method-card">
          <h3>2. Geographic QA/QC Corrections (Derived Data Only)</h3>
          <ul>
            <li><strong>INC-01 (Outlier excluded):</strong> Row 67 in <em>Bios y Agro</em> (Jalisco/Tomatlán recorded above 23°N) is excluded from clean maps without inventing a coordinate (204 → 203 valid).</li>
            <li><strong>INC-02 to INC-05 (State normalization):</strong> Holbox (row 102) Querétaro → <em>Quintana Roo</em>; 4 Balleza rows Durango → <em>Chihuahua</em>; 4 Morelia rows → <em>Michoacán</em>; <em>San Luís Potosí</em> → <em>San Luis Potosí</em>.</li>
            <li><strong>INC-06 (Missing fields):</strong> CUCBA row 69 (missing municipality) and row 79 (missing locality) are retained as <code>NA</code> without imputation.</li>
          </ul>
        </div>
        <div class="method-card">
          <h3>3. Exact-Row Deduplication Sensitivity</h3>
          <ul>
            <li>Six groups of identical rows (<strong>8 extra rows</strong>) occur in <em>CUCBA</em> (0 exact duplicates in <em>Bios y Agro</em>).</li>
            <li>Both series are reported side by side: <strong>A. Original = 204 rows (203 valid)</strong> and <strong>B. Exact-row deduplication = 196 rows (195 valid)</strong>.</li>
            <li>All <strong>79 cells</strong> and <strong>22 states</strong> remain active in Series B; only 5 northern cells adjust counts (Chihuahua, Durango, Sonora). Identical rows are not presumed to be errors because the source lacks voucher IDs or dates.</li>
          </ul>
        </div>
        <div class="method-card">
          <h3>4. Temporal Limitations &amp; Privacy Hardening</h3>
          <ul>
            <li><strong>No temporal column:</strong> The source Excel contains no date or year field; no dates or timeline are assigned to the 204 records.</li>
            <li><strong>Privacy controls:</strong> Source Excel, exact point coordinates, client names, and private project names are strictly excluded from the repository.</li>
            <li><strong>Low-frequency risk mitigation:</strong> 64 of 79 cells hold 1–2 records; frequency maps group <code>1–2</code> into a single low-frequency class inside broad 0.5° cells (~2,600–2,900 km²) to prevent indirect re-identification without destroying territorial coverage.</li>
          </ul>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="container">
      Geospatial Portfolio of Academic and Professional Fieldwork in Mexico · Dr. Miguel Ángel García Martínez (ORCID 0000-0002-8472-7295) · Base boundaries: Natural Earth (Public Domain) · Interactive engine: Leaflet.js · Generated automatically by <code>src/03_build_interactive_map.py</code>.
    </div>
  </footer>

  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" crossorigin=""></script>
  <script>
    const GRID_DATA = __GRID_JSON__;
    const STATES_GEO = __STATES_JSON__;
    const STATE_ROWS = __STATE_ROWS_JSON__;

    const FREQ_COLORS = { "1–2": "#c7e9b4", "3–4": "#7fcdbb", "5–7": "#41b6c4", "8–15": "#2c7fb8", "16+": "#1d3557" };
    const CAT_COLORS = { "Estudios ambientales": "#1d4ed8", "Actividades académicas": "#0f766e", "Mixta": "#7c3aed" };

    const stateLookup = {};
    STATE_ROWS.forEach(r => { stateLookup[r.Estado] = r; });

    let activeMode = "category";
    let activeSeries = "original";
    let activeCat = "ALL";

    function classifyFreq(n) {
      if (n <= 2) return "1–2";
      if (n <= 4) return "3–4";
      if (n <= 7) return "5–7";
      if (n <= 15) return "8–15";
      return "16+";
    }

    function cellCount(p) {
      if (activeCat === "ENV") return p.ambiental;
      if (activeCat === "ACAD") return activeSeries === "original" ? p.academico : p.academico_dedup;
      return activeSeries === "original" ? p.total : p.total_dedup;
    }

    function cellVisible(p) {
      if (activeCat === "ENV") return p.ambiental > 0;
      if (activeCat === "ACAD") return (activeSeries === "original" ? p.academico : p.academico_dedup) > 0;
      if (activeCat === "MIXED") return p.categoria === "Mixta";
      return true;
    }

    function gridStyle(feat) {
      const p = feat.properties;
      if (activeMode === "category") {
        return { fillColor: CAT_COLORS[p.categoria] || "#1b365d", color: "#0f172a", weight: 0.9, fillOpacity: 0.78 };
      }
      if (activeMode === "density") {
        const cls = classifyFreq(cellCount(p));
        return { fillColor: FREQ_COLORS[cls], color: "#0f172a", weight: 0.9, fillOpacity: 0.85 };
      }
      // dedup sensitivity mode
      if (p.delta_dedup === 0) {
        return { fillColor: "#93c5fd", color: "#475569", weight: 0.7, fillOpacity: 0.55 };
      }
      const c = p.delta_dedup >= 3 ? "#dc2626" : (p.delta_dedup === 2 ? "#ea580c" : "#f59e0b");
      return { fillColor: c, color: "#111827", weight: 1.5, fillOpacity: 0.92 };
    }

    function stateStyle(feat) {
      const est = feat.properties.estado;
      const showChoro = document.getElementById("toggle-choropleth").checked;
      const rec = stateLookup[est];
      if (!showChoro) {
        return { fillColor: "#ffffff", color: "#64748b", weight: 0.85, fillOpacity: 0.08 };
      }
      if (!rec) {
        return { fillColor: "#f1f5f9", color: "#94a3b8", weight: 0.7, fillOpacity: 0.45 };
      }
      const n = activeSeries === "original" ? rec.Total_Registros_Original : rec.Total_Registros_Deduplicado;
      return { fillColor: FREQ_COLORS[classifyFreq(n)], color: "#334155", weight: 0.95, fillOpacity: 0.62 };
    }

    const map = L.map("map", { center: [22.8, -102.0], zoom: 5, minZoom: 4, maxZoom: 10 });
    const osmLayer = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors | Boundaries: Natural Earth (Public Domain)",
      opacity: 0.72
    }).addTo(map);
    L.control.scale({ metric: true, imperial: false, position: "bottomleft" }).addTo(map);

    let statesLayer = null;
    let gridLayer = null;

    function updateLegend() {
      const box = document.getElementById("legend-box");
      if (activeMode === "category") {
        box.innerHTML = `
          <div class="legend-item"><span class="swatch" style="background:#1d4ed8"></span> Estudios ambientales — Bios y Agro</div>
          <div class="legend-item"><span class="swatch" style="background:#0f766e"></span> Actividades académicas — CUCBA</div>
          <div class="legend-item"><span class="swatch" style="background:#7c3aed"></span> Cobertura mixta (ambos orígenes)</div>`;
      } else if (activeMode === "density") {
        box.innerHTML = ["1–2","3–4","5–7","8–15","16+"].map(k =>
          `<div class="legend-item"><span class="swatch" style="background:${FREQ_COLORS[k]}"></span> ${k} registros / celda 0.5°${k==="1–2"?" (baja frec. agrupada)":""}</div>`
        ).join("");
      } else {
        box.innerHTML = `
          <div class="legend-item"><span class="swatch" style="background:#93c5fd"></span> Sin cambio (74 celdas)</div>
          <div class="legend-item"><span class="swatch" style="background:#f59e0b"></span> −1 registro tras deduplicación (3 celdas)</div>
          <div class="legend-item"><span class="swatch" style="background:#ea580c"></span> −2 registros tras deduplicación (1 celda)</div>
          <div class="legend-item"><span class="swatch" style="background:#dc2626"></span> −3 registros tras deduplicación (1 celda)</div>`;
      }
    }

    function renderLayers() {
      const showBase = document.getElementById("toggle-basemap").checked;
      if (showBase && !map.hasLayer(osmLayer)) osmLayer.addTo(map);
      if (!showBase && map.hasLayer(osmLayer)) map.removeLayer(osmLayer);

      if (statesLayer) map.removeLayer(statesLayer);
      if (gridLayer) map.removeLayer(gridLayer);

      const showStates = document.getElementById("toggle-states").checked || document.getElementById("toggle-choropleth").checked;
      if (showStates) {
        statesLayer = L.geoJSON(STATES_GEO, {
          style: stateStyle,
          onEachFeature: (feat, layer) => {
            const est = feat.properties.estado;
            const rec = stateLookup[est];
            layer.on("click", () => {
              const bar = document.getElementById("selection-bar");
              if (!rec) {
                bar.innerHTML = `<strong>Entidad federativa:</strong> ${est} — Sin registros en la base auditada.`;
              } else {
                bar.innerHTML = `<strong>Entidad federativa: ${est}</strong> | Original (A): <strong>${rec.Total_Registros_Original}</strong> (Bios y Agro: ${rec.Estudios_Ambientales_BiosAgro}, CUCBA: ${rec.Actividades_Academicas_CUCBA}) | Deduplicado (B): <strong>${rec.Total_Registros_Deduplicado}</strong> (Δ: −${rec.Delta_Deduplicacion}) | Celdas 0.5°: <strong>${rec.Celdas_05deg_Cubiertas}</strong>`;
              }
            });
          }
        }).addTo(map);
      }

      const filtered = {
        type: "FeatureCollection",
        features: GRID_DATA.features.filter(f => cellVisible(f.properties))
      };

      const totalVisible = filtered.features.reduce((acc, f) => acc + cellCount(f.properties), 0);
      document.getElementById("status-text").innerHTML =
        `<strong>Vista activa:</strong> ${filtered.features.length} celdas visibles | ${totalVisible} registros (${activeSeries === "original" ? "Serie A — Original" : "Serie B — Deduplicado"})`;

      if (document.getElementById("toggle-grid").checked) {
        gridLayer = L.geoJSON(filtered, {
          style: gridStyle,
          onEachFeature: (feat, layer) => {
            const p = feat.properties;
            const shown = cellCount(p);
            const popupHtml = `
              <div style="font-size:12.5px;line-height:1.45;min-width:210px;">
                <strong style="color:#1b365d;font-size:13.5px;">Celda ${p.cell_id}</strong><br/>
                <strong>Estados:</strong> ${p.estados}<br/>
                <strong>Origen:</strong> ${p.categoria}<br/>
                <strong>Total Original (A):</strong> ${p.total} (Clase: ${p.clase_frec})<br/>
                &nbsp;&nbsp;• Estudios ambientales (Bios y Agro): ${p.ambiental}<br/>
                &nbsp;&nbsp;• Actividades académicas (CUCBA): ${p.academico}<br/>
                <strong>Total Deduplicado (B):</strong> ${p.total_dedup} (Δ: −${p.delta_dedup})<br/>
                <span style="color:#64748b;font-size:11px;">Cuadrícula agregada 0.5° × 0.5° (sin coordenadas exactas)</span>
              </div>`;
            layer.bindPopup(popupHtml);
            layer.on("click", () => {
              document.getElementById("selection-bar").innerHTML =
                `<strong>Celda ${p.cell_id}</strong> (${p.estados}) — <strong>${p.categoria}</strong> | Serie A: <strong>${p.total}</strong> (Ambiental: ${p.ambiental}, Académico: ${p.academico}) | Serie B (dedup.): <strong>${p.total_dedup}</strong> (Δ: −${p.delta_dedup}) | Clase de frecuencia: <strong>${p.clase_frec}</strong>`;
            });
          }
        }).addTo(map);
      }
      updateLegend();
    }

    // Populate state summary table
    const tbody = document.querySelector("#states-table tbody");
    STATE_ROWS.forEach(r => {
      const tr = document.createElement("tr");
      const deltaBadge = r.Delta_Deduplicacion > 0
        ? `<span class="badge badge-warn">−${r.Delta_Deduplicacion}</span>`
        : `<span class="badge badge-ok">0</span>`;
      tr.innerHTML = `
        <td><strong>${r.Estado}</strong></td>
        <td class="num">${r.Total_Registros_Original}</td>
        <td class="num">${r.Estudios_Ambientales_BiosAgro}</td>
        <td class="num">${r.Actividades_Academicas_CUCBA}</td>
        <td class="num">${r.Total_Registros_Deduplicado}</td>
        <td class="num">${deltaBadge}</td>
        <td class="num">${r.Celdas_05deg_Cubiertas}</td>`;
      tbody.appendChild(tr);
    });

    // Wire up buttons & toggles
    document.querySelectorAll("[data-mode]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-mode]").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        activeMode = btn.dataset.mode;
        renderLayers();
      });
    });
    document.querySelectorAll("[data-series]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-series]").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        activeSeries = btn.dataset.series;
        renderLayers();
      });
    });
    document.querySelectorAll("[data-cat]").forEach(btn => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-cat]").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        activeCat = btn.dataset.cat;
        renderLayers();
      });
    });
    ["toggle-grid", "toggle-states", "toggle-choropleth", "toggle-basemap"].forEach(id => {
      document.getElementById(id).addEventListener("change", renderLayers);
    });

    renderLayers();
  </script>
</body>
</html>
"""


def build_interactive_app(repo_root: Path) -> Path:
    pub = repo_root / "data" / "public"
    docs = repo_root / "docs"
    docs.mkdir(parents=True, exist_ok=True)

    grid_obj = json.loads((pub / "grid_05deg_aggregated.geojson").read_text(encoding="utf-8"))
    states_obj = json.loads((docs / "assets" / "mexico_states_ne.geojson").read_text(encoding="utf-8"))
    summary_obj = json.loads((pub / "audit_summary_public.json").read_text(encoding="utf-8"))
    state_rows = pd.read_csv(pub / "state_summary_public.csv").to_dict(orient="records")

    html = (
        HTML_TEMPLATE
        .replace("__GEN_DATE__", summary_obj["audit"]["generated_on"])
        .replace("__GRID_JSON__", json.dumps(grid_obj, ensure_ascii=False, separators=(",", ":")))
        .replace("__STATES_JSON__", json.dumps(states_obj, ensure_ascii=False, separators=(",", ":")))
        .replace("__STATE_ROWS_JSON__", json.dumps(state_rows, ensure_ascii=False, separators=(",", ":")))
    )
    out_html = docs / "index.html"
    out_html.write_text(html, encoding="utf-8")
    return out_html


def main() -> None:
    parser = argparse.ArgumentParser(description="Build interactive Leaflet web app in docs/index.html.")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    out = build_interactive_app(args.repo)
    print(f"OK INTERACTIVE APP: {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
