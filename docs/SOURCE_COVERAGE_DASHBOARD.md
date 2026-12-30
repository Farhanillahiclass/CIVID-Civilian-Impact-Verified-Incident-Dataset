# CIVID source coverage dashboard

The dashboard is generated from the canonical aggregate-only registry:

```bash
python scripts/generate_source_coverage_dashboard.py
```

The generated page is `output/source_coverage.html`. It summarizes discovery leads, research domains, platform labels and review statuses. It provides text search, domain/status filters, sortable source columns, configurable pagination, and CSV export of the currently filtered results. The export includes catalogue metadata only; it does not download third-party datasets or change their review status.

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

## Interactive controls

- Search across source metadata.
- Filter by research domain, source platform, workflow status and licence-note caveat marker. The licence filter is a text heuristic, not a licence approval.
- Sort the first seven columns by selecting a column heading; keyboard Enter/Space is supported.
- Show 10, 25, 50 or 100 rows per page.
- Export all currently filtered catalogue rows, including the registry's licence note, as a UTF-8 CSV file. Cells beginning with spreadsheet formula characters are prefixed safely to reduce CSV formula-injection risk.
- Reset filters to restore the full catalogue.

The CSV is a convenience export of registry metadata, not a dataset acquisition or publication approval.
\nThe licence-note column displays the registry's own text. A "review" flag means the text contains a review/verification/terms caveat; a "no caveat marker" flag does not mean reuse is approved. All records still require source-specific licence review.\n
## Open the interactive dashboard locally

From the repository root, generate the current page and start Python's local static-file server:

```bash
python scripts/generate_source_coverage_dashboard.py
python -m http.server 8000 --directory output
```

Open [http://localhost:8000/source_coverage.html](http://localhost:8000/source_coverage.html) in your browser. Keep the terminal window open while using the dashboard; press Ctrl+C to stop the local server. This serves the generated HTML from your own computer and does not publish it to the internet.

## Accessibility and empty states

The source table includes an explicit no-results message when the current search and filters match zero records. Search/filter result counts remain announced through a live region. Sortable column headings expose their current `aria-sort` state, and both input and change events update filters. CSV export reports how many catalogue rows were exported and gives a clear message when there are no matching rows.

These are usability improvements only; they do not change the meaning or verification status of catalogue records.
