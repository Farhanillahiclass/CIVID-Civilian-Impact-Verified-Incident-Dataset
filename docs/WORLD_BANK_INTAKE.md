# World Bank multi-region country-year intake

This optional adapter retrieves selected World Development Indicators through the official World Bank API. It is intended to provide comparable country/economy-year context across multiple regions, not a complete civilian-impact dataset.

## Included indicators

| Code | Measure | Unit |
|---|---|---|
| SP.POP.TOTL | Total population | persons |
| SP.DYN.LE00.IN | Life expectancy at birth | years |
| SH.DYN.MORT | Under-five mortality | deaths per 1,000 live births |
| SM.POP.REFG | Refugee population by country or territory of asylum | persons |

Indicator availability and year coverage differ. The requested range defaults to 1900–2026, but this does not mean the API has observations for every year. Blank values stay blank.

## Run locally

From the CIVID repository root:

```bash
python scripts/acquire_world_bank_wdi.py
```

One indicator only:

```bash
python scripts/acquire_world_bank_wdi.py --indicator SP.POP.TOTL
```

Choose a narrower period:

```bash
python scripts/acquire_world_bank_wdi.py --start-year 1960 --end-year 2025
```

## Storage and review

CSV snapshots and SHA-256 manifests are written to `data/external/world_bank_wdi/`. The `data/external/` directory is Git-ignored; third-party data is not uploaded to this repository.

Every manifest is marked `local_snapshot_pending_human_review`. Before analysis, check the World Bank indicator definition, source metadata, country/economy coverage, revisions, missingness and reuse terms. The adapter excludes World Bank regional and income-group aggregates, but country/economy boundaries and historical names still require review.

These are contextual development and health indicators, not direct measures of civilian harm. Refugee population is a separate displacement indicator. Do not combine population, health, displacement, conflict and disaster indicators into one score or total. Community mirrors of World Bank data are not independent corroboration.

## Verification

Run:

```bash
python -m unittest tests.test_world_bank_intake -v
```

The tests use synthetic API responses and do not download external data.
