# Collection status

Collection pass: 2026-11-07 (Pacific); retrieval timestamps in the manifest are UTC.

## Collected

- Census BPS 2025 state and county annual files; normalized 5+ unit extract.
- BEA SARPP and MARPP archives (state and metro RPP series, 2008–2024).
- Census quarterly multifamily housing units under construction price index workbook.
- HUD LIHTC public project database archive (55,345 project rows). The project workbook, building workbook, and 2024 data dictionary are staged under `data/processed/hud_lihtc/`; a CSV export of the main project sheet is also available. It provides project inventory and attributes, not construction costs.

## Pending source

The official NYSERDA Buildings of Excellence cost workbook is cataloged but the server returned HTTP 403 to automated download requests. It remains available from the official [NYSERDA resources page](https://www.nyserda.ny.gov/All-Programs/Multifamily-Buildings-of-Excellence/Winners/Resources) as “June 2024 Buildings of Excellence Construction Cost Data.” The direct file URL is recorded in `data/source_catalog.csv`. The workbook is project-cost estimate data for a selected New York low-carbon building program; it is not a representative national sample.

## Evidence limits

The Census multifamily index provides a national time series but no public underlying project records. HUD LIHTC is a nationwide project directory but does not include cost fields. Public project-level cost coverage remains the main gap. Dataset groups are defined in `data/groups.csv` so project estimates, index series, permit values, and broad regional price levels do not get treated as interchangeable.
