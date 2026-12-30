# CIVID aggregate normalization rules

Normalization improves machine consistency without changing the meaning of a publisher's indicator.

## General

- Use UTF-8 CSV files and preserve the exact approved header order.
- Trim leading and trailing whitespace from field values.
- Preserve the publisher's country/territory name and definitions.
- Keep missing values blank; never convert missing to zero.
- Preserve original units and reporting periods.
- Do not combine sources or silently harmonize incompatible definitions.
- Keep source snapshots local and Git-ignored.

## Aggregate field rules

| Field | Rule |
|---|---|
| `country_name` | Preserve publisher terminology; non-empty |
| `country_iso3` | Three uppercase letters |
| `year` | Four-digit year, 0001–9999 |
| `indicator_code` | Preserve source identifier |
| `indicator_name` | Preserve source definition/label |
| `value` | Finite, non-negative number when present; blank remains missing |
| `unit` | Preserve the publisher's unit |

The source CSV header must be exactly:

```text
country_name,country_iso3,year,indicator_code,indicator_name,value,unit
```

## What normalization must not do

- Do not infer or overwrite a country/territory definition.
- Do not convert estimates into observed values.
- Do not fill missing years by interpolation unless a separate reviewed methodology explicitly permits it.
- Do not convert currencies, population units or rates without retaining the original and documenting the conversion.
- Do not infer religious, ethnic or political categories from population identity.
- Do not add incident, person, victim, social-media or precise-location fields.
