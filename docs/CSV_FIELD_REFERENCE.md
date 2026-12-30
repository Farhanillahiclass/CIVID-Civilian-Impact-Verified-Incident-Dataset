# CIVID aggregate CSV field reference

**Status:** current public data contract.

The current public intake contract is a single-source national aggregate snapshot. Earlier phase-table and detailed-record layouts are retired and are not part of the active public workflow.

## Accepted source columns

The source CSV header must match this exact ordered list:

```text
country_name,country_iso3,year,indicator_code,indicator_name,value,unit
```

| Field | Meaning | Validation |
|---|---|---|
| `country_name` | Publisher's country/territory label | Required, non-empty; preserve publisher terminology |
| `country_iso3` | ISO3 country/territory code | Three uppercase letters |
| `year` | Reporting year | Four digits, year 0001–9999 |
| `indicator_code` | Publisher or source indicator identifier | Required, non-empty |
| `indicator_name` | Human-readable indicator definition | Required, non-empty |
| `value` | Reported aggregate value | Numeric and finite when present; blank remains missing |
| `unit` | Publisher's unit of measurement | Required, non-empty |

The manifest must declare the same ordered column list and an exact row count and SHA-256 checksum. Duplicate country/year/indicator keys are rejected.

## Public export columns

The export gate omits `country_name` and writes only:

```text
country_iso3,year,indicator_code,indicator_name,value,unit
```

One reviewed source is exported at a time. Sources are not merged and missing values are not converted to zero. Output files and their provenance sidecars are created without overwriting existing files.

See [aggregate export gate](AGGREGATE_EXPORT_GATE.md) for manifest requirements and validation behavior.
