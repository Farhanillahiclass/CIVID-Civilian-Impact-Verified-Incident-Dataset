# CIVID source coverage dashboard

The source-only dashboard is generated from the canonical registry:

~~~bash
python scripts/generate_source_coverage_dashboard.py
~~~

The generated page is `output/source_coverage.html`. It summarizes catalogue entries, research domains, platform labels and review statuses. The source register supports text search plus domain and status filters, with a reset control.

## Reading the dashboard correctly

- Catalogue entries are source leads and metadata records, **not** downloaded, verified or approved datasets.
- "Official-platform entries" is a count of registry platform labels, not a verification claim.
- "Country-aggregate unit candidates" is a simple unit-name heuristic. It is not an approval or suitability decision.
- Every source needs its own licence, schema, definitions, geographic/time coverage, provenance, estimation flags and overlap review.
- Missing values remain unknown, not zero. Do not sum overlapping reports as independent observations.

The dashboard intentionally excludes incident rows, event-level details, personal records, precise locations, victim imagery and operational information. Third-party data files remain local and Git-ignored.

Run focused tests:

~~~bash
python -m unittest tests.test_source_coverage_dashboard -v
~~~

The dashboard is a catalogue view only; a successful build does not establish factual accuracy or dataset verification.


## New food-security source leads and workflow illustration

The registry now includes two additional discovery-only leads:

- **WFP HungerMap LIVE**: the current platform describes global monitoring across 95+ countries. Any CIVID intake must be country-level aggregate only and preserve observed-versus-modelled flags, reference periods and source definitions. The platform page does not establish a reusable bulk-download licence or stable schema; those remain review gates. Source: https://hungermap.wfp.org/.
- **FAO World Hunger and Food Insecurity Maps — 2026 SOFI estimates**: the 2026 map presents country-level prevalence indicators, including three-year averages for 2023–2025. Preserve the three-year window, uncertainty and methodology; do not treat visual map classes as precise values. Source: https://www.fao.org/interactive/hunger-map/en/.

A non-violent SVG workflow illustration is embedded near the top of the dashboard at `assets/illustrations/civid-aggregate-data-workflow.svg`. It depicts source discovery, human review, aggregate analysis and transparent reporting. It contains no incident, weapon, victim or geographic operational imagery.

These two additions are **catalogue leads only**. No data were downloaded or verified by adding the entries.
