# CIVID CSV Field Reference

**Status: working audit document — UNDER ACTIVE DEVELOPMENT**

This document records the CSV headers checked during the repository audit. It describes table structure only; it does not verify the factual accuracy of any row.

## Phase table layout

The repository currently organizes phase data under:

- `data/phase1_palestine/`
- `data/phase2_sudan/`
- `data/phase3_iran/`
- `data/phase4_additional/`

The four phase directories contain the core files `events.csv`, `persons.csv`, and `sources.csv`. They also contain supporting tables such as `entities.csv`, `media.csv`, `famous_victims.csv`, `news_intelligence.csv`, and `dashboard_metadata.csv`. Phase 2 additionally contains `phase2_new_events.csv` and `phase2_new_sources.csv`; these are not assumed to be canonical tables until their import/review workflow is documented.

## Audited core headers

### `events.csv`

The first-line header was checked in all four phase directories and was consistent:

```text
record_id,legacy_record_id,phase,country,conflict_name,event_id,event_date,location,location_type,source_id,fatalities,injuries,missing,arrests,detention,verification_status,confidence_level,notes
```

Field groups:

- Identity/linkage: `record_id`, `legacy_record_id`, `phase`, `event_id`
- Context: `country`, `conflict_name`, `event_date`, `location`, `location_type`
- Provenance: `source_id`
- Reported impact fields: `fatalities`, `injuries`, `missing`, `arrests`, `detention`
- Evidence qualification: `verification_status`, `confidence_level`, `notes`

Counts are source-reported values, not automatically deduplicated totals. Blank values must not be interpreted as zero. A row-level event record and a cumulative/reporting-period aggregate may overlap.

### `sources.csv`

Header checked in all four phase directories:

```text
source_id,source_name,source_url,source_type,source_date,citation_text,reliability_score
```

This table is the source catalogue referenced by `source_id`. Keep the original publisher and URL intact. A reliability score is a project assessment and must not be presented as the publisher's own rating.

### `persons.csv`

Header checked in all four phase directories:

```text
record_id,legacy_record_id,event_id,victim_name,victim_alias,victim_age,victim_age_group,victim_gender,victim_role,occupation,doctor_flag,nurse_flag,medic_flag,teacher_flag,journalist_flag,student_flag,child_flag,adult_flag,civilian_flag,combatant_flag,leader_flag,commander_flag,organization_affiliation,arrests,detention,image_available,image_url,image_source,image_license,image_caption,media_warning,verification_status,notes,is_famous,fame_reason,summary_brief,death_context,verified_by,news_headline,news_summary,news_source_url,news_date,news_category
```

This table contains person-level and potentially identifying fields. Treat it as sensitive research data: do not reproduce names, ages, images, affiliations, or individual case details in public summaries unless a documented purpose, source basis, privacy review, and publication decision support doing so. The existence of a field does not mean it should be populated or publicly exported.

### `entities.csv`

Header checked in all four phase directories:

```text
entity_id,phase,entity_name,entity_type,aka,role_category,country,organization_type,related_event_id,source_id,verification_status,confidence_level,notes
```

Entity records require their own scope and publication review. Do not infer that an entity is responsible for an event merely because it is linked in a row; preserve the source's exact attribution and qualification.

## Schema alignment findings

The repository contains legacy JSON schemas and dedicated raw-CSV row contracts. `schema/events_csv_row.schema.json` and `schema/sources_csv_row.schema.json` describe the canonical event and source CSV rows.

- `sources.csv` now has a dedicated seven-column raw-row contract in `schema/sources_csv_row.schema.json`; the reliability score remains a project assessment, not a publisher rating.
- `events.csv` has event-specific columns such as `fatalities`, `injuries`, `missing`, `arrests`, and `detention`. Its 18-column raw CSV contract is now represented by `schema/events_csv_row.schema.json`; CSV values remain strings, and blank numeric fields mean unknown rather than zero.
- `persons.csv` has person-level columns and flags.
- `civid_schema.json` currently combines event-level and person-level properties, including fields not present in the raw `events.csv` header. It should not be treated as an exact validator for the raw event CSV until a dedicated event schema is defined and tested.
- The validator checks the complete observed event, source, person, and entity headers, including header-only files. These checks are structural only and do not establish complete JSON-schema compliance.
- Additional phase-specific tables need their headers and relationships audited before the data dictionary can be considered complete.

## Evidence and null semantics

- `verified`, `estimated`, `unverified`, and `disputed` are distinct evidence states; do not collapse them into one category.
- `confidence_level` is a separate assessment from verification status.
- Empty or unknown values remain unknown. Do not convert blanks to numeric zero.
- Derived totals must state their inclusion rules, time scope, overlap handling, and whether they include estimated or disputed records.
- Automated validation checks structure and consistency; it does not independently verify a factual claim.

## Audit limitations

This is a header-level audit, not a full row-level or source-level audit. It does not certify the values, citations, links, licensing, privacy status, or cross-table integrity of any record. The person-level table review is intentionally limited to schema structure; individual personal details are not reproduced here.

**Next work:** define dedicated schemas for the remaining canonical tables; reconcile the Phase 2 `famous_victims.csv` header difference; audit the Phase 2 sidecar import files; and add tests for duplicate keys, invalid dates, and broken references.


## Supporting-table header comparison

The following supporting-table headers were inspected in all four phase directories:

- `entities.csv` now has a dedicated 13-column raw-row contract in `schema/entities_csv_row.schema.json`. Entity/event linkage does not itself imply responsibility or attribution.
- `entities.csv`: consistent across all four phases.
- `media.csv`: consistent across all four phases.
- `news_intelligence.csv`: consistent across all four phases.
- `dashboard_metadata.csv`: consistent across all four phases.
- `famous_victims.csv`: **not fully consistent**. Phase 2 includes `legacy_record_id` immediately after `famous_id`; the other three phase headers do not include that column. This requires a documented migration/compatibility decision before changing source files.

The Phase 2 sidecar files `phase2_new_events.csv` and `phase2_new_sources.csv` remain outside this canonical-table header comparison.

## Phase 2 sidecar import files — pending review

The Phase 2 directory also contains `phase2_new_events.csv` and `phase2_new_sources.csv`. These are staging/import candidates, not canonical phase tables.

- `phase2_new_events.csv` has a 15-column header that differs from the canonical 18-column `events.csv` contract. In particular, it does not include the canonical `legacy_record_id`, `arrests`, and `detention` columns.
- `phase2_new_sources.csv` uses the same seven-column header as the canonical `sources.csv` table.
- Header compatibility does not establish row validity, source accuracy, deduplication, or approval for import.
- Numeric values in staging rows must be reviewed against their cited source. Do not assume a reported zero and an unavailable value are interchangeable.
- No sidecar rows were imported, edited, promoted, or counted as verified during this structural review.

A human-reviewed import specification is required before these sidecar files can be merged into canonical tables.
