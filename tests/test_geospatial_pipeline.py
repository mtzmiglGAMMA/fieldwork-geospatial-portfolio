#!/usr/bin/env python3
"""
tests/test_geospatial_pipeline.py
===============================================================================
Automated end-to-end verification suite covering all 12 checks required for
reproducibility, QA/QC normalization, grid aggregation, interactive web app
integrity, and privacy/security compliance.

Run with standard library unittest (or pytest):
  python -m unittest discover -s tests -v
  (Pass local Excel path via env var FIELDWORK_SOURCE_XLSX to include raw-source tests.)
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
sys.path.insert(0, str(SRC_DIR))

import importlib.util


def load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / rel_path)
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


mod_audit = load_module("audit_mod", "src/01_audit_and_anonymize.py")
mod_maps = load_module("maps_mod", "src/02_generate_maps.py")
mod_web = load_module("web_mod", "src/03_build_interactive_map.py")
mod_qc = load_module("qc_mod", "src/04_quality_control.py")


def resolve_source_xlsx() -> Path | None:
    env_p = os.environ.get("FIELDWORK_SOURCE_XLSX")
    if env_p and Path(env_p).exists():
        return Path(env_p)
    default_local = REPO_ROOT.parent / "01_DATOS_FUENTE" / "Participaciones Trabajo de Campo Academico y Laboral.xlsx"
    if default_local.exists():
        return default_local
    return None


class TestGeospatialPortfolioPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.source_xlsx = resolve_source_xlsx()
        cls.pub = REPO_ROOT / "data" / "public"

    def test_01_source_two_sheets_and_204_rows(self) -> None:
        if self.source_xlsx is None:
            self.skipTest("Local source Excel not present (expected outside public repo).")
        df, summary = mod_audit.load_and_audit(self.source_xlsx)
        self.assertEqual(summary["rows_estudios_ambientales"], 122)
        self.assertEqual(summary["rows_actividad_academica"], 82)
        self.assertEqual(summary["total_rows_original"], 204)
        self.assertEqual(len(df), 204)

    def test_02_exact_duplicates_8_extra_rows(self) -> None:
        if self.source_xlsx is None:
            self.skipTest("Local source Excel not present.")
        _, summary = mod_audit.load_and_audit(self.source_xlsx)
        self.assertEqual(summary["exact_duplicate_groups"], 6)
        self.assertEqual(summary["exact_duplicate_extra_rows"], 8)
        self.assertEqual(summary["total_rows_deduplicated"], 196)
        self.assertEqual(summary["valid_coords_deduplicated"], 195)

    def test_03_outlier_exclusion_and_missing_fields_preserved(self) -> None:
        if self.source_xlsx is None:
            self.skipTest("Local source Excel not present.")
        df, summary = mod_audit.load_and_audit(self.source_xlsx)
        self.assertEqual(summary["excluded_outliers"], 1)
        self.assertEqual(summary["valid_coords_original"], 203)
        self.assertEqual(summary["inc_06_missing_municipio_academica"], 1)
        self.assertEqual(summary["inc_06_missing_localidad_academica"], 1)
        # Verify row 69 & 79 in Academic Activity sheet remain NA
        r69 = df[(df["hoja_fuente"] == mod_audit.CAT_ACAD) & (df["fila_excel"] == 69)].iloc[0]
        r79 = df[(df["hoja_fuente"] == mod_audit.CAT_ACAD) & (df["fila_excel"] == 79)].iloc[0]
        self.assertTrue(pd.isna(r69["municipio_raw"]))
        self.assertTrue(pd.isna(r79["localidad_raw"]))

    def test_04_state_normalizations_inc02_to_inc05(self) -> None:
        if self.source_xlsx is None:
            self.skipTest("Local source Excel not present.")
        df, summary = mod_audit.load_and_audit(self.source_xlsx)
        self.assertEqual(summary["inc_02_holbox_fixed"], 1)
        self.assertEqual(summary["inc_03_balleza_fixed"], 4)
        self.assertEqual(summary["inc_04_morelia_fixed"], 4)
        self.assertEqual(summary["inc_05_slp_fixed"], 1)
        self.assertNotIn("Morelia", set(df["estado_norm"]))
        self.assertNotIn("San Luís Potosí", set(df["estado_norm"]))

    def test_05_dms_to_decimal_degree_consistency(self) -> None:
        if self.source_xlsx is None:
            self.skipTest("Local source Excel not present.")
        _, summary = mod_audit.load_and_audit(self.source_xlsx)
        self.assertLess(summary["max_dms_dd_diff_deg"], 1e-6)

    def test_06_grid_generation_79_cells(self) -> None:
        if self.source_xlsx is None:
            self.skipTest("Local source Excel not present.")
        df, _ = mod_audit.load_and_audit(self.source_xlsx)
        grid_df, gj, stats = mod_audit.aggregate_grid_05deg(df)
        self.assertEqual(len(grid_df), 79)
        self.assertEqual(len(gj["features"]), 79)
        self.assertEqual(stats["total_cells_original"], 79)
        self.assertEqual(stats["total_cells_deduplicated"], 79)
        self.assertEqual(stats["cells_affected_by_dedup"], 5)

    def test_07_csv_geojson_state_exact_agreement(self) -> None:
        grid_csv = pd.read_csv(self.pub / "grid_05deg_aggregated.csv")
        state_csv = pd.read_csv(self.pub / "state_summary_public.csv")
        act_csv = pd.read_csv(self.pub / "activity_type_summary_public.csv")
        grid_gj = json.loads((self.pub / "grid_05deg_aggregated.geojson").read_text(encoding="utf-8"))

        self.assertEqual(len(grid_csv), 79)
        self.assertEqual(len(grid_gj["features"]), 79)
        self.assertEqual(len(state_csv), 22)
        self.assertEqual(int(grid_csv["Total_Registros_Original"].sum()), 203)
        self.assertEqual(sum(f["properties"]["total"] for f in grid_gj["features"]), 203)
        self.assertEqual(int(state_csv["Total_Registros_Original"].sum()), 203)
        self.assertEqual(int(act_csv["Registros_Original_Validos"].sum()), 203)
        self.assertEqual(int(grid_csv["Total_Registros_Deduplicado"].sum()), 195)
        self.assertEqual(sum(f["properties"]["total_dedup"] for f in grid_gj["features"]), 195)
        self.assertEqual(int(state_csv["Total_Registros_Deduplicado"].sum()), 195)

    def test_08_interactive_map_html_integrity(self) -> None:
        idx = REPO_ROOT / "docs" / "index.html"
        self.assertTrue(idx.exists())
        txt = idx.read_text(encoding="utf-8")
        self.assertIn("Geospatial Portfolio of Academic and Professional Fieldwork in Mexico", txt)
        self.assertIn("Environmental Consulting, Biodiversity Research and Spatial Data Analysis.", txt)
        self.assertIn("Methods and Data Quality", txt)
        self.assertIn("toggle-choropleth", txt)
        self.assertIn("data-series", txt)

    def test_09_privacy_and_zero_confidential_files(self) -> None:
        res = mod_qc.run_quality_control(REPO_ROOT)
        self.assertTrue(res["passed"], f"QC failed: {res['issues']}")
        self.assertEqual(res["forbidden_files_count"], 0)
        self.assertEqual(len(res["privacy_leak_hits"]), 0)
        self.assertEqual(len(res["nul_corrupted_files"]), 0)

    def test_10_map_reproducibility_from_public_data(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            (tmp_root / "data" / "public").mkdir(parents=True)
            (tmp_root / "docs" / "assets").mkdir(parents=True)
            for fn in (
                "grid_05deg_aggregated.geojson",
                "audit_summary_public.json",
                "state_summary_public.csv",
                "activity_type_summary_public.csv",
            ):
                (tmp_root / "data" / "public" / fn).write_bytes((self.pub / fn).read_bytes())
            (tmp_root / "docs" / "assets" / "mexico_states_ne.geojson").write_bytes(
                (REPO_ROOT / "docs" / "assets" / "mexico_states_ne.geojson").read_bytes()
            )
            outs = mod_maps.generate_all_maps(tmp_root)
            self.assertEqual(len(outs), 5)
            for p in outs:
                self.assertTrue(p.exists())
                self.assertEqual(p.read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
                self.assertGreater(p.stat().st_size, 100000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
