# Schema and CSV Alignment Audit

**Audit date:** 2026-12-29  
**Branch:** `automation/readme-development-status`  
**Scope:** schema-definition review plus header-level inspection of Phase 1 and Phase 2 CSV tables. This is not a row-level factual review.

## Findings

### 1. The legacy combined schema is not a table-specific contract

`schema/civid_schema.json` combines event-level fields, source metadata, person-level attributes, and media-related fields in one object. It should not be treated as the authoritative schema for any single CSV table.

The schema also declares `additionalProperties: false`, so using it directly against the actual event or person table would reject legitimate table columns that are not included in the combined definition.

**Recommendation:** retain it as a legacy/combined record description until a migration decision is made. Do not silently reinterpret or overwrite existing data based on it.

### 2. Event table contract is incomplete

The inspected Phase 1 and Phase 2 `events.csv` files share this header:

```text
record_id,legacy_record_id,phase,country,conflict_name,event_id,event_date,location,location_type,source_id,fatalities,injuries,missing,arrests,detention,verification_status,confidence_level,notes
```

The current combined schema does not represent this event-table header as a complete dedicated contract. The existing validator's event required-header list also needs alignment with the full observed header, including `legacy_record_id`, `arrests`, `detention`, and `confidence_level`.

### 3. Person schema and person CSV require a dedicated reconciliation

The inspected Phase 1 and Phase 2 `persons.csv` files share a 43-column header. The current `persons_schema.json` does not describe every observed CSV column (including the full set of role flags and some retained legacy/news fields). Because it rejects additional properties, it is not safe to assume every current row conforms to it.

Person-level fields can contain sensitive information. Schema work should focus on minimizing unnecessary exposure, preserving source-backed nulls, and documenting access/publication review. This audit intentionally does not reproduce person-level records.

### 4. Supporting table headers are consistent across inspected phases

The inspected Phase 1 and Phase 2 headers for `sources.csv`, `entities.csv`, `media.csv`, `news_intelligence.csv`, `dashboard_metadata.csv`, and `famous_victims.csv` match each other.

This establishes header consistency only for the two inspected phases. It does not establish row validity, factual accuracy, licensing compliance, or completeness.

### 5. CSV null and JSON null need an explicit mapping rule

CSV files represent missing values as empty fields, while JSON Schema uses explicit `null` values. A future CSV-to-JSON validation adapter must define whether blank strings map to null, remain empty strings, or are invalid for each field. It must never convert unknown numeric values to zero.

## Safe next steps

1. Define a dedicated event schema from the observed event header and reviewed field semantics.
2. Reconcile the person schema with the person CSV contract under privacy review; do not broaden public exposure of person-level fields.
3. Add schema/CSV contract tests using header-only fixtures and synthetic records, not real victim rows.
4. Add a validator report that distinguishes structural checks from factual verification.
5. Re-inspect all remaining phases before claiming repository-wide schema/header consistency.

## Verification limits

- Header inspection completed for Phase 1 and Phase 2 only.
- No source CSV rows were modified.
- No factual records were reviewed or promoted.
- No local test suite was executed in this environment.
