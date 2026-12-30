# CIVID source coverage dashboard

The dashboard is generated from the canonical aggregate-only registry:

```bash
python scripts/generate_source_coverage_dashboard.py
```

The generated page is `output/source_coverage.html`. It summarizes discovery leads, research domains, platform labels and review statuses. It provides text search and domain/status filters.

## Reading the dashboard correctly

- Every entry is a discovery lead, not a downloaded, verified or approved dataset.
- Registry unit fields are restricted to national country/year or country/indicator/period aggregate forms.
- Platform labels describe where a source lead was found; they do not establish publisher authority or licence permission.
- Status labels describe intake workflow state, not factual confidence.
- Dashboard counts are catalogue metadata only and must not be reported as downloaded-data counts.

Every source still requires its own licence, schema, definitions, geographic/time coverage, provenance, estimation flags and overlap review.
