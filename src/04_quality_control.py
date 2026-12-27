#!/usr/bin/env python3
"""
04_quality_control.py
===============================================================================
Automated privacy, security, structural integrity, and statistical cross-check
audit for the fieldwork-geospatial-portfolio repository.

Verifies:
  1. Zero forbidden private files (.xlsx, .xls, .doc, .docx, .pdf, contracts).
  2. Zero banned private strings (client/project names, RFC/CURP, personal phone,
     exact source point coordinates) across CSV, GeoJSON, HTML, JS, scripts, and
     Markdown documentation.
  3. Zero NUL/control byte corruption in text files.
  4. Exact mathematical agreement across grid CSV, grid GeoJSON, state CSV,
     activity type CSV, and audit JSON (both Original n=203 and Deduplicated n=195).
  5. Presence and valid PNG headers of all 5 static maps + valid HTML structure.

Author: Dr. Miguel Ángel García Martínez (ORCID: 0000-0002-8472-7295)
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import pandas as pd

FORBIDDEN_EXTENSIONS = {".xlsx", ".xls", ".xlsm", ".doc", ".docx", ".pdf"}

# Private project/client names from source Excel & personal sensitive tokens that MUST NEVER leak
BANNED_PATTERNS = [
    r"Bios\s*y\s*Agro",
    r"BiosAgro",
    r"\bCUCBA\b",
    r"MARAYE",
    r"Rancho\s+Leonero",
    r"Ocean\s+Grill",
    r"Condominios\s+Gordon",
    r"Hotel\s+Punta\s+Caliza",
    r"Ciclovia\s+Federalismo",
    r"San\s+Pancho\s+II",
    r"Juan\s+Gil\s+Preciado",
    r"Torre\s+Seattle",
    r"29\.16235",
    r"20\.16235",
    r"21\.52673",
    r"-105\.54156",
    r"-87\.37391",
    r"GAMM88",
]

REQUIRED_MAPS = [
    "figures/map_01_coverage.png",
    "figures/map_02_density.png",
    "figures/map_03_states.png",
    "figures/map_04_activity_types.png",
    "figures/map_05_deduplication_comparison.png",
]

TEXT_EXTENSIONS = {".md", ".py", ".r", ".csv", ".geojson", ".json", ".html", ".css", ".js", ".txt", ".cff"}


def run_quality_control(repo_root: Path) -> dict[str, Any]:
    issues: list[str] = []
    checks: dict[str, Any] = {}

    # 1. Check for forbidden binary/source files
    forbidden_found = []
    for p in repo_root.rglob("*"):
        if ".git" in p.parts:
            continue
        if p.is_file() and p.suffix.lower() in FORBIDDEN_EXTENSIONS:
            forbidden_found.append(str(p.relative_to(repo_root)))
    checks["forbidden_files_count"] = len(forbidden_found)
    if forbidden_found:
        issues.append(f"Forbidden source/binary files found: {forbidden_found}")

    # 2. Scan all text files for banned private strings & NUL byte corruption
    privacy_hits: list[str] = []
    nul_hits: list[str] = []
    scanned_text_files = 0
    for p in repo_root.rglob("*"):
        if ".git" in p.parts or not p.is_file():
            continue
        if p.suffix.lower() in TEXT_EXTENSIONS or p.name in {".gitignore", "LICENSE"}:
            scanned_text_files += 1
            raw = p.read_bytes()
            if b"\x00" in raw:
                nul_hits.append(str(p.relative_to(repo_root)))
            txt = raw.decode("utf-8", errors="replace")
            rel = str(p.relative_to(repo_root)).replace("\\", "/")
            # Skip scanning the regex definition list inside this script & tests
            if rel in {"src/04_quality_control.py", "tests/test_geospatial_pipeline.py"}:
                continue
            for pat in BANNED_PATTERNS:
                if re.search(pat, txt, flags=re.IGNORECASE):
                    privacy_hits.append(f"{rel} matched /{pat}/")

    checks["scanned_text_files"] = scanned_text_files
    checks["nul_corrupted_files"] = nul_hits
    checks["privacy_leak_hits"] = privacy_hits
    if nul_hits:
        issues.append(f"NUL bytes found in text files: {nul_hits}")
    if privacy_hits:
        issues.append(f"Privacy leak pattern hits: {privacy_hits}")

    # 3. Mathematical consistency across CSV, GeoJSON, State CSV, Activity CSV, Audit JSON
    pub = repo_root / "data" / "public"
    grid_csv = pd.read_csv(pub / "grid_05deg_aggregated.csv")
    state_csv = pd.read_csv(pub / "state_summary_public.csv")
    act_csv = pd.read_csv(pub / "activity_type_summary_public.csv")
    grid_gj = json.loads((pub / "grid_05deg_aggregated.geojson").read_text(encoding="utf-8"))
    summary = json.loads((pub / "audit_summary_public.json").read_text(encoding="utf-8"))

    csv_cells = len(grid_csv)
    gj_cells = len(grid_gj["features"])
    csv_tot_orig = int(grid_csv["Total_Registros_Original"].sum())
    gj_tot_orig = sum(int(f["properties"]["total"]) for f in grid_gj["features"])
    st_tot_orig = int(state_csv["Total_Registros_Original"].sum())
    act_tot_orig = int(act_csv["Registros_Original_Validos"].sum())

    csv_tot_dedup = int(grid_csv["Total_Registros_Deduplicado"].sum())
    gj_tot_dedup = sum(int(f["properties"]["total_dedup"]) for f in grid_gj["features"])
    st_tot_dedup = int(state_csv["Total_Registros_Deduplicado"].sum())
    act_tot_dedup = int(act_csv["Registros_Deduplicados_Validos"].sum())

    checks["cross_file_totals"] = {
        "cells_csv": csv_cells,
        "cells_geojson": gj_cells,
        "original_grid_csv": csv_tot_orig,
        "original_grid_geojson": gj_tot_orig,
        "original_state_csv": st_tot_orig,
        "original_activity_csv": act_tot_orig,
        "dedup_grid_csv": csv_tot_dedup,
        "dedup_grid_geojson": gj_tot_dedup,
        "dedup_state_csv": st_tot_dedup,
        "dedup_activity_csv": act_tot_dedup,
        "states_count": len(state_csv),
    }

    if not (csv_cells == gj_cells == 79):
        issues.append(f"Grid cell count mismatch: csv={csv_cells}, geojson={gj_cells}, expected=79")
    if not (csv_tot_orig == gj_tot_orig == st_tot_orig == act_tot_orig == 203):
        issues.append(f"Original valid count mismatch across outputs: {checks['cross_file_totals']}")
    if not (csv_tot_dedup == gj_tot_dedup == st_tot_dedup == act_tot_dedup == 195):
        issues.append(f"Deduplicated valid count mismatch across outputs: {checks['cross_file_totals']}")
    if len(state_csv) != 22:
        issues.append(f"Expected 22 normalized states, found {len(state_csv)}")
    if summary["audit"]["total_rows_original"] != 204:
        issues.append("Audit summary total_rows_original != 204")

    # 4. Verify all 5 static maps exist with valid PNG signatures
    map_status = {}
    for rel in REQUIRED_MAPS:
        mp = repo_root / rel
        ok = mp.exists() and mp.stat().st_size > 20000 and mp.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
        map_status[rel] = {"ok": ok, "bytes": mp.stat().st_size if mp.exists() else 0}
        if not ok:
            issues.append(f"Missing or invalid PNG map: {rel}")
    checks["static_maps"] = map_status

    # 5. Verify interactive app docs/index.html
    idx_path = repo_root / "docs" / "index.html"
    if not idx_path.exists():
        issues.append("Missing docs/index.html")
    else:
        ht = idx_path.read_text(encoding="utf-8")
        req_markers = [
            "Geospatial Portfolio of Academic and Professional Fieldwork in Mexico",
            "Environmental Consulting, Biodiversity Research and Spatial Data Analysis.",
            "Methods and Data Quality",
            "leaflet",
            "mexico_fieldwork_grid_05deg_anonymized",
        ]
        missing_m = [m for m in req_markers if m not in ht]
        checks["interactive_html_bytes"] = len(ht.encode("utf-8"))
        checks["interactive_html_missing_markers"] = missing_m
        if missing_m:
            issues.append(f"docs/index.html missing required sections: {missing_m}")

    # 6. Verify .gitignore protects source Excel and sensitive files
    gi_path = repo_root / ".gitignore"
    if not gi_path.exists() or "*.xlsx" not in gi_path.read_text(encoding="utf-8"):
        issues.append(".gitignore missing or does not exclude *.xlsx")

    checks["passed"] = len(issues) == 0
    checks["issues"] = issues
    return checks


def main() -> None:
    parser = argparse.ArgumentParser(description="Run QA/QC and privacy audit on fieldwork-geospatial-portfolio.")
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parent.parent)
    args = parser.parse_args()
    res = run_quality_control(args.repo)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if not res["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
