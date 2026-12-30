# Local dataset inventory

**Status:** read-only local inventory; no public data release or source approval is implied.

CIVID distinguishes source-catalogue records from acquired snapshots. A catalogue entry is a discovery lead. A local manifest is evidence that an intake process recorded a file. An integrity-valid snapshot has matching manifest checksum, row count and supported CSV structure. None of these states establishes factual accuracy, licence permission, methodological quality, independence or publication approval.

## Inventory command

From the repository root:

```bash
python scripts/inventory_local_datasets.py
```

The command recursively finds `*.manifest.json` files under `data/external/`, validates each using the existing intake-manifest audit, counts status and integrity states, and reports duplicate content by SHA-256. It reads only the first CSV row (the header) and screens the actual field names for obvious person/contact identifiers, precise locations, event-level fields, free text, country-pair fields and subnational fields. It also compares the actual header with the manifest's declared columns and flags mismatches or missing/unreadable headers. The screen does not read or print data values. It flags a country-of-origin/country-of-asylum pair only when both dimensions appear together; one national country dimension alone is not classified as a pair. It does not edit files, make network requests, approve datasets or publish anything.

For machine-readable output:

```bash
python scripts/inventory_local_datasets.py --json
```

To inspect a different local directory:

```bash
python scripts/inventory_local_datasets.py --root /path/to/local/snapshots
```

Exit codes: `0` means the inventory completed with no integrity failures; `1` means one or more manifests or snapshots failed integrity checks; `2` means the inventory root could not be accessed or is not a directory.

## Interpreting the report

- **Local manifests:** number of intake manifests found, not number of independent datasets.
- **Integrity-valid snapshots:** manifests whose referenced files pass the current checksum, row-count and CSV-structure checks. They remain pending human review unless separately reviewed through the documented process.
- **Invalid snapshots:** manifests with missing files, invalid metadata, checksum mismatches or structural failures.
- **Duplicate content groups:** different manifests referencing byte-identical files. These may be duplicate downloads; investigate lineage before counting them as distinct datasets.
- **Status:** the source workflow status copied from the manifest. This inventory never changes it.
- **Schema review flags:** field-name warnings that require manual review. A flagged field does not automatically prove that every row is person-level; a field with no warning does not prove that the dataset is safely aggregated. Review actual schema semantics, aggregation level and methodology before use.
- **Schema summary counters:** `schema_flagged_count` counts manifests with one or more name warnings; `schema_no_name_flags_count` counts manifests with no detected name warnings. Neither counter is an approval metric.

For the local Kaggle UNHCR snapshots, see the source-specific [UNHCR data review](UNHCR_DATA_REVIEW.md). It explains the official source terms, data dimensions and aggregate-only boundary.

## Safe review sequence

1. Run the inventory and resolve integrity failures without overwriting the original snapshot.
2. Investigate every schema-name warning. Exclude person-level, victim-level, event-level, country-pair, subnational, free-text and precise-location material from the public aggregate workflow.
3. Confirm the original publisher, exact dataset/indicator, source URL and retrieval date.
4. Review licence terms, attribution, definitions, units, country coverage and time coverage.
5. Identify modelled/estimated/observed values, revisions, missingness and methodological breaks.
6. Check duplicate lineage and overlapping estimates; do not add overlapping sources together.
7. Record a human review decision using the approved project workflow.
8. Only then consider the separate aggregate publication gate and its final review.

Raw snapshots remain local under the Git-ignored `data/external/` directory. Never commit credentials, raw third-party files or unreviewed private material.
