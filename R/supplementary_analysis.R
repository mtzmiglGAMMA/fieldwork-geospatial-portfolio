# ==============================================================================
# R/supplementary_analysis.R
# Supplementary statistical cross-check & visualization in R
#
# Consumes strictly the anonymized outputs produced by the primary Python
# pipeline (data/public/) so that R and Python remain 100% consistent and never
# diverge into independent unverified aggregations.
#
# Author: Dr. Miguel Ángel García Martínez (ORCID: 0000-0002-8472-7295)
# ==============================================================================

suppressPackageStartupMessages({
  library(sf)
  library(dplyr)
  library(readr)
  library(ggplot2)
})

grid_sf   <- st_read("data/public/grid_05deg_aggregated.geojson", quiet = TRUE)
grid_csv  <- read_csv("data/public/grid_05deg_aggregated.csv", show_col_types = FALSE)
states_df <- read_csv("data/public/state_summary_public.csv", show_col_types = FALSE)

# 1. Cross-check totals against Python pipeline outputs
stopifnot(nrow(grid_sf) == 79L, nrow(grid_csv) == 79L)
stopifnot(sum(grid_sf$total) == 203L, sum(grid_csv$Total_Registros_Original) == 203L)
stopifnot(sum(grid_sf$total_dedup) == 195L, sum(grid_csv$Total_Registros_Deduplicado) == 195L)
stopifnot(sum(states_df$Total_Registros_Original) == 203L)
stopifnot(nrow(states_df) == 22L)

cat("=== R SUPPLEMENTARY CONSISTENCY CHECK (PASSED) ===\n")
cat("Grid cells (0.5 deg x 0.5 deg, EPSG:4326 WGS84 assumption):", nrow(grid_sf), "\n")
cat("Series A (Original valid records):                        ", sum(grid_sf$total), "\n")
cat("Series B (Exact-row deduplicated valid records):          ", sum(grid_sf$total_dedup), "\n")
cat("Normalized federal states covered:                        ", nrow(states_df), "/ 32\n")
cat("Cells affected by exact-row deduplication:                ", sum(grid_sf$delta_dedup > 0), "\n")

# 2. Frequency class summary table (consistent with Python 5-class grouping)
freq_levels <- c("1–2", "3–4", "5–7", "8–15", "16+")
grid_sf <- grid_sf %>%
  mutate(clase_frec = factor(clase_frec, levels = freq_levels))

print(
  grid_sf %>%
    st_drop_geometry() %>%
    count(clase_frec, name = "cells") %>%
    mutate(pct_cells = round(100 * cells / sum(cells), 1))
)
