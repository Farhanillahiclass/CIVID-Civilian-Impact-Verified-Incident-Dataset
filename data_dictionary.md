# CIVID aggregate data dictionary

**Current contract:** one national aggregate observation per country, year and indicator.

The canonical machine-readable contracts are:
- [Aggregate snapshot row schema](schema/aggregate_snapshot_row.schema.json)
- [Local pending-review intake manifest schema](schema/aggregate_intake_manifest.schema.json)
- [Reviewed snapshot manifest schema](schema/aggregate_snapshot_manifest.schema.json)

## Source CSV columns

| Column | Meaning | Rule |
|---|---|---|
| `country_name` | Publisher's country/territory label | Required; preserve source terminology |
| `country_iso3` | Country/territory ISO3 code | Three uppercase letters |
| `year` | Reporting year | Four digits, 0001–9999 |
| `indicator_code` | Publisher's indicator identifier | Required |
| `indicator_name` | Indicator label/definition | Required |
| `value` | Reported value | Finite, non-negative number or blank |
| `unit` | Unit of measurement | Required; preserve source unit |

The exact CSV header order is:

```text
country_name,country_iso3,year,indicator_code,indicator_name,value,unit
```

## Manifest provenance

Each local snapshot manifest records the source ID, publisher, source URL, licence, definitions, coverage, reporting period, estimation flags, overlap review, human review metadata, source file, SHA-256 checksum, row count, exact columns and workflow status.

A checksum proves file identity relative to the manifest; it does not verify factual accuracy or licence authenticity. A pending-review snapshot cannot be exported.

## Public export

The export gate omits `country_name` and writes:

```text
country_iso3,year,indicator_code,indicator_name,value,unit
```

One source is exported at a time. Missing values remain blank, overlapping sources are not summed, and every generated output needs final human publication review.
