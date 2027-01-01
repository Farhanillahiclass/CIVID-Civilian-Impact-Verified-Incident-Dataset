# World Bank multi-region country-year intake

This optional adapter retrieves selected World Development Indicators through the official World Bank API. It provides comparable national country-year context across regions; it is not a complete civilian-impact dataset.

## Request and pagination limits

The API client retries transient failures and rejects oversized responses.

Pagination is bounded to 20 pages at the configured 20,000-row page size, with an independent 400,000-row ceiling. Unexpected or excessive page metadata fails closed before additional requests; fetched rows are checked against the ceiling as pages are accumulated.

## Included indicators

| Code | Measure | Unit | Coverage note |
|---|---|---|---|
| SP.POP.TOTL | Total population | persons | Indicator-specific coverage |
| SP.DYN.LE00.IN | Life expectancy at birth | years | Indicator-specific coverage |
| SH.DYN.MORT | Under-five mortality | deaths per 1,000 live births | Indicator-specific coverage |
| SM.POP.FDIP | Forcibly displaced people | persons | Annual observations begin in 2010; metadata currently lists 2010–2025 |

### Displacement indicator definition

The World Bank defines SM.POP.FDIP as a combined measure covering refugees and refugee-like populations under UNHCR, refugees under UNRWA, asylum-seekers, other people needing international protection, and internally displaced people. Its methodology attempts to account for overlaps. It is a stock measure, generally at year-end, not a count of incidents or civilian deaths. The World Bank notes comparability limitations across categories and reporting methods.

Official metadata: https://databank.worldbank.org/metadataglossary/world-development-indicators/series/SM.POP.FDIP

### Retired/unavailable indicator attempt

The earlier candidate SM.POP.REFG (refugee population by country or territory of asylum) was tested against the World Bank API on 2026-12-30. The API returned: "The indicator was not found. It may have been deleted or archived." It is therefore not included in the active downloader list. This records an API retrieval result; it does not assert that all historical metadata or archived records have disappeared.

## Run locally

From the CIVID repository root:

```bash
python scripts/acquire_world_bank_wdi.py --indicator SM.POP.FDIP  # dry-run; no download
```

The command is dry-run by default and requires an explicit indicator. It performs no network request until `--execute` is supplied. Bulk indicator downloads are intentionally unsupported.

One indicator only (dry-run):

```bash
python scripts/acquire_world_bank_wdi.py --indicator SM.POP.FDIP
```

Execute the reviewed request:

```bash
python scripts/acquire_world_bank_wdi.py --indicator SM.POP.FDIP --execute
```

Choose a narrower period:

```bash
python scripts/acquire_world_bank_wdi.py --start-year 2010 --end-year 2025 --indicator SM.POP.FDIP --execute
```

The default request range is 1900–2026, but this does not imply observations exist for every year. For SM.POP.FDIP, the published reference period is 2010–2025. Network requests use HTTPS, a 60-second timeout and up to three attempts for transient network errors and retryable HTTP responses (408, 425, 429 and 5xx). Permanent HTTP errors fail immediately; TLS verification is never disabled.

## Storage and review

CSV snapshots and SHA-256 manifests are written to `data/external/world_bank_wdi/`. The `data/external/` directory is Git-ignored; third-party data is not uploaded to this repository.

Every manifest is marked `local_snapshot_pending_human_review`. Before analysis, check indicator definitions, source metadata, country/territory coverage, revisions, missingness and reuse terms. Regional and income-group aggregates are excluded. Current and historic ISO 3166 alpha-3 country/territory codes are validated with `pycountry`, with an explicit `XKX` compatibility exception; three-letter region codes such as `HIC` and `WLD` are rejected. Country/territory boundaries and historical naming still require source-level review.

These are contextual development, health and displacement indicators, not direct measures of civilian harm. Do not combine population, health, displacement, conflict and disaster indicators into one score or total. Do not treat missing values as zero or assume overlapping source estimates are independent.

## Verification

Run:

```bash
python -m unittest tests.test_world_bank_intake -v
```

The tests use synthetic API responses and do not download external data. They cover pagination, aggregate-row filtering, malformed responses, transient retry behavior and permanent HTTP failures.
