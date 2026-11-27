# pde-bioelectricity-ex-post

Replication data and code for:

> Caneppele, F.L., Guido, A., Fontana, R.Y.A., Gimenes, A.L.V., Frigo, M.M. *Planning on a trend that stopped: a multi-edition ex-post evaluation of Brazil's ten-year plan projections for sugarcane bioelectricity.* Manuscript submitted to *Energy Policy*.

The repository compares the projections of sugarcane bagasse and straw electricity exported to Brazil's interconnected grid (SIN) in nine editions of the Ten-Year Energy Expansion Plan (*Plano Decenal de Expansão de Energia*, PDE 2023 to PDE 2034, published 2014–2024) with realised grid supply in 2014–2025. It also assesses the current plan (PDE 2035) and the draft PDE 2036. One command reproduces every statistic, table and figure in the article.

## Reproduce

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python run_all.py
```

`run_all.py` runs, in order:

| Step | Script | Output |
|---|---|---|
| 1 | `code/build_stage2_data.py` | `data/pde_vintages.csv`, `data/realised_series_2014_2025.csv`, `data/pde_cane_projections.csv`, `data/data_audit_table.csv`, `data/digitization/workbook_validation.csv` |
| 2 | `code/reproduce_metrics.py` | `code/output/metrics_output.txt` (all numbers cited in the article) and `code/output/*.csv` |
| 3 | `code/reproduce_metrics.py --legacy` | Reproduces the earlier single-edition analysis of PDE 2027 and checks that it is **byte-identical** to `legacy_v2/metrics_output.txt` |
| 4 | `code/make_tables.py` | LaTeX tables in `output/tables/` |
| 5 | `code/make_figures.py` | Figures 1–4 in `figures/` (vector PDF, 300-dpi PNG, 1000-dpi TIFF) |

Tested with Python 3.15 and the package versions in `requirements.txt`.

## Contents

```
run_all.py                      single entry point
code/                           analysis scripts (steps 1-5)
data/
  pde_vintages.csv              projected series, one row per edition x target year (GWmed and TWh),
                                with source document, page, figure, extraction method and uncertainty
  realised_series_2014_2025.csv realised grid supply (GWh), verification status and second sources
  pde_cane_projections.csv      projected cane processing in PDE 2026 and PDE 2027 (EPE workbooks)
  data_audit_table.csv          one row per input value: source, page/table, URL, verification status
  realised_candidates.csv       all candidate realised values found, by source (basis of the series)
  realised_validation.md        how each realised value was checked
  pde_inventory.md              inventory of all PDE editions on EPE's website and why each is used or excluded
  wb_pde2026/, wb_pde2027/      EPE data workbooks published with chapter 8 of PDE 2026 and PDE 2027
  digitization/                 extracted chart values (vintages_*.csv), methods (method_*.md),
                                overlay checks (check_*.png), validation against the EPE workbooks,
                                and the extraction scripts (scripts/)
legacy_v2/                      reference output and audit table of the earlier PDE 2027 analysis
```

## Data and methods in brief

- **Projections.** EPE's "curve based on the historical trend" (*curva baseada no histórico*) of grid exports, in average GW (GWmed). For PDE 2026 and PDE 2027 the official values come from EPE's data workbooks. For the other editions they were extracted from the charts in the PDF reports: from the vector drawing commands (better than ±0.01 GWmed; validated against the 22 workbook values, maximum difference about 0.004 GWmed) or, for embedded raster images, by pixel measurement (±0.02 GWmed; ±0.05 for PDE 2023). Every printed data label is reproduced within its rounding interval.
- **Realised supply.** UNICA's long series of bagasse and straw electricity delivered to the grid (Ministry of Mines and Energy data to 2018, CCEE metering from 2019), checked year by year against EPE's annual biofuel outlooks. The 2014 and 2015 values differ between sources and are tested in a sensitivity analysis.
- **Conversion.** TWh = GWmed × 8.76 (8,760 h; leap years change no value by more than 0.3%).
- **Metrics.** Deviation from plan (R − P)/P, MAPE, log error, lead time (target year − publication year), level/growth decomposition, matched-window growth rates, a no-change benchmark, empirical error bands for PDE 2035 and a duration-matched comparison of the growth it requires.

## Caveats

- The 58 projected–realised pairs share realised years and are **not independent**; all statistics are descriptive.
- Publication years partly rely on proxies (data cut-off or study booklets); sensitivity analyses are reported.
- Crop years (April–March) are matched to the calendar year in which they start when cane volumes are compared with calendar-year exports.
- The original PDE reports and UNICA/EPE bulletins (about 350 MB) are **not** redistributed here; every document is identified by its official URL in `data/pde_vintages.csv`, `data/realised_candidates.csv` and `data/data_audit_table.csv`. The extraction scripts in `data/digitization/scripts/` are provided for transparency; to re-run them, download the PDFs into `data/pde_sources/<edition>/` (file names are given in `data/pde_vintages.csv`) and run the scripts from the repository root. They require `pymupdf`.

## Licence

- **Code** (`*.py`): MIT licence (see `LICENSE`).
- **Data compiled by the authors** (`data/*.csv`, `data/*.md`, `data/digitization/`, `legacy_v2/`): Creative Commons Attribution 4.0 International (CC BY 4.0).
- **EPE data workbooks** (`data/wb_pde2026/`, `data/wb_pde2027/`): original files published by Empresa de Pesquisa Energética (EPE), redistributed unchanged for reproducibility; they remain subject to EPE's terms of use.

## Use of AI-assisted tools

Claude (Anthropic) was used to retrieve public documents, write the extraction and analysis code, and draft text; Gemini (Google) to scan the literature and check consistency; ChatGPT (OpenAI) to review drafts. Every value was traced by the authors to the primary document recorded in `data/data_audit_table.csv`.

## How to cite

Please cite the article and this dataset (see `CITATION.cff`):

> Caneppele, F.L., Guido, A., Fontana, R.Y.A., Gimenes, A.L.V., Frigo, M.M. (2026). Replication data and code for: Planning on a trend that stopped (v1.0.0) [dataset]. Zenodo. https://doi.org/10.5281/zenodo.24573361

All versions: https://doi.org/10.5281/zenodo.24573360
