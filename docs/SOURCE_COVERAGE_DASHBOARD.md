# CIVID source coverage dashboard

The dashboard is generated from the canonical aggregate-only registry:

```bash
python scripts/generate_source_coverage_dashboard.py
```

The generated page is `output/source_coverage.html`. It summarizes discovery leads, research domains, platform labels and review statuses. It provides text search and domain/status filters.

## Current catalogue snapshot

- Total catalogue records: **153**.
- UN SDG indicator-family discovery leads: **119**.
- Other source records: **34**.
- Raw third-party data files committed: **0**; acquisition snapshots remain local and Git-ignored.

The 119 SDG records are indicator families from one official database, not 119 separate downloaded files or independent publishers. The dashboard's record count is not a count of acquired, validated or approved datasets.

## Reading the dashboard correctly

- Every entry is a discovery lead, not a downloaded, verified or approved dataset.
- Registry unit fields are restricted to national country/year or country/indicator/period aggregate forms.
- Platform labels describe where a source lead was found; they do not establish publisher authority or licence permission.
- Status labels describe intake workflow state, not factual confidence.
- Dashboard counts are catalogue metadata only and must not be reported as downloaded-data counts.

Every source still requires its own licence, schema, definitions, geographic/time coverage, provenance, estimation flags and overlap review.
