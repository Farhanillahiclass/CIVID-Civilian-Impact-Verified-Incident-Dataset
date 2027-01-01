# Aggregate-only export gate

`scripts/build_aggregate_exports.py` accepts exactly one explicitly reviewed local national aggregate snapshot and writes only allowlisted columns under `exports/aggregate/`. It never reads legacy phase tables and never combines sources.

## Required human review

The manifest must have status `approved_for_aggregate_publication`, contain at least one row, and include:
- Publisher, absolute HTTP(S) source URL and licence.
- Definitions, coverage, reporting period, estimation flags and overlap review.
- Human review metadata: reviewer, ISO date or timezone-aware RFC 3339 datetime and approval reference. Naive datetimes are rejected.
- Relative source file path, SHA-256, exact ordered columns and row count.

The accepted source CSV header is:

```text
country_name,country_iso3,year,indicator_code,indicator_name,value,unit
```

The public export header is:

```text
country_iso3,year,indicator_code,indicator_name,value,unit
```

Country codes must be recognized ISO 3166 alpha-3 country/territory codes (plus the explicit XKX Kosovo compatibility code); three-letter region codes such as HIC and WLD are rejected. The JSON Schema checks code syntax; runtime validation checks actual current/historic country membership. Years must be valid four-digit years; indicator metadata and units must be present. Present values must be finite and non-negative. Blank values remain blank. Duplicate country/year/indicator observations and malformed CSV row widths are rejected.

## Atomic no-overwrite output

The CSV and provenance sidecar are written to temporary files in the destination directory, flushed and synced, then published with no-overwrite hard links. If sidecar publication fails, the CSV is rolled back. Existing output files are never overwritten.

## Run

Only after independent source, licence and human publication review:

```bash
python scripts/build_aggregate_exports.py --manifest data/external/world_bank_wdi/total_population.manifest.json
```

The public Python writer accepts a manifest path and intake root, then reloads and revalidates the manifest and source snapshot before writing. It does not accept a pre-validated dictionary/row list that could bypass the source-integrity checks. The gate refuses pending-review or empty snapshots, incomplete metadata, invalid or credential-bearing source URLs/dates, checksum or row-count mismatches, unexpected columns, duplicate observations, path escapes and overwrites.

Approval metadata is a workflow gate, not proof that source facts are accurate or that the approval is genuine. Every generated output still requires final publication review.

## Tests

```bash
python -m unittest tests.test_build_aggregate_exports -v
```

Tests use synthetic temporary data only. They do not download, inspect or modify third-party snapshots.
