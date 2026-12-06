# Research notes

Prepared 2026-11-07 for US nationwide multifamily residential building evaluation.

## Census BPS

The Building Permits Survey covers new privately owned residential construction and publishes buildings, housing units, and permit valuation for 1, 2, 3–4, and 5+ unit structures. Annual files are available at state, CBSA, county, and place geographies. The selected 5+ category is the closest nationwide public multifamily proxy, but its valuation is a permit-stage estimate, not audited construction cost. Census documents imputation for nonresponse and missing valuation; the published totals combine reported, monthly-derived, and imputed records. See the BPS methodology and county ASCII documentation before comparing small geographies or deriving valuation per unit.

The state ASCII file reports valuation in thousands of dollars; county ASCII values are in dollars. The normalized extract converts state values to dollars and labels the result `permit_valuation_usd`. This is necessary before comparing or aggregating geographic levels.

The collector fetches annual state and county data so nationwide totals and geography-level analysis can be cross-checked. It does not combine or deduplicate the levels: county rows are nested and state rows are aggregates.

## BEA RPP

BEA RPPs compare broad price levels across states and metropolitan areas, expressed relative to the national level. This is context for regional differences, not a construction cost index. Avoid treating it as a direct multiplier for labor, materials, land, or total development.

## BLS PPI

BLS PPI provides industry and commodity series useful for price escalation. Record the exact series ID, population/measure, seasonal adjustment, base, and retrieval date if selecting series. Never splice indexes without checking definitions and revisions. Prefer official BLS downloads or API over third-party repackaging.

## HUD study

HUD's *Cost and Time Associated with New Multifamily Housing Construction* provides project-level historical NYC development-cost comparisons in winter 1967–68 dollars and distinguishes construction from miscellaneous costs. It is valuable for teaching scope/normalization and project heterogeneity, but far too old and localized for a current national baseline.

## Practical schema principles

1. Preserve raw source files and checksums.
2. Keep source observation separate from derived metric and adjustment.
3. Store geography IDs with their vintage and level.
4. Store dollar year, cost scope, and area basis explicitly; unknown is not zero.
5. Keep reported/imputed status where available.
