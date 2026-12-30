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
