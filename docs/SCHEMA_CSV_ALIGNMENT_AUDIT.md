# Schema and CSV Alignment Audit

**Audit date:** 2026-12-29  
**Branch:** `automation/readme-development-status`  
**Scope:** schema-definition review plus header-level inspection of the core and supporting CSV tables in all four phase directories. This is not a row-level factual review.

## Findings

### 1. The legacy combined schema is not a table-specific contract

`schema/civid_schema.json` combines event-level fields, source metadata, person-level attributes, and media-related fields in one object. It should not be treated as the authoritative schema for any single CSV table.

The schema also declares `additionalProperties: false`, so using it directly against the actual event or person table would reject legitimate table columns that are not included in the combined definition.

**Recommendation:** retain it as a legacy/combined record description until a migration decision is made. Do not silently reinterpret or overwrite existing data based on it.

### 2. Event table contract is incomplete

The inspected Phase 1–4 `events.csv` files share this 18-column header:

```text
record_id,legacy_record_id,phase,country,conflict_name,event_id,event_date,location,location_type,source_id,fatalities,injuries,missing,arrests,detention,verification_status,confidence_level,notes
```

The legacy combined schema does not represent this event-table header as a complete dedicated contract. A dedicated CSV-row schema now records the observed columns and preserves CSV values as strings. Numeric fields allow blank strings for unknown values; blank must not be converted to zero. The validator's event required-header list has been aligned with the observed 18 columns. Header checks now run for header-only files as well as tables containing data rows.

### 3. Person schema and person CSV require a dedicated reconciliation

The inspected Phase 1–4 `persons.csv` files share the same 43-column header. The current `persons_schema.json` does not describe every observed CSV column (including the full set of role flags and some retained legacy/news fields). Because it rejects additional properties, it is not safe to assume every current row conforms to it.

Person-level fields can contain sensitive information. Schema work should focus on minimizing unnecessary exposure, preserving source-backed nulls, and documenting access/publication review. This audit intentionally does not reproduce person-level records.

### 4. Supporting table headers are consistent across inspected phases

The inspected Phase 1–4 headers for `sources.csv`, `entities.csv`, `media.csv`, `news_intelligence.csv`, `dashboard_metadata.csv`, and `famous_victims.csv` match each other.

This establishes header consistency across the four inspected phase directories only. It does not establish row validity, factual accuracy, licensing compliance, or completeness.

### 5. CSV null and JSON null need an explicit mapping rule

CSV files represent missing values as empty fields, while JSON Schema uses explicit `null` values. A future CSV-to-JSON validation adapter must define whether blank strings map to null, remain empty strings, or are invalid for each field. It must never convert unknown numeric values to zero.

## Safe next steps

1. Reconcile the person schema with the person CSV contract under privacy review; do not broaden public exposure of person-level fields.
2. Extend table-specific structural header checks to supporting tables where useful.
3. Add a validator report that distinguishes structural checks from factual verification.
4. Define and test a documented CSV-to-JSON mapping policy before validating converted records.

## Verification limits

- Header inspection completed for Phase 1, Phase 2, Phase 3, and Phase 4 CSV tables.
- No source CSV rows were modified.
- No factual records were reviewed or promoted.
- Synthetic tests were added for event-header behavior; they were not executed in this environment.


## Event CSV contract added

`schema/events_csv_row.schema.json` defines the observed event-table columns as CSV strings, rather than pretending the raw CSV already contains JSON numbers or null values. Empty numeric fields remain empty/unknown. The schema is structural only and does not establish whether a reported value is accurate or independently verified.

`tests/test_event_header_contract.py` uses temporary synthetic files to cover header-only tables, incomplete headers, empty files, and missing files. The validator now checks the full observed event header even when the CSV has no data rows. These tests still need to be run locally.
