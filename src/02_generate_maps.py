#!/usr/bin/env python3
"""
02_generate_maps.py
===============================================================================
Generates five publication-grade static thematic maps (300 DPI PNG) strictly
from the anonymized public datasets in data/public/ and the public-domain
Natural Earth Mexican state boundaries in docs/assets/mexico_states_ne.geojson.

Maps generated in figures/:
  1. map_01_coverage.png                 - General 0.5° x 0.5° grid coverage
  2. map_02_density.png                  - Record density by grid cell (5 classes)
  3. map_03_states.png                   - Federal state choropleth & ranking
  4. map_04_activity_types.png           - Distribution by activity type
  5. map_05_deduplication_comparison.png - Original (n=203) vs. Deduplicated (n=195)

All maps include: title, legend, graphic scale bar (with latitude note),
north arrow, working CRS (EPSG:4326 under WGS84 assumption), elaboration date,
and methodological/privacy note. Zero exact coordinates or private project names.

Author: Dr. Miguel Ángel García Martínez (ORCID: 0000-0002-8472-7295)
"""

from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon as MplPolygon
import numpy as np
import pandas as pd


# Consistent corporate palette & frequency classes across ALL maps
FREQ_ORDER = ["1–2", "3–4", "5–7", "8–15", "16+"]
FREQ_COLORS = {
    "1–2": "#c7e9b4",
    "3–4": "#7fcdbb",
    "5–7": "#41b6c4",
    "8–15": "#2c7fb8",
    "16+": "#1d3557",
}

CAT_COLORS = {
    "Estudios ambientales": "#1d4ed8",
    "Actividad académica": "#0f766e",
    "Mixta": "#7c3aed",
}

NAVY = "#1b365d"
SLATE = "#334155"
MUTED = "#64748b"
LAND_BG = "#f1f5f9"
LAND_EDGE = "#94a3b8"
OCEAN_BG = "#e6f0f8"


def geojson_geom_to_patches(geom: dict[str, Any]) -> list[MplPolygon]:
    """Convert a GeoJSON Polygon or MultiPolygon to matplotlib Polygon patches."""
    gtype = geom.get("type")
    coords = geom.get("coordinates", [])
    patches: list[MplPolygon] = []
    if gtype == "Polygon" and coords:
        patches.append(MplPolygon(np.asarray(coords[0]), closed=True))
    elif gtype == "MultiPolygon":
        for poly in coords:
            if poly:
                patches.append(MplPolygon(np.asarray(poly[0]), closed=True))
    return patches


def draw_mexico_basemap(
    ax: plt.Axes,
    states_gj: dict[str, Any],
    fill_map: dict[str, str] | None = None,
    default_fill: str = LAND_BG,
    edge_color: str = LAND_EDGE,
    lw: float = 0.55,
) -> None:
    """Render Natural Earth Mexican states as vector polygons."""
    ax.set_facecolor(OCEAN_BG)
    for feat in states_gj["features"]:
        est = feat["properties"]["estado"]
        fc = fill_map.get(est, default_fill) if fill_map else default_fill
        patches = geojson_geom_to_patches(feat["geometry"])
        if patches:
            pc = PatchCollection(patches, facecolor=fc, edgecolor=edge_color, linewidth=lw, zorder=1)
            ax.add_collection(pc)

    ax.set_xlim(-118.2, -86.2)
    ax.set_ylim(14.0, 33.2)
    ax.set_aspect(1.0 / np.cos(np.deg2rad(23.0)))  # Aspect correction at Mexico mean latitude ~23°N
    ax.grid(True, linestyle=":", color="#94a3b8", alpha=0.45, zorder=0)
    ax.set_xlabel("Longitud (°W) — EPSG:4326 (supuesto WGS84)", fontsize=8.5, color=SLATE)
    ax.set_ylabel("Latitud (°N) — EPSG:4326 (supuesto WGS84)", fontsize=8.5, color=SLATE)
    ax.tick_params(labelsize=8, colors=SLATE)
    for sp in ax.spines.values():
        sp.set_edgecolor("#cbd5e1")


def add_north_arrow(ax: plt.Axes, x: float = 0.955, y: float = 0.89) -> None:
    """Draw a clean cartographic north arrow in axes-fraction coordinates."""
    ax.annotate(
        "N",
        xy=(x, y + 0.055),
        xytext=(x, y - 0.035),
        xycoords="axes fraction",
        ha="center",
        va="center",
        fontsize=10,
        fontweight="bold",
        color=NAVY,
        arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.8, mutation_scale=14),
        zorder=10,
    )


def add_scale_bar(ax: plt.Axes, lon0: float = -117.0, lat0: float = 15.1, deg_len: float = 5.0) -> None:
    """
    Draw a graphic reference scale bar explicitly noting geographic degrees
    and approximate ground distance at 23°N (~512 km for 5° longitude at 23°N).
    """
    ax.plot([lon0, lon0 + deg_len], [lat0, lat0], color=NAVY, lw=2.6, zorder=10)
    ax.plot([lon0, lon0], [lat0 - 0.25, lat0 + 0.25], color=NAVY, lw=1.6, zorder=10)
    ax.plot([lon0 + deg_len / 2, lon0 + deg_len / 2], [lat0 - 0.18, lat0 + 0.18], color=NAVY, lw=1.2, zorder=10)
    ax.plot([lon0 + deg_len, lon0 + deg_len], [lat0 - 0.25, lat0 + 0.25], color=NAVY, lw=1.6, zorder=10)
    ax.text(
        lon0 + deg_len / 2,
        lat0 + 0.42,
        "5° lon (≈ 512 km a 23°N)",
        ha="center",
        va="bottom",
        fontsize=7.5,
        fontweight="bold",
        color=NAVY,
        bbox=dict(boxstyle="round,pad=0.2", facecolor="white", edgecolor="none", alpha=0.82),
        zorder=10,
    )


def add_footer(fig: plt.Figure, note: str, gen_date: str) -> None:
    """Add standardized CRS, elaboration date, and privacy/methodological footer."""
    footer = (
        f"CRS de trabajo: EPSG:4326 (supuesto WGS84; datum original no declarado en fuente) | "
        f"Elaborado: {gen_date} | Cuadrícula geográfica 0.5° × 0.5° (dimensión longitudinal variable con la latitud).\n"
        f"{note}"
    )
    fig.text(0.02, 0.012, footer, fontsize=7.2, color=MUTED, va="bottom", ha="left")


def draw_grid_cells(
    ax: plt.Axes,
    grid_gj: dict[str, Any],
    color_fn,
    edge_color: str = "#0f172a",
    lw: float = 0.45,
    alpha: float = 0.88,
    zorder: int = 4,
) -> None:
    for feat in grid_gj["features"]:
        props = feat["properties"]
        fc = color_fn(props)
        if fc is None:
            continue
        patches = geojson_geom_to_patches(feat["geometry"])
        pc = PatchCollection(patches, facecolor=fc, edgecolor=edge_color, linewidth=lw, alpha=alpha, zorder=zorder)
        ax.add_collection(pc)


# ---------------------------------------------------------------------------
# Map 1: General Coverage (0.5° x 0.5° Grid by Category)
# ---------------------------------------------------------------------------
def build_map_01_coverage(grid_gj: dict, states_gj: dict, summary: dict, out_path: Path, gen_date: str) -> None:
    fig, ax = plt.subplots(figsize=(11.5, 7.6), dpi=300)
    draw_mexico_basemap(ax, states_gj)
    draw_grid_cells(ax, grid_gj, lambda p: CAT_COLORS[p["categoria"]])
    add_north_arrow(ax)
    add_scale_bar(ax)

    gs = summary["grid_stats"]
    handles = [
        mpatches.Patch(facecolor=CAT_COLORS["Estudios ambientales"], edgecolor="#0f172a", label=f"Estudios ambientales ({gs['cells_env_only']} celdas)"),
        mpatches.Patch(facecolor=CAT_COLORS["Actividad académica"], edgecolor="#0f172a", label=f"Actividad académica ({gs['cells_acad_only']} celdas)"),
        mpatches.Patch(facecolor=CAT_COLORS["Mixta"], edgecolor="#0f172a", label=f"Cobertura mixta: ambos orígenes ({gs['cells_mixed']} celdas)"),
    ]
    ax.legend(handles=handles, title="Origen de los registros (celda 0.5° × 0.5°)", loc="lower left", bbox_to_anchor=(0.01, 0.13), frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=8, title_fontsize=8.5)

    fig.suptitle(
        "Mapa 1. Cobertura Geográfica General de Actividades de Campo en México (Cuadrícula 0.5° × 0.5°)",
        fontsize=12, fontweight="bold", color=NAVY, y=0.965,
    )
    fig.text(
        0.5, 0.915,
        f"203 registros válidos (de 204 originales; 1 outlier excluido) | {gs['total_cells_original']} celdas activas | {summary['states_covered']} entidades federativas",
        ha="center", fontsize=9, color=SLATE,
    )
    add_footer(fig, "Datos estrictamente agregados y anonimizados: sin coordenadas exactas, sin clientes y sin nombres de proyectos privados. Base territorial: Natural Earth.", gen_date)
    plt.subplots_adjust(left=0.07, right=0.97, top=0.87, bottom=0.11)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Map 2: Record Density by Grid Cell (5 Consistent Classes, Low-Freq Grouped 1-2)
# ---------------------------------------------------------------------------
def build_map_02_density(grid_gj: dict, states_gj: dict, summary: dict, out_path: Path, gen_date: str) -> None:
    fig, ax = plt.subplots(figsize=(11.5, 7.6), dpi=300)
    draw_mexico_basemap(ax, states_gj)
    draw_grid_cells(ax, grid_gj, lambda p: FREQ_COLORS[p["clase_frec"]], lw=0.5, alpha=0.92)
    add_north_arrow(ax)
    add_scale_bar(ax)

    # Annotate top 2 high-density hubs (broad regional labels only, zero private info)
    ax.annotate("Área Metrop. Guadalajara\n(44 reg.)", xy=(-103.25, 20.75), xytext=(-99.2, 23.0),
                fontsize=7.8, fontweight="bold", color=NAVY,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=NAVY, lw=0.7),
                arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0), zorder=11)
    ax.annotate("Costa Jalisco–Nayarit\n(21 reg.)", xy=(-105.25, 20.75), xytext=(-113.8, 22.8),
                fontsize=7.8, fontweight="bold", color=NAVY,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=NAVY, lw=0.7),
                arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.0), zorder=11)

    counts = {k: sum(1 for f in grid_gj["features"] if f["properties"]["clase_frec"] == k) for k in FREQ_ORDER}
    handles = [
        mpatches.Patch(
            facecolor=FREQ_COLORS[k], edgecolor="#0f172a",
            label=f"{k} registros ({counts[k]} celdas)" + (" [baja frec. agrupada]" if k == "1–2" else "")
        )
        for k in FREQ_ORDER
    ]
    ax.legend(handles=handles, title="Clases de frecuencia por celda 0.5° × 0.5°", loc="lower left", bbox_to_anchor=(0.01, 0.13), frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=7.8, title_fontsize=8.3)

    fig.suptitle(
        "Mapa 2. Densidad de Registros Georreferenciados por Celda Geográfica (Clases de Frecuencia)",
        fontsize=12, fontweight="bold", color=NAVY, y=0.965,
    )
    fig.text(
        0.5, 0.915,
        "Clasificación consistente en 5 clases | Agrupación preventiva 1–2 en celdas de baja frecuencia (64 celdas) | Máximo: 44 reg./celda",
        ha="center", fontsize=9, color=SLATE,
    )
    add_footer(fig, "Se optó por clases de frecuencia (1–2, 3–4, 5–7, 8–15, 16+) para reducir el riesgo de identificación indirecta en celdas de baja frecuencia y mantener legibilidad ante asimetría extrema.", gen_date)
    plt.subplots_adjust(left=0.07, right=0.97, top=0.87, bottom=0.11)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Map 3: Coverage by Federal State (Choropleth + Top 12 Horizontal Bar Panel)
# ---------------------------------------------------------------------------
def build_map_03_states(state_df: pd.DataFrame, states_gj: dict, summary: dict, out_path: Path, gen_date: str) -> None:
    fig = plt.figure(figsize=(12.5, 7.6), dpi=300)
    gs_lay = fig.add_gridspec(1, 2, width_ratios=[1.55, 1.0], wspace=0.12)
    ax_map = fig.add_subplot(gs_lay[0, 0])
    ax_bar = fig.add_subplot(gs_lay[0, 1])

    state_tot = dict(zip(state_df["Estado"], state_df["Total_Registros_Original"]))

    def state_color(n: int) -> str:
        if n == 0:
            return "#f1f5f9"
        if n <= 2:
            return FREQ_COLORS["1–2"]
        if n <= 4:
            return FREQ_COLORS["3–4"]
        if n <= 7:
            return FREQ_COLORS["5–7"]
        if n <= 15:
            return FREQ_COLORS["8–15"]
        return FREQ_COLORS["16+"]

    fill_map = {est: state_color(int(n)) for est, n in state_tot.items()}
    draw_mexico_basemap(ax_map, states_gj, fill_map=fill_map, default_fill="#f8fafc", edge_color="#64748b", lw=0.55)
    add_north_arrow(ax_map)
    add_scale_bar(ax_map)

    handles = [mpatches.Patch(facecolor="#f8fafc", edgecolor="#64748b", label="Sin registros (10 estados)")] + [
        mpatches.Patch(facecolor=FREQ_COLORS[k], edgecolor="#64748b", label=f"{k} registros") for k in FREQ_ORDER
    ]
    ax_map.legend(handles=handles, title="Registros válidos / estado", loc="lower left", bbox_to_anchor=(0.01, 0.14), frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=7.3, title_fontsize=7.8)
    ax_map.set_title("Cobertura coroplética por entidad federativa (22 / 32)", fontsize=10, fontweight="bold", color=NAVY, pad=8)

    # Right panel: Top 12 states stacked bar (Environmental vs Academic)
    top12 = state_df.head(12).iloc[::-1]
    y = np.arange(len(top12))
    ax_bar.barh(y, top12["Estudios_Ambientales"], color=CAT_COLORS["Estudios ambientales"], label="Estudios ambientales", height=0.68)
    ax_bar.barh(y, top12["Actividad_Academica"], left=top12["Estudios_Ambientales"], color=CAT_COLORS["Actividad académica"], label="Actividad académica", height=0.68)
    for idx, (_, r) in enumerate(top12.iterrows()):
        tot = int(r["Total_Registros_Original"])
        ax_bar.text(tot + 1.4, idx, f"{tot} ({int(r['Celdas_05deg_Cubiertas'])} cel.)", va="center", fontsize=7.6, color=SLATE, fontweight="bold")
    ax_bar.set_yticks(y)
    ax_bar.set_yticklabels(top12["Estado"], fontsize=8.2, color=SLATE)
    ax_bar.set_xlim(0, 145)
    ax_bar.set_xlabel("Número de registros válidos (n = 203)", fontsize=8.5, color=SLATE)
    ax_bar.set_title("Principales 12 entidades (origen y celdas)", fontsize=10, fontweight="bold", color=NAVY, pad=8)
    ax_bar.grid(axis="x", linestyle=":", alpha=0.5)
    ax_bar.spines["top"].set_visible(False)
    ax_bar.spines["right"].set_visible(False)
    ax_bar.legend(loc="lower right", fontsize=7.4, frameon=True, facecolor="white")

    fig.suptitle("Mapa 3. Cobertura Territorial por Entidad Federativa tras Normalización Geográfica QA/QC", fontsize=12, fontweight="bold", color=NAVY, y=0.965)
    fig.text(0.5, 0.915, f"22 entidades federativas normalizadas ({summary['states_estudios_ambientales']} en Estudios ambientales | {summary['states_actividad_academica']} en Actividad académica) | Correcciones: Holbox→Q. Roo, Balleza→Chih., Morelia→Mich., SLP", ha="center", fontsize=8.4, color=SLATE)
    add_footer(fig, "Totales estatales calculados exclusivamente sobre los 203 registros con coordenadas válidas (excluido el outlier latitudinal fila 67 en Jalisco).", gen_date)
    plt.subplots_adjust(left=0.05, right=0.97, top=0.86, bottom=0.11)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


# ---------------------------------------------------------------------------
# Map 4: Distribution by Activity Type (Spatial Facets + Breakdown Chart)
# ---------------------------------------------------------------------------
def build_map_04_activity_types(grid_gj: dict, states_gj: dict, act_df: pd.DataFrame, out_path: Path, gen_date: str) -> None:
    fig = plt.figure(figsize=(12.6, 7.8), dpi=300)
    gs_lay = fig.add_gridspec(2, 2, width_ratios=[1.18, 1.18], height_ratios=[1.1, 0.95], hspace=0.28, wspace=0.18)
    ax_env = fig.add_subplot(gs_lay[0, 0])
    ax_aca = fig.add_subplot(gs_lay[0, 1])
    ax_bar = fig.add_subplot(gs_lay[1, :])

    # Top-left: Environmental records cells
    draw_mexico_basemap(ax_env, states_gj)
    draw_grid_cells(ax_env, grid_gj, lambda p: FREQ_COLORS[classify_local(p["ambiental"])] if p["ambiental"] > 0 else None, lw=0.45)
    add_north_arrow(ax_env, x=0.94, y=0.86)
    add_scale_bar(ax_env)
    ax_env.set_title("A. Estudios ambientales\n(n = 121 válidos | 31 celdas | 7 estados)", fontsize=8.8, fontweight="bold", color=NAVY, pad=5)

    # Top-right: Academic records cells
    draw_mexico_basemap(ax_aca, states_gj)
    draw_grid_cells(ax_aca, grid_gj, lambda p: FREQ_COLORS[classify_local(p["academico"])] if p["academico"] > 0 else None, lw=0.45)
    add_north_arrow(ax_aca, x=0.94, y=0.86)
    add_scale_bar(ax_aca)
    ax_aca.set_title("B. Actividad académica\n(n = 82 válidos | 56 celdas | 19 estados)", fontsize=8.8, fontweight="bold", color=NAVY, pad=5)

    handles = [mpatches.Patch(facecolor=FREQ_COLORS[k], edgecolor="#0f172a", label=f"{k} reg.") for k in FREQ_ORDER]
    ax_aca.legend(handles=handles, title="Frecuencia / celda", loc="lower left", bbox_to_anchor=(0.01, 0.14), frameon=True, facecolor="white", fontsize=6.8, title_fontsize=7.2, ncol=2)

    # Bottom: Horizontal bar chart by activity type
    short_labels = {
        "Seguimiento de condicionantes ambientales a proyectos aprobados en materia ambiental": "Seguimiento de condicionantes ambientales",
        "Exención de la presentación de la Manifestación de Impacto Ambiental": "Exención de Manifestación de Impacto Ambiental",
        "Modificación a proyectos aprobados en Materia Ambiental": "Modificación a proyectos aprobados (MIA)",
        "Documento Técnico Unificado para el Cambio de Uso de Suelo": "Documento Técnico Unificado (CUSTF)",
        "Estudio Técnico Justificativo para el Cambio de Uso de Suelo": "Estudio Técnico Justificativo (CUSTF)",
    }
    act_sorted = act_df.sort_values("Registros_Original_Validos", ascending=True)
    y = np.arange(len(act_sorted))
    colors = [CAT_COLORS["Estudios ambientales"] if h == "Estudios ambientales" else CAT_COLORS["Actividad académica"] for h in act_sorted["Categoria_Origen"]]
    ax_bar.barh(y, act_sorted["Registros_Original_Validos"], color=colors, height=0.68)
    for i, (_, r) in enumerate(act_sorted.iterrows()):
        v = int(r["Registros_Original_Validos"])
        est_n = int(r["Estados_Cubiertos"])
        ax_bar.text(v + 0.8, i, f"{v} reg. ({est_n} est.)", va="center", fontsize=7.6, color=SLATE, fontweight="bold")
    labels_clean = [short_labels.get(s, s) for s in act_sorted["Tipo_Actividad_Publico"]]
    ax_bar.set_yticks(y)
    ax_bar.set_yticklabels(labels_clean, fontsize=8.0, color=SLATE)
    ax_bar.set_xlim(0, 74)
    ax_bar.set_xlabel("Número de registros válidos (n = 203; sin confundir con clientes o proyectos únicos)", fontsize=8.3, color=SLATE)
    ax_bar.set_title("C. Desglose por tipo de actividad (Estudios ambientales y Actividad académica)", fontsize=9.5, fontweight="bold", color=NAVY, pad=6)
    ax_bar.grid(axis="x", linestyle=":", alpha=0.5)
    ax_bar.spines["top"].set_visible(False)
    ax_bar.spines["right"].set_visible(False)
    bar_handles = [
        mpatches.Patch(facecolor=CAT_COLORS["Estudios ambientales"], label="Estudios ambientales"),
        mpatches.Patch(facecolor=CAT_COLORS["Actividad académica"], label="Actividad académica"),
    ]
    ax_bar.legend(handles=bar_handles, loc="lower right", fontsize=7.8, frameon=True, facecolor="white")

    fig.suptitle("Mapa 4. Distribución Geográfica y Tipológica por Origen y Tipo de Actividad", fontsize=12, fontweight="bold", color=NAVY, y=0.975)
    add_footer(fig, "Las etiquetas corresponden a categorías públicas de trámites ambientales y actividad académica. En Estudios ambientales, 122 filas corresponden a 99 denominaciones de sitio (no a 122 proyectos independientes).", gen_date)
    ax_env.set_position([0.055, 0.50, 0.42, 0.37])
    ax_aca.set_position([0.545, 0.50, 0.42, 0.37])
    ax_bar.set_position([0.33, 0.11, 0.63, 0.31])
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def classify_local(n: int) -> str:
    if n <= 2:
        return "1–2"
    if n <= 4:
        return "3–4"
    if n <= 7:
        return "5–7"
    if n <= 15:
        return "8–15"
    return "16+"


# ---------------------------------------------------------------------------
# Map 5: Original (204->203) vs. Exact-Row Deduplication Sensitivity (196->195)
# ---------------------------------------------------------------------------
def build_map_05_dedup(grid_gj: dict, states_gj: dict, summary: dict, out_path: Path, gen_date: str) -> None:
    fig = plt.figure(figsize=(12.6, 7.6), dpi=300)
    gs_lay = fig.add_gridspec(1, 2, width_ratios=[1.55, 1.0], wspace=0.14)
    ax_map = fig.add_subplot(gs_lay[0, 0])
    ax_cmp = fig.add_subplot(gs_lay[0, 1])

    draw_mexico_basemap(ax_map, states_gj)
    # Draw unchanged cells in soft slate-blue and the 5 affected cells in vivid amber/crimson
    draw_grid_cells(ax_map, grid_gj, lambda p: "#93c5fd" if p["delta_dedup"] == 0 else None, edge_color="#475569", lw=0.4, alpha=0.72, zorder=3)
    draw_grid_cells(
        ax_map, grid_gj,
        lambda p: ("#dc2626" if p["delta_dedup"] >= 3 else ("#ea580c" if p["delta_dedup"] == 2 else "#f59e0b")) if p["delta_dedup"] > 0 else None,
        edge_color="#111827", lw=0.95, alpha=0.96, zorder=6,
    )
    add_north_arrow(ax_map)
    add_scale_bar(ax_map)

    handles = [
        mpatches.Patch(facecolor="#93c5fd", edgecolor="#475569", label="Sin cambio tras deduplicación exacta (74 celdas)"),
        mpatches.Patch(facecolor="#f59e0b", edgecolor="#111827", label="Reducción de −1 registro (3 celdas: Chih., Dgo., Son.)"),
        mpatches.Patch(facecolor="#ea580c", edgecolor="#111827", label="Reducción de −2 registros (1 celda: Chihuahua)"),
        mpatches.Patch(facecolor="#dc2626", edgecolor="#111827", label="Reducción de −3 registros (1 celda: Chih./Dgo.)"),
    ]
    ax_map.legend(handles=handles, title="Efecto de deduplicación exacta (8 filas en Actividad académica)", loc="lower left", bbox_to_anchor=(0.01, 0.14), frameon=True, facecolor="white", edgecolor="#cbd5e1", fontsize=7.2, title_fontsize=7.6)
    ax_map.set_title("Localización de las 5 celdas con diferencia (0 celdas desaparecen)", fontsize=9.8, fontweight="bold", color=NAVY, pad=8)

    # Right panel: Grouped bar chart of the 5 affected cells (Original vs Deduplicated)
    comp = pd.DataFrame(summary["dedup_cell_comparison"])
    y = np.arange(len(comp))
    h = 0.34
    ax_cmp.barh(y + h / 2, comp["Total_Registros_Original"], height=h, color="#1d4ed8", label="A. Registros originales válidos (n = 203)")
    ax_cmp.barh(y - h / 2, comp["Total_Registros_Deduplicado"], height=h, color="#0f766e", label="B. Deduplicación exacta de filas (n = 195)")
    for i, r in comp.iterrows():
        ax_cmp.text(r["Total_Registros_Original"] + 0.12, i + h / 2, f"{int(r['Total_Registros_Original'])}", va="center", fontsize=8, fontweight="bold", color="#1d4ed8")
        ax_cmp.text(r["Total_Registros_Deduplicado"] + 0.12, i - h / 2, f"{int(r['Total_Registros_Deduplicado'])} (−{int(r['Delta_Deduplicacion'])})", va="center", fontsize=8, fontweight="bold", color="#0f766e")

    ylabels = [f"{r['Cell_ID']}\n({r['Estados_Cubiertos']})" for _, r in comp.iterrows()]
    ax_cmp.set_yticks(y)
    ax_cmp.set_yticklabels(ylabels, fontsize=8, color=SLATE)
    ax_cmp.set_xlim(0, 6.8)
    ax_cmp.set_ylim(-1.15, 6.35)
    ax_cmp.set_xlabel("Registros en la celda 0.5° × 0.5°", fontsize=8.5, color=SLATE)
    ax_cmp.set_title("Sensibilidad en las 5 celdas afectadas (de 79 totales)", fontsize=9.8, fontweight="bold", color=NAVY, pad=8)
    ax_cmp.grid(axis="x", linestyle=":", alpha=0.5)
    ax_cmp.spines["top"].set_visible(False)
    ax_cmp.spines["right"].set_visible(False)
    ax_cmp.legend(loc="lower right", fontsize=7.4, frameon=True, facecolor="white")

    # Summary box cleanly positioned above the 5 bars (y=4.8..6.2)
    box_txt = (
        "Resumen de sensibilidad (sin pérdida de cobertura):\n"
        "• A. Originales: 204 filas → 203 válidas (79 celdas)\n"
        "• B. Deduplicación exacta: 196 filas → 195 válidas (79 celdas)\n"
        "• 6 grupos idénticos (8 filas extra) en Actividad académica; 0 en Estudios ambientales\n"
        "• Nota: No presupone error (fuente sin fechas ni ID de voucher)"
    )
    ax_cmp.text(
        0.02, 0.98, box_txt, transform=ax_cmp.transAxes, va="top", ha="left", fontsize=7.2, color=SLATE,
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#f8fafc", edgecolor="#cbd5e1"),
    )

    fig.suptitle("Mapa 5. Análisis de Sensibilidad: Registros Originales (n = 203) vs. Deduplicación Exacta de Filas (n = 195)", fontsize=11.6, fontweight="bold", color=NAVY, y=0.965)
    fig.text(0.5, 0.915, "La cobertura territorial (79 celdas y 22 estados) es 100% invariante ante la deduplicación exacta; solo 5 celdas del norte ajustan su frecuencia", ha="center", fontsize=8.8, color=SLATE)
    add_footer(fig, "La serie B refleja deduplicación exacta de filas en el archivo fuente, no un conteo verificado de participaciones únicas (el Excel carece de fechas o identificadores de ejemplar/voucher).", gen_date)
    plt.subplots_adjust(left=0.05, right=0.97, top=0.86, bottom=0.11)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def generate_all_maps(repo_root: Path) -> list[Path]:
    pub = repo_root / "data" / "public"
    figs = repo_root / "figures"
    figs.mkdir(parents=True, exist_ok=True)

    grid_gj = json.loads((pub / "grid_05deg_aggregated.geojson").read_text(encoding="utf-8"))
    states_gj = json.loads((repo_root / "docs" / "assets" / "mexico_states_ne.geojson").read_text(encoding="utf-8"))
    summary = json.loads((pub / "audit_summary_public.json").read_text(encoding="utf-8"))
    state_df = pd.read_csv(pub / "state_summary_public.csv")
    act_df = pd.read_csv(pub / "activity_type_summary_public.csv")
    gen_date = summary["audit"].get("generated_on", date.today().isoformat())

    outputs = [
        figs / "map_01_coverage.png",
        figs / "map_02_density.png",
        figs / "map_03_states.png",
        figs / "map_04_activity_types.png",
        figs / "map_05_deduplication_comparison.png",
    ]
    build_map_01_coverage(grid_gj, states_gj, summary, outputs[0], gen_date)
    build_map_02_density(grid_gj, states_gj, summary, outputs[1], gen_date)
    build_map_03_states(state_df, states_gj, summary, outputs[2], gen_date)
    build_map_04_activity_types(grid_gj, states_gj, act_df, outputs[3], gen_date)
    build_map_05_dedup(grid_gj, states_gj, summary, outputs[4], gen_date)
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate all 5 publication-grade static maps from data/public/.")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    outs = generate_all_maps(args.repo)
    for p in outs:
        print(f"OK MAP: {p.name} ({p.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
