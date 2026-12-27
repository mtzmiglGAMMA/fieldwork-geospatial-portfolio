#!/usr/bin/env python3
"""
01_audit_and_anonymize.py
===============================================================================
Reproducible geospatial QA/QC, exact-row deduplication sensitivity analysis,
low-frequency privacy evaluation, and public anonymized aggregation pipeline
(0.5° x 0.5° geographic grid, working CRS EPSG:4326 under WGS84 assumption).

IMPORTANT:
- The source Excel workbook is NEVER modified and MUST NEVER be committed to
  the repository. Pass its local path via --source.
- Zero private coordinates, zero client names, and zero private project names
  are written to data/public/.

Author: Dr. Miguel Ángel García Martínez (ORCID: 0000-0002-8472-7295)
"""

from __future__ import annotations

import argparse
import json
import math
from datetime import date
from pathlib import Path
from typing import Any

import pandas as pd

# ---------------------------------------------------------------------------
# Constants & Canonical Classification (Consistent across all outputs & maps)
# ---------------------------------------------------------------------------
FREQ_BINS = [0, 2, 4, 7, 15, 1000]
FREQ_LABELS = ["1–2", "3–4", "5–7", "8–15", "16+"]

SHEET_ENVIRONMENTAL = "Bios y Agro"
SHEET_ACADEMIC = "CUCBA"

CAT_ENV = "Registros de estudios ambientales (Bios y Agro)"
CAT_ACAD = "Registros de actividades académicas y de campo (CUCBA)"
CAT_MIXED = "Mixta (Estudios ambientales + Actividades académicas)"


def classify_frequency(n: int) -> str:
    """Assign a consistent privacy-grouped frequency class label (grouping low-frequency 1–2)."""
    if n <= 2:
        return "1–2"
    if n <= 4:
        return "3–4"
    if n <= 7:
        return "5–7"
    if n <= 15:
        return "8–15"
    return "16+"


def normalize_state(estado: Any, municipio: Any, hoja: str) -> tuple[str, str]:
    """
    Apply documented geographic entity normalizations on derived data only.
    Returns (normalized_state, qa_flag).
    """
    est = "" if pd.isna(estado) else str(estado).strip()
    mun = "" if pd.isna(municipio) else str(municipio).strip()

    # Incidence 2: Holbox captured under Querétaro -> Quintana Roo
    if hoja == SHEET_ENVIRONMENTAL and est == "Querétaro" and mun.lower() == "holbox":
        return "Quintana Roo", "INC-02: Estado normalizado (Querétaro -> Quintana Roo; Holbox)"

    # Incidence 3: Balleza (4 records in CUCBA) attributed to Durango -> Chihuahua
    if hoja == SHEET_ACADEMIC and est == "Durango" and mun.lower() == "balleza":
        return "Chihuahua", "INC-03: Estado normalizado (Durango -> Chihuahua; Balleza)"

    # Incidence 4: Morelia captured as state name -> Michoacán
    if hoja == SHEET_ACADEMIC and est == "Morelia":
        return "Michoacán", "INC-04: Estado normalizado (Morelia -> Michoacán)"

    # Incidence 5: San Luís Potosí -> San Luis Potosí
    if est == "San Luís Potosí":
        return "San Luis Potosí", "INC-05: Ortografía normalizada (San Luís Potosí -> San Luis Potosí)"

    return est, "OK"


def dms_to_dd(sign: Any, deg: Any, minutes: Any, seconds: Any) -> float | None:
    """Independently recompute decimal degrees from DMS columns for QA validation."""
    try:
        s = float(sign)
        d = float(deg)
        m = float(minutes)
        sec = float(seconds)
        if any(math.isnan(x) for x in (s, d, m, sec)):
            return None
        val = abs(d) + abs(m) / 60.0 + abs(sec) / 3600.0
        return -val if s < 0 else val
    except (TypeError, ValueError):
        return None


def load_and_audit(source_xlsx: Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load both sheets of the source workbook and run complete QA/QC checks."""
    if not source_xlsx.exists():
        raise FileNotFoundError(f"Source workbook not found: {source_xlsx}")

    xl = pd.ExcelFile(source_xlsx, engine="openpyxl")
    if SHEET_ENVIRONMENTAL not in xl.sheet_names or SHEET_ACADEMIC not in xl.sheet_names:
        raise ValueError(
            f"Expected sheets '{SHEET_ENVIRONMENTAL}' and '{SHEET_ACADEMIC}', found: {xl.sheet_names}"
        )

    df_env_raw = pd.read_excel(source_xlsx, sheet_name=SHEET_ENVIRONMENTAL, engine="openpyxl")
    df_acad_raw = pd.read_excel(source_xlsx, sheet_name=SHEET_ACADEMIC, engine="openpyxl")

    # Standardize Bios y Agro (preserving row index; NEVER exporting project names)
    env = pd.DataFrame({
        "hoja_fuente": SHEET_ENVIRONMENTAL,
        "fila_excel": df_env_raw.index + 2,
        "categoria": CAT_ENV,
        "entidad_o_proyecto_hash": df_env_raw.iloc[:, 0].astype(str).str.strip(),
        "tipo_actividad": df_env_raw.iloc[:, 1].astype(str).str.strip(),
        "estado_raw": df_env_raw.iloc[:, 2],
        "municipio_raw": df_env_raw.iloc[:, 3],
        "localidad_raw": pd.NA,  # Bios y Agro has no separate locality column
        "nivel_o_programa": df_env_raw.iloc[:, 4].astype(str).str.strip(),
        "lat_dd": pd.to_numeric(df_env_raw.iloc[:, 9], errors="coerce"),
        "lon_dd": pd.to_numeric(df_env_raw.iloc[:, 14], errors="coerce"),
        "lat_dms_check": [
            dms_to_dd(df_env_raw.iloc[i, 5], df_env_raw.iloc[i, 6], df_env_raw.iloc[i, 7], df_env_raw.iloc[i, 8])
            for i in range(len(df_env_raw))
        ],
        "lon_dms_check": [
            dms_to_dd(df_env_raw.iloc[i, 10], df_env_raw.iloc[i, 11], df_env_raw.iloc[i, 12], df_env_raw.iloc[i, 13])
            for i in range(len(df_env_raw))
        ],
    })

    # Standardize CUCBA (preserving missing values as pd.NA — Incidence 6)
    acad = pd.DataFrame({
        "hoja_fuente": SHEET_ACADEMIC,
        "fila_excel": df_acad_raw.index + 2,
        "categoria": CAT_ACAD,
        "entidad_o_proyecto_hash": df_acad_raw.iloc[:, 0].astype(str).str.strip(),
        "tipo_actividad": df_acad_raw.iloc[:, 1].astype(str).str.strip(),
        "estado_raw": df_acad_raw.iloc[:, 2],
        "municipio_raw": df_acad_raw.iloc[:, 3],
        "localidad_raw": df_acad_raw.iloc[:, 4],
        "nivel_o_programa": df_acad_raw.iloc[:, 5].astype(str).str.strip(),
        "lat_dd": pd.to_numeric(df_acad_raw.iloc[:, 10], errors="coerce"),
        "lon_dd": pd.to_numeric(df_acad_raw.iloc[:, 15], errors="coerce"),
        "lat_dms_check": [
            dms_to_dd(df_acad_raw.iloc[i, 6], df_acad_raw.iloc[i, 7], df_acad_raw.iloc[i, 8], df_acad_raw.iloc[i, 9])
            for i in range(len(df_acad_raw))
        ],
        "lon_dms_check": [
            dms_to_dd(df_acad_raw.iloc[i, 11], df_acad_raw.iloc[i, 12], df_acad_raw.iloc[i, 13], df_acad_raw.iloc[i, 14])
            for i in range(len(df_acad_raw))
        ],
    })

    df = pd.concat([env, acad], ignore_index=True)

    # Clean blank strings in municipio/localidad to explicit NA (Incidence 6)
    for col in ("municipio_raw", "localidad_raw"):
        df[col] = df[col].apply(
            lambda v: pd.NA if (pd.isna(v) or str(v).strip() == "") else str(v).strip()
        )

    # Normalize states (Incidences 2–5)
    norm_res = df.apply(
        lambda r: normalize_state(r["estado_raw"], r["municipio_raw"], r["hoja_fuente"]),
        axis=1,
    )
    df["estado_norm"] = [x[0] for x in norm_res]
    df["qa_flag"] = [x[1] for x in norm_res]

    # Verify DMS vs DD consistency
    df["dms_dd_diff_lat"] = (df["lat_dd"] - df["lat_dms_check"]).abs()
    df["dms_dd_diff_lon"] = (df["lon_dd"] - df["lon_dms_check"]).abs()

    # Incidence 1: Bios y Agro row 67 — Jalisco/Tomatlán recorded above 23°N (~29.2°N)
    mask_outlier = (
        (df["hoja_fuente"] == SHEET_ENVIRONMENTAL)
        & (df["estado_norm"] == "Jalisco")
        & (df["lat_dd"] > 23.0)
    )
    df.loc[mask_outlier, "qa_flag"] = (
        "INC-01: OUTLIER_LAT_EXCLUIDO (Jalisco/Tomatlán >23°N; excluido sin inventar coordenada)"
    )

    # Flag missing fields (Incidence 6) without inventing values
    mask_missing_mun = (df["hoja_fuente"] == SHEET_ACADEMIC) & df["municipio_raw"].isna()
    mask_missing_loc = (df["hoja_fuente"] == SHEET_ACADEMIC) & df["localidad_raw"].isna()
    df.loc[mask_missing_mun, "qa_flag"] = df.loc[mask_missing_mun, "qa_flag"].apply(
        lambda s: "INC-06: Municipio faltante preservado como NA" if s == "OK" else f"{s}; INC-06: Municipio NA"
    )
    df.loc[mask_missing_loc, "qa_flag"] = df.loc[mask_missing_loc, "qa_flag"].apply(
        lambda s: "INC-06: Localidad faltante preservada como NA" if s == "OK" else f"{s}; INC-06: Localidad NA"
    )

    # Valid geographic coordinate filter (Mexico bounding box + excluding INC-01 outlier)
    df["coord_valid_mx"] = (
        df["lat_dd"].between(14.5, 32.8)
        & df["lon_dd"].between(-118.5, -86.5)
        & (~mask_outlier)
    )

    # Exact row duplicate detection (per sheet, across all substantive columns)
    dup_cols = [
        "hoja_fuente",
        "entidad_o_proyecto_hash",
        "tipo_actividad",
        "estado_raw",
        "municipio_raw",
        "localidad_raw",
        "nivel_o_programa",
        "lat_dd",
        "lon_dd",
    ]
    df["is_exact_duplicate_extra"] = df.duplicated(subset=dup_cols, keep="first")
    dup_group_counts = df.groupby(dup_cols, dropna=False).size()
    dup_groups_n = int((dup_group_counts > 1).sum())

    # Count unique project/locality names in Bios y Agro (without exposing names)
    uniq_env_names = int(df_env_raw.iloc[:, 0].astype(str).str.strip().nunique())

    audit_summary = {
        "generated_on": date.today().isoformat(),
        "working_crs": "EPSG:4326 (supuesto WGS84; datum original no declarado en fuente)",
        "total_rows_original": int(len(df)),
        "rows_bios_y_agro": int(len(df_env_raw)),
        "rows_cucba": int(len(df_acad_raw)),
        "unique_project_labels_bios_y_agro": uniq_env_names,
        "valid_coords_original": int(df["coord_valid_mx"].sum()),
        "excluded_outliers": int(mask_outlier.sum()),
        "exact_duplicate_groups": dup_groups_n,
        "exact_duplicate_extra_rows": int(df["is_exact_duplicate_extra"].sum()),
        "total_rows_deduplicated": int((~df["is_exact_duplicate_extra"]).sum()),
        "valid_coords_deduplicated": int((df["coord_valid_mx"] & (~df["is_exact_duplicate_extra"])).sum()),
        "inc_02_holbox_fixed": int(df["qa_flag"].str.contains("INC-02").sum()),
        "inc_03_balleza_fixed": int(df["qa_flag"].str.contains("INC-03").sum()),
        "inc_04_morelia_fixed": int(df["qa_flag"].str.contains("INC-04").sum()),
        "inc_05_slp_fixed": int(df["qa_flag"].str.contains("INC-05").sum()),
        "inc_06_missing_municipio_cucba": int(mask_missing_mun.sum()),
        "inc_06_missing_localidad_cucba": int(mask_missing_loc.sum()),
        "max_dms_dd_diff_deg": float(
            max(df["dms_dd_diff_lat"].max(skipna=True), df["dms_dd_diff_lon"].max(skipna=True))
        ),
    }
    return df, audit_summary


def assign_grid_cell(lat: float, lon: float) -> tuple[str, float, float]:
    """Assign 0.5° x 0.5° geographic cell (floor to nearest 0.5°)."""
    lat_min = math.floor(lat * 2.0) / 2.0
    lon_min = math.floor(lon * 2.0) / 2.0
    cid = f"MX_{lat_min:04.1f}N_{abs(lon_min):05.1f}W"
    return cid, lat_min, lon_min


def aggregate_grid_05deg(df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any], dict[str, Any]]:
    """
    Aggregate valid coordinates into 0.5° x 0.5° geographic grid cells for BOTH:
      A. Original valid records (n=203)
      B. Exact-row deduplication sensitivity analysis (n=195)
    Also evaluates low-frequency cell re-identification risk (n <= 2).
    """
    clean = df[df["coord_valid_mx"]].copy()
    grid_vals = clean.apply(lambda r: assign_grid_cell(float(r["lat_dd"]), float(r["lon_dd"])), axis=1)
    clean["Cell_ID"] = [v[0] for v in grid_vals]
    clean["Lat_Min"] = [v[1] for v in grid_vals]
    clean["Lon_Min"] = [v[2] for v in grid_vals]

    rows: list[dict[str, Any]] = []
    features: list[dict[str, Any]] = []

    for cid, grp in clean.groupby("Cell_ID"):
        lat_min = float(grp["Lat_Min"].iloc[0])
        lon_min = float(grp["Lon_Min"].iloc[0])
        lat_max = round(lat_min + 0.5, 2)
        lon_max = round(lon_min + 0.5, 2)

        # Dataset A: Original valid records
        n_tot = int(len(grp))
        n_env = int((grp["hoja_fuente"] == SHEET_ENVIRONMENTAL).sum())
        n_acad = int((grp["hoja_fuente"] == SHEET_ACADEMIC).sum())

        # Dataset B: Deduplicated exact rows
        grp_dedup = grp[~grp["is_exact_duplicate_extra"]]
        n_tot_dedup = int(len(grp_dedup))
        n_env_dedup = int((grp_dedup["hoja_fuente"] == SHEET_ENVIRONMENTAL).sum())
        n_acad_dedup = int((grp_dedup["hoja_fuente"] == SHEET_ACADEMIC).sum())
        delta_dedup = n_tot - n_tot_dedup

        if n_env > 0 and n_acad > 0:
            dom = CAT_MIXED
            dom_short = "Mixta"
        elif n_env > 0:
            dom = CAT_ENV
            dom_short = "Estudios ambientales"
        else:
            dom = CAT_ACAD
            dom_short = "Actividades académicas"

        estados = "; ".join(sorted(grp["estado_norm"].unique()))
        f_class = classify_frequency(n_tot)
        f_class_dedup = classify_frequency(n_tot_dedup)

        # Privacy assessment: low-frequency environmental cells (n_env in {1,2})
        # Because each cell spans 0.5° (~55.6 km N-S x ~48-53 km E-W depending on latitude)
        # and contains zero client/project names, exact locations are not recoverable;
        # however, we explicitly flag low-frequency cells (n <= 2) as grouped class "1–2 (baja frecuencia)"
        # for optional privacy-hardened display.
        low_freq_flag = n_tot <= 2
        priv_class = "1–2 (agrupada baja frecuencia)" if low_freq_flag else f_class

        # Activity group breakdown (broad public categories only)
        t_series = grp["tipo_actividad"]
        n_mia = int(t_series.str.contains("Manifestación de Impacto Ambiental|Exención", case=False, na=False).sum())
        n_custf = int(t_series.str.contains("Cambio de Uso de Suelo", case=False, na=False).sum())
        n_seg_otros = n_env - n_mia - n_custf
        n_colecta = int(t_series.str.contains("Colecta botánica", case=False, na=False).sum())
        n_herbario = int(t_series.str.contains("Herbario|laboratorio", case=False, na=False).sum())
        n_verano = n_acad - n_colecta - n_herbario

        row_dict = {
            "Cell_ID": cid,
            "Lat_Min": round(lat_min, 2),
            "Lat_Max": lat_max,
            "Lon_Min": round(lon_min, 2),
            "Lon_Max": lon_max,
            "Centroid_Lat": round(lat_min + 0.25, 2),
            "Centroid_Lon": round(lon_min + 0.25, 2),
            "Total_Registros_Original": n_tot,
            "Estudios_Ambientales_BiosAgro": n_env,
            "Actividades_Academicas_CUCBA": n_acad,
            "Total_Registros_Deduplicado": n_tot_dedup,
            "Academico_Deduplicado": n_acad_dedup,
            "Delta_Deduplicacion": delta_dedup,
            "Clase_Frecuencia": f_class,
            "Clase_Frecuencia_Deduplicada": f_class_dedup,
            "Clase_Privacidad_BajaFrec": priv_class,
            "Baja_Frecuencia_n_le_2": low_freq_flag,
            "Categoria_Dominante": dom_short,
            "MIA_y_Exenciones": n_mia,
            "CUSTF_DTU_y_ETJ": n_custf,
            "Seguimiento_Mod_Otros": n_seg_otros,
            "Colecta_Botanica": n_colecta,
            "Herbarios_y_Lab": n_herbario,
            "Verano_Cientifico": n_verano,
            "Estados_Cubiertos": estados,
        }
        rows.append(row_dict)

        features.append({
            "type": "Feature",
            "properties": {
                "cell_id": cid,
                "total": n_tot,
                "ambiental": n_env,
                "academico": n_acad,
                "total_dedup": n_tot_dedup,
                "academico_dedup": n_acad_dedup,
                "delta_dedup": delta_dedup,
                "clase_frec": f_class,
                "clase_frec_dedup": f_class_dedup,
                "clase_priv": priv_class,
                "baja_frec": low_freq_flag,
                "categoria": dom_short,
                "categoria_larga": dom,
                "mia_exencion": n_mia,
                "custf_dtu_etj": n_custf,
                "seg_mod_otros": n_seg_otros,
                "colecta_botanica": n_colecta,
                "herbarios_lab": n_herbario,
                "verano_cientifico": n_verano,
                "estados": estados,
            },
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [round(lon_min, 2), round(lat_min, 2)],
                    [lon_max, round(lat_min, 2)],
                    [lon_max, lat_max],
                    [round(lon_min, 2), lat_max],
                    [round(lon_min, 2), round(lat_min, 2)],
                ]],
            },
        })

    grid_df = pd.DataFrame(rows).sort_values(
        ["Total_Registros_Original", "Cell_ID"], ascending=[False, True]
    ).reset_index(drop=True)

    features.sort(key=lambda f: (-f["properties"]["total"], f["properties"]["cell_id"]))
    geojson = {
        "type": "FeatureCollection",
        "name": "mexico_fieldwork_grid_05deg_anonymized",
        "crs_note": "EPSG:4326 (WGS84 working assumption; original datum unspecified in source)",
        "generated_on": date.today().isoformat(),
        "features": features,
    }

    # Sensitivity & privacy statistics
    affected_cells = grid_df[grid_df["Delta_Deduplicacion"] > 0]
    low_freq_cells = grid_df[grid_df["Baja_Frecuencia_n_le_2"]]
    grid_stats = {
        "total_cells_original": int(len(grid_df)),
        "total_cells_deduplicated": int((grid_df["Total_Registros_Deduplicado"] > 0).sum()),
        "cells_affected_by_dedup": int(len(affected_cells)),
        "affected_cell_ids": affected_cells["Cell_ID"].tolist(),
        "max_records_per_cell_original": int(grid_df["Total_Registros_Original"].max()),
        "max_records_per_cell_dedup": int(grid_df["Total_Registros_Deduplicado"].max()),
        "cells_n_eq_1": int((grid_df["Total_Registros_Original"] == 1).sum()),
        "cells_n_eq_2": int((grid_df["Total_Registros_Original"] == 2).sum()),
        "cells_low_freq_n_le_2": int(len(low_freq_cells)),
        "records_in_low_freq_cells": int(low_freq_cells["Total_Registros_Original"].sum()),
        "cells_env_only": int((grid_df["Categoria_Dominante"] == "Estudios ambientales").sum()),
        "cells_acad_only": int((grid_df["Categoria_Dominante"] == "Actividades académicas").sum()),
        "cells_mixed": int((grid_df["Categoria_Dominante"] == "Mixta").sum()),
    }
    return grid_df, geojson, grid_stats


def aggregate_states(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate valid records by normalized Mexican state (original + deduplicated)."""
    clean = df[df["coord_valid_mx"]].copy()
    clean["Cell_ID"] = clean.apply(
        lambda r: assign_grid_cell(float(r["lat_dd"]), float(r["lon_dd"]))[0], axis=1
    )
    rows = []
    for est, grp in clean.groupby("estado_norm"):
        grp_d = grp[~grp["is_exact_duplicate_extra"]]
        n_tot = int(len(grp))
        n_env = int((grp["hoja_fuente"] == SHEET_ENVIRONMENTAL).sum())
        n_acad = int((grp["hoja_fuente"] == SHEET_ACADEMIC).sum())
        n_tot_d = int(len(grp_d))
        n_acad_d = int((grp_d["hoja_fuente"] == SHEET_ACADEMIC).sum())
        n_cells = int(grp["Cell_ID"].nunique())
        # Count non-missing unique municipalities only (preserves Incidence 6 NA)
        n_muns = int(grp["municipio_raw"].dropna().nunique())
        rows.append({
            "Estado": est,
            "Total_Registros_Original": n_tot,
            "Estudios_Ambientales_BiosAgro": n_env,
            "Actividades_Academicas_CUCBA": n_acad,
            "Total_Registros_Deduplicado": n_tot_d,
            "Academico_Deduplicado": n_acad_d,
            "Delta_Deduplicacion": n_tot - n_tot_d,
            "Celdas_05deg_Cubiertas": n_cells,
            "Municipios_Registrados_NoNulos": n_muns,
        })
    return pd.DataFrame(rows).sort_values(
        ["Total_Registros_Original", "Estado"], ascending=[False, True]
    ).reset_index(drop=True)


def aggregate_activity_types(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate valid records by broad activity/study type (original + deduplicated)."""
    clean = df[df["coord_valid_mx"]].copy()

    def bucket_type(row: pd.Series) -> str:
        t = str(row["tipo_actividad"])
        if row["hoja_fuente"] == SHEET_ACADEMIC:
            if t.startswith("Herbario"):
                return "Consulta de herbarios (CUCBA)"
            if "Colecta botánica" in t:
                return "Colecta botánica (CUCBA)"
            if "Verano científico" in t:
                return "Verano científico / voluntariado (CUCBA)"
            return "Trabajo de laboratorio (CUCBA)"
        return t

    clean["Grupo_Actividad"] = clean.apply(bucket_type, axis=1)
    rows = []
    for (hoja, grp_act), g in clean.groupby(["hoja_fuente", "Grupo_Actividad"]):
        gd = g[~g["is_exact_duplicate_extra"]]
        rows.append({
            "Origen_Hoja": hoja,
            "Tipo_Actividad_Publico": grp_act,
            "Registros_Original_Validos": int(len(g)),
            "Registros_Deduplicados_Validos": int(len(gd)),
            "Delta_Deduplicacion": int(len(g) - len(gd)),
            "Estados_Cubiertos": int(g["estado_norm"].nunique()),
        })
    return pd.DataFrame(rows).sort_values(
        ["Origen_Hoja", "Registros_Original_Validos"], ascending=[True, False]
    ).reset_index(drop=True)


def write_synthetic_example(out_examples: Path) -> None:
    """Create a 100% synthetic example file demonstrating schema without real data."""
    out_examples.mkdir(parents=True, exist_ok=True)
    syn = pd.DataFrame([
        {"Sheet_Role": "Bios y Agro (Synthetic)", "Activity_Type": "Manifestación de Impacto Ambiental", "State": "Jalisco", "Grid_Lat_Min": 20.5, "Grid_Lon_Min": -103.5, "Record_Count": 5, "Note": "Fictional sample for pipeline testing"},
        {"Sheet_Role": "Bios y Agro (Synthetic)", "Activity_Type": "Documento Técnico Unificado (CUSTF)", "State": "Nayarit", "Grid_Lat_Min": 21.0, "Grid_Lon_Min": -105.0, "Record_Count": 3, "Note": "Fictional sample for pipeline testing"},
        {"Sheet_Role": "CUCBA (Synthetic)", "Activity_Type": "Colecta botánica", "State": "Chihuahua", "Grid_Lat_Min": 28.5, "Grid_Lon_Min": -106.5, "Record_Count": 4, "Note": "Fictional sample for pipeline testing"},
        {"Sheet_Role": "CUCBA (Synthetic)", "Activity_Type": "Consulta de herbarios", "State": "Ciudad de México", "Grid_Lat_Min": 19.0, "Grid_Lon_Min": -99.5, "Record_Count": 2, "Note": "Fictional sample for pipeline testing"},
    ])
    syn.to_csv(out_examples / "synthetic_sample.csv", index=False, encoding="utf-8")


def run_pipeline(source_xlsx: Path, repo_root: Path) -> dict[str, Any]:
    out_public = repo_root / "data" / "public"
    out_examples = repo_root / "data" / "examples"
    out_public.mkdir(parents=True, exist_ok=True)

    df, audit_summary = load_and_audit(source_xlsx)
    grid_df, geojson, grid_stats = aggregate_grid_05deg(df)
    state_df = aggregate_states(df)
    act_df = aggregate_activity_types(df)

    # Save anonymized public tables and GeoJSON
    grid_df.to_csv(out_public / "grid_05deg_aggregated.csv", index=False, encoding="utf-8")
    (out_public / "grid_05deg_aggregated.geojson").write_text(
        json.dumps(geojson, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    state_df.to_csv(out_public / "state_summary_public.csv", index=False, encoding="utf-8")
    act_df.to_csv(out_public / "activity_type_summary_public.csv", index=False, encoding="utf-8")

    # Save machine-readable audit & sensitivity summary (100% aggregated, zero PII)
    full_summary = {
        "audit": audit_summary,
        "grid_stats": grid_stats,
        "states_covered": int(len(state_df)),
        "states_bios_y_agro": int((state_df["Estudios_Ambientales_BiosAgro"] > 0).sum()),
        "states_cucba": int((state_df["Actividades_Academicas_CUCBA"] > 0).sum()),
        "dedup_cell_comparison": grid_df[grid_df["Delta_Deduplicacion"] > 0][
            ["Cell_ID", "Estados_Cubiertos", "Total_Registros_Original", "Total_Registros_Deduplicado", "Delta_Deduplicacion"]
        ].to_dict(orient="records"),
    }
    (out_public / "audit_summary_public.json").write_text(
        json.dumps(full_summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    write_synthetic_example(out_examples)
    return full_summary


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Audit source fieldwork Excel (outside repo) and generate anonymized public geospatial layers."
    )
    parser.add_argument(
        "--source",
        type=Path,
        required=True,
        help="Path to local copy of 'Participaciones Trabajo de Campo Academico y Laboral.xlsx' (never committed).",
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (defaults to parent of src/).",
    )
    args = parser.parse_args()
    summary = run_pipeline(args.source, args.out)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
