# CIVID source coverage dashboard

Generate the registry-only dashboard from the repository root:

```bash
python scripts/generate_source_coverage_dashboard.py
```

The output is `output/source_coverage.html`. It displays source catalogue entries, domains, coverage descriptions, measurement units, publisher links and review statuses.

**Important:** catalogue entries are not downloaded datasets. A discovery-only or pending-review status must never be presented as verified or acquired. This dashboard intentionally excludes incident rows, personal records, precise locations, casualty imagery and operational details.

Run the focused tests:

```bash
python -m unittest tests.test_source_coverage_dashboard -v
```

The source register is `data/reference/global_dataset_registry.json`. Keep upstream data files in Git-ignored local storage and review licence, schema, provenance, definitions and reporting periods before any acquisition or promotion.
