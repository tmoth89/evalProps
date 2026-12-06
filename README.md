# US Multifamily Construction Cost Evaluation Data

My project is a construction cost intelligence benchmark. Its purpose is to evaluate how well artificial intelligence models reason about construction-related information, especially public data that can be used to understand the multifamily residential construction industry.

In simple terms, I'm testing whether AI can understand construction data without confusing different types of information or making claims that the data cannot support.

Link to Audio Explaination: https://drive.google.com/file/d/18oLNx5mte_-InG_9YuUYO9oh3uNT8KTC/view?usp=sharing

Scope: **United States nationwide; multifamily residential buildings**. This repository starts a reproducible reference-data layer for evaluating construction cost claims. It separates direct project-cost evidence from useful context and proxy measures. 

## What the free sources can support

| Source | Role | Important limitation |
|---|---|---|
| Census Building Permits Survey (BPS), county/state annual ASCII | Permit counts, authorized units, and stated valuation for structures with 5+ units; useful geography and permit-era trend context | Permit valuation is not final hard cost, excludes projects without permits, can be imputed, and is not a verified bid or cost-per-square-foot benchmark |
| BEA Regional Price Parities (RPP) | Broad state/metro price-level context, national=100 | General price levels, not construction-specific location factors |
| BLS Producer Price Index (PPI) | National input/output price escalation series for selected materials and construction services | Not a project cost index; series selection and weights must match the modeled basket |
| Census Construction Spending (C-30) | Aggregate residential construction spending context | Not multifamily project-level cost or unit-level cost |
| HUD multifamily cost/time study | Historical evidence on cost definitions and project heterogeneity | Old, geographically limited New York City study; not a current nationwide benchmark |

The main evidence gap is a current, public, nationally representative dataset of verified multifamily project hard costs with consistent scope, area, quality, and location attributes. Treat every proxy accordingly.

## First collection

Python 3.10+; standard library only. No API keys.

```bash
python3 scripts/collect_reference_data.py --latest
```

This downloads the latest final annual Census BPS state and county ASCII files currently published (2025 at the time this collection was prepared), BEA state and metro RPP archives, the Census national quarterly multifamily construction price index, and HUD's national LIHTC project directory. It also attempts NYSERDA's selected project cost workbook; its server currently returns HTTP 403 to automated retrieval. Successful downloads are recorded with source URLs, retrieval timestamps and SHA-256 checksums in `data/manifest.csv`, preserving original bytes under `data/raw/`. Use `--years 2020-2025` to fetch a Census BPS year range. `--latest` collects the companion reference sources. It intentionally does not silently overwrite an existing source file; use `--force` to replace it.

`data/raw/` contains source files, `data/manifest.csv` records provenance, `data/source_catalog.csv` tracks source fit and limitations, and `schemas/` holds the proposed normalized observation model. Raw Census fixed-column/comma-delimited layouts vary by file family; normalize only after applying the matching Census documentation in `docs/`.

To produce a tidy Census extract retaining both full estimates and reported-only values:

```bash
python3 scripts/normalize_bps_5plus.py --year 2025
```

Output: `data/processed/bps_5plus_2025.csv`. State and county observations are separate rows; do not sum across levels. `all_estimates` includes imputed items where applicable, while `reported_only` retains the separately published reported series.

HUD's LIHTC project workbook is also staged from the official ZIP. Export its project sheet to CSV with:

```bash
python3 scripts/extract_hud_lihtc.py
```

The exported file preserves HUD's source columns and values. It is an affordable-housing project inventory, not a cost dataset.

## Grouping and intended use

Use the machine-readable source group labels in `data/groups.csv` when building evaluation tasks. See `docs/collection-status.md` for current downloaded and pending sources.

No public source in this starter collection supplies a current, verified, nationwide project-level hard-cost panel. Keep benchmark answers labeled by cost scope and sample coverage.

## Evaluation design implications

For an eventual scoring task, keep at least these cost concepts separate: hard construction, total development, permit valuation, and modeled replacement cost. Ask for unit and area basis (net vs gross), building height/construction type, scope inclusions, year, geography, and uncertainty. A model that converts BPS permit valuation or BEA RPP directly into a current hard-cost answer should be scored down for category error.

The starter benchmark is in `eval/`: eight tasks, answer keys, weighted scoring criteria, and a standard-library scoring script. See `eval/README.md` for the output format and instructions for recording a model run.

## Sources and citations

See `data/source_catalog.csv` and `docs/research-notes.md`. U.S. federal government datasets are generally public domain; check source terms and citation guidance before redistribution. This repository stores downloadable Census source extracts only when collected by the user.
