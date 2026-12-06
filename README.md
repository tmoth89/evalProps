# Multifamily Construction Cost Benchmark

This project collects public reference data and uses it to evaluate whether AI models reason carefully about U.S. multifamily construction costs. The benchmark tests whether models distinguish observed project costs from permit valuations, price indexes, regional price levels, and affordable-housing project records.

The data can provide context for construction cost analysis, but it does not form a current, representative national panel of verified project hard costs. Read each source's limitations before using it to support a cost estimate.

## Data sources

| Source | Included data and intended use | Main limitation |
| --- | --- | --- |
| Census Building Permits Survey (BPS) | 2025 state and county files; permit counts, authorized units, and stated valuation for buildings with five or more units. The normalized extract retains all-estimate and reported-only series. | Permit valuation is not verified final construction cost. It may include imputed estimates and is not a bid or cost-per-square-foot benchmark. |
| Census Multifamily Housing Units Under Construction Price Index | Quarterly national index workbook for time-trend context. | An index, not project-level cost records or a location factor. |
| Bureau of Economic Analysis Regional Price Parities (RPP) | State and metro price-level context, 2008–2024. | Broad regional price levels are not construction-specific cost adjustments. |
| HUD Low-Income Housing Tax Credit (LIHTC) database | National affordable-housing project inventory and attributes for project context and matching. | The supplied fields do not contain construction costs; the inventory is limited to LIHTC projects. |

The BLS Producer Price Index, Census Construction Spending tables, HUD's historical multifamily cost study, and NYSERDA Buildings of Excellence cost workbook are cataloged as possible context or references. They are not included as collected data in this checkout. Automated retrieval of the NYSERDA workbook returned HTTP 403; see [collection status](docs/collection-status.md) and the [source catalog](data/source_catalog.csv) for details and source links.

## Quick start

Requirements: Python 3.10 or newer. Collection, normalization, and HUD export scripts use the Python standard library.

Collect the latest source files supported by the collector:

```bash
python3 scripts/collect_reference_data.py --latest
```

Collect a range of annual BPS files (for example, 2020–2025):

```bash
python3 scripts/collect_reference_data.py --years 2020-2025
```

The collector records source URLs, retrieval times, file sizes, and SHA-256 checksums in `data/manifest.csv`. It does not overwrite existing files unless `--force` is supplied.

Create the tidy 5+ unit BPS extract for a year already collected:

```bash
python3 scripts/normalize_bps_5plus.py --year 2025
```

Export the main HUD LIHTC project sheet from the staged workbook:

```bash
python3 scripts/extract_hud_lihtc.py
```

These commands may download or regenerate files under `data/`. See [the evaluation guide](eval/README.md) for preparing and running the model benchmark.

## Repository layout

- `data/raw/` — source files as retrieved
- `data/processed/` — normalized or exported data files
- `data/manifest.csv` — retrieval provenance and checksums
- `data/source_catalog.csv` — source descriptions, use, access, and limitations
- `data/groups.csv` — machine-readable source groupings
- `docs/` — collection status and research notes
- `schemas/` — proposed normalized cost-observation schema
- `eval/` — tasks, scoring rubric, Promptfoo configuration, saved runs, and evaluation guide
- `scripts/` — collection and data preparation scripts

## Interpretation

Keep these concepts separate when evaluating answers: hard construction cost, total development cost, permit valuation, escalation indexes, broad price-level measures, and project inventory attributes. No source in this repository alone supports a current, nationally representative multifamily hard-cost estimate. The benchmark's task set is small, and its automated rubric uses phrase and number checks; review raw responses and the audit notes in [the model run report](eval/model-run-report.md) before drawing conclusions about model performance.

## Sources and use

Official URLs and source-specific caveats are recorded in `data/source_catalog.csv`. Federal datasets are generally public domain, but check each source's terms and citation guidance before redistribution. HUD project records can contain project-level location and attribute information; the repository is private by default, and public redistribution should be considered separately.
