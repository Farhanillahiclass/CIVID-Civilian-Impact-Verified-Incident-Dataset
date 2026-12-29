# CIVID Data Dictionary (Working Draft)

**Status:** Working draft — confirm field meaning against source documentation before treating this as a stable schema.

CIVID stores several kinds of records. They are related, but they are not interchangeable. In particular, an event row, a person row, a news metric, and an entity row must not be counted as if they represented the same unit.

## Phase-level tables

| File | Purpose | Primary identifier | Important relationships |
|---|---|---|---|
| `events.csv` | Reported event or civilian-impact record | `event_id` (unique within a phase) | `source_id` links to that phase's `sources.csv` |
| `persons.csv` | Person-level records when supported by a source | `record_id` | `event_id` links to an event |
| `sources.csv` | Source registry and citation/provenance information | `source_id` | Referenced by event and related records |
| `entities.csv` | Organizations, facilities, and other named entities | `entity_id` | May link to `event_id` and `source_id` |
| `media.csv` | Media metadata and ethics-review fields | `media_id` | May link to an event, person, and source |
| `news_intelligence.csv` | Source-linked metrics and news summaries | `news_id` | Includes source and citation fields |
| `famous_victims.csv` | Special-purpose notable-person records | `famous_id` | Links to event/person/source records; requires heightened review |
| `dashboard_metadata.csv` | Dashboard configuration key/value records | `meta_key` | Describes display settings, not incident facts |

## Common field groups

### Identifiers and relationships

- `record_id`, `event_id`, `source_id`, `entity_id`, `media_id`, `news_id`, and `famous_id` identify different record types. Never substitute one for another.
- `legacy_record_id` preserves a previous identifier when a record is renumbered.
- `phase` identifies the dataset phase. Event IDs may be phase-local; use a composite key such as `phase/event_id` when combining phases.
- `related_event_id`, `person_record_id`, and `source_id` are relationship fields and should be checked as foreign keys where applicable.

### Event and impact description

- `country`, `conflict_name`, `event_date`, `location`, and `location_type` describe the reported context.
- `fatalities`, `injuries`, and `missing` are source-reported numeric fields when supplied. A blank value means unknown/not supplied, not zero.
- `arrests` and `detention` are not automatically civilian-impact measures and need clear scope and careful interpretation.
- `notes` contains record-specific context; it should not replace a structured source citation.

### Verification and confidence

- `verification_status` records the dataset's status label (for example: `verified`, `estimated`, `unverified`, or `disputed`).
- `confidence_level` records a confidence category (for example: `high`, `medium`, or `low`).
- `verified_by` identifies the reviewer/process recorded by the dataset. It must not be used to imply independent verification if the action was only automated aggregation.
- `source_name`, `source_url`, `source_date`, `citation_text`, and `reliability_score` support provenance. A reliable publisher does not guarantee that every claim is independently confirmed.

### Person and sensitive information

The person table contains identity, age, role, occupation, affiliation, flags, and sometimes image-related fields. These fields require special care:
- Include identifiable personal information only when necessary, source-supported, and ethically justified.
- Do not infer age, role, civilian status, or other attributes from names or images.
- Distinguish civilian, combatant, and unknown/unclear classifications; do not force an unsupported classification.
- Image URLs, licenses, captions, and ethics-review statuses are separate fields. A public URL alone is not permission to reuse an image.
- Consider whether the person-level table is necessary for a specific humanitarian research question before expanding it.

### Media and image metadata

- `image_url`, `image_source`, `image_license`, and `image_caption` describe image provenance and context.
- `media_warning`, `contains_identifiable_person`, and `ethics_review_status` are safeguards, not decorative metadata.
- Do not publish graphic imagery or identifiable victim imagery as a default dashboard feature.

### News metrics and aggregates

- `metric`, `value`, `unit`, and `event_or_person_scope` describe a reported metric.
- `news_source_url`, `source_id`, `citation_text`, `news_date`, and `verification_status` preserve provenance and review status.
- Aggregate reports may overlap in time, geography, or population. Do not sum them unless overlap and methodology have been checked.
- A calculated sum is a derived statistic, not a new independently verified fact.

## Required interpretation rules

1. Blank is not zero.
2. Source-reported is not the same as independently verified.
3. Automated validation checks structure; it does not verify factual accuracy.
4. Human review is required before promotion from staging.
5. Keep event-level, person-level, entity-level, and aggregate records distinct.
6. Preserve the original source URL and citation context.
7. Do not publish a total unless its population, time period, unit, and overlap rules are clear.

## Follow-up work

This draft documents table purposes and common fields. A later revision should list every exact column, type, allowed values, nullability, and foreign-key rule from the live CSV headers and JSON schemas. That work must be completed before calling the data model stable.
