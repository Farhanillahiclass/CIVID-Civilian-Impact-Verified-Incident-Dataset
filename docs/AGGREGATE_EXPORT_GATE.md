# Aggregate-only export gate

The legacy `scripts/build_exports.py` remains disabled. This separate command accepts exactly one local country/year aggregate snapshot and writes only allowlisted aggregate columns under `exports/aggregate/`. It never reads legacy phase tables, event/person records, or combines sources.

## Required human review

A snapshot manifest must have status `approved_for_aggregate_publication` and include publisher, source URL, licence, definitions, coverage, reporting period, estimation flags, overlap review, and a `human_review` object with reviewer, review date and approval reference. It must also pass the existing checksum, row-count and exact-schema checks. The approval metadata is a workflow gate, not proof that the source is accurate or that the approval is genuine.

The accepted CSV schema is deliberately narrow: country name, ISO3 code, year, indicator code/name, value and unit. Public output omits the country-name field and contains only ISO3/year/indicator/value/unit. Blank values remain blank. Duplicate country/year/indicator observations are rejected. One source is exported at a time; no estimates are summed or merged.

## Run

After a dataset has been independently reviewed and its local manifest updated with the required approval metadata:

```bash
python scripts/build_aggregate_exports.py --manifest data/external/world_bank_wdi/total_population.manifest.json
```

The command refuses pending-review snapshots, incomplete metadata, checksum or row-count mismatches, unexpected columns, duplicate observations, path escapes and overwrites. Outputs are created separately from historical `exports/` files and still require a final publication review.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests use synthetic temporary data only. They do not download, inspect or modify any third-party snapshots.
