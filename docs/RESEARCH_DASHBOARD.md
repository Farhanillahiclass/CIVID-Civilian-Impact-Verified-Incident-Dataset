# CIVID Research Dashboard

Generate the dashboard from the repository root:

```bash
python scripts/generate_research_dashboard.py
```

Open `output/research_dashboard.html` in a browser.

## Dashboard behaviour

- Reads the four phase `events.csv`, `sources.csv`, and `media.csv` files.
- Provides year, country, collection and evidence-status filters.
- Displays record-count charts and a source-linked event index.
- Does not show casualty sums, person-level rows, precise incident locations, or free-text notes.
- Does not change source CSV files.
- Shows infrastructure context images only if an explicit licence, an approved ethics status, a non-identifiable infrastructure subject and a non-graphic media-warning state are all present.

The year filter is designed for the 1900–2026 research target. It does not imply that CIVID has records for every year. Current source coverage is documented in [Historical coverage plan](HISTORICAL_COVERAGE_PLAN.md).

## External libraries

Chart.js is loaded from a public CDN when the page is opened. The page itself is generated with Python's standard library and can still display its table and filters if charts cannot load.
