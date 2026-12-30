# Historical coverage audit

Run from the repository root:

```bash
python scripts/audit_historical_coverage.py
python scripts/audit_historical_coverage.py --format json
```

The audit reports aggregate source-record counts for every year in the 1900–2026 target window, including empty years. It also reports missing/invalid dates and missing or unreadable phase files.

This is a coverage diagnostic, not a global completeness score. A record count is not a count of unique conflicts, events or casualties. The tool does not deduplicate overlapping sources, display row-level information, modify source CSVs, or verify claims. Use the report alongside the [historical coverage plan](HISTORICAL_COVERAGE_PLAN.md) and source codebooks.

Synthetic tests:

```bash
python -m unittest tests.test_audit_historical_coverage -v
```
