# CIVID Development Status

**Status: UNDER ACTIVE DEVELOPMENT — no finalized release is claimed.**

Last reviewed: 2026-12-30

## Current priorities

1. Continue reconciling README descriptions with actual CSV files and JSON schemas.
2. Complete header and field audits for optional tables in every phase.
3. Define dedicated schemas for canonical event, person, source, and entity tables.
4. Add isolated tests for validation and export logic, including empty/header-only CSV files.
5. Separate source-reported claims, human-reviewed records, and computed outputs.
6. Keep automated source discovery limited to a staging/review queue.
7. Make generated exports and dashboard outputs reproducible without modifying source records.
8. Review privacy, licensing, and public-release implications before publishing any sensitive material.

## Safety and data-integrity rules

- Source discovery is not verification.
- Human review is required before a candidate is promoted into a verified table.
- A successful script run does not establish that a factual claim is independently verified.
- Unknown values must remain unknown; do not silently replace them with zero.
- Aggregates may overlap. Do not add them together without a documented overlap method.
- Preserve original source records; routine jobs must not delete, rewrite, or renumber them.
- Keep personal information to the minimum necessary for the stated research purpose.
- Do not publish graphic imagery, private personal data, or operational/tactical conflict information.

## Branch and publishing rules

- Routine development belongs on a dedicated feature branch.
- Do not merge pull requests or change the default branch without explicit human authorization.
- Generated files must be reviewed before publication.
- Never automatically promote candidate factual records.
- If a change affects factual records, privacy, licensing, or public-release policy, stop and request human review.

## Latest structural audit (2026-12-29)

- Confirmed that the `events.csv` header is consistent across all four phase directories.
- Confirmed the `entities.csv` header is consistent across all four phase directories.
- Checked `events.csv`, `persons.csv`, and `sources.csv` headers in all four phase directories; the core headers are consistent.
- Confirmed `entities.csv`, `media.csv`, `news_intelligence.csv`, and `dashboard_metadata.csv` headers are consistent across all four phases.
- Found one supporting-table mismatch: Phase 2 `famous_victims.csv` includes `legacy_record_id`, which is absent from the other three phase headers. No source file was changed.
- Maintained [CSV Field Reference](CSV_FIELD_REFERENCE.md) with the four-phase header comparison and schema-alignment limitations.
- Added `schema/events_csv_row.schema.json`, a dedicated 18-column CSV-row contract that preserves blank numeric values as unknown.
- Extended `tests/test_validate_dataset.py` to check ordered event-schema/header alignment, blank-versus-zero numeric semantics, numeric input patterns, and date-shape versus calendar-date validation.
- Updated the validator so complete event, source, person, and entity core headers are checked even when a CSV contains only a header row and no data rows.
- Extended event numeric-field checks to include `arrests` and `detention` as well as fatalities, injuries, and missing.
- Added isolated unit tests for header-only, empty, and missing CSV files in `tests/test_validate_dataset.py`.
- Extracted the validator's optional foreign-key missing-reference decision into a small helper used by event, person, media, famous-victim, and news linkage checks; added synthetic tests for blank, present, missing, and whitespace-padded identifiers.
- Added `scripts/audit_structure.py`, a read-only aggregate report for missing files, CSV parse/row-width problems, header quality, and cross-phase header drift.
- Added synthetic-only tests in `tests/test_audit_structure.py` and usage/safety documentation in [STRUCTURAL_AUDIT.md](STRUCTURAL_AUDIT.md).
- The new structural-audit tests are authored but have not been executed in this environment.
- These are structural checks only. The new tests and full pipeline have not been executed in this session.

## Staging reliability improvement (2026-12-30)

- Replaced process-randomized Python `hash()` staging identifiers with deterministic SHA-256 identifiers derived from phase, source system, and source URL.
- Added in-run duplicate suppression so repeated results in one fetch do not create duplicate candidate rows.
- Changed mismatched staging-header handling to fail safely without renaming, archiving, replacing, or rewriting the existing file. Manual review/migration is required.
- Added synthetic tests for stable identifiers, identity separation, append preservation, and mismatched-header non-destructive behavior.
- Tests are authored but have not been executed in this environment. No source dataset rows were changed.

## Staging queue audit (2026-12-30)

- Added `scripts/audit_staging.py` for aggregate-only staging metadata checks, including candidate IDs, required metadata, phase, timestamp, URL, status/confidence vocabulary, and row shape.
- Added synthetic tests and usage/safety documentation. The tool is read-only and never prints candidate row values or promotes records.
- Tests are authored but have not been executed in this environment; no test pass is claimed.

## Public source catalogue (2026-12-30)

- Added `docs/SOURCE_CATALOG.md` as a research reference for HDX, ReliefWeb, UNHCR, OHCHR, ACLED, and ICRC.
- Listed metadata-only country-specific discovery leads and source-specific licensing, attribution, unit-of-observation, and overlap cautions.
- No figures or incident rows were imported. Source discovery remains staging-only and human review is required.

## Historical dashboard and coverage plan (2026-12-30)

- Rebased the read-only dashboard, its synthetic tests, and historical coverage documentation onto the current `master` tip rather than merging the stale dashboard branch.
- Dashboard output contains source-linked aggregate record counts and evidence-status filters; it excludes person-level records, precise incident locations, free-text notes, and summed casualty totals.
- Historical year coverage is a research target, not a completeness claim. Current counts must come from the latest read-only coverage audit, not copied branch snapshots.
- Contextual imagery remains empty unless licence, ethics review, non-identifiability, and non-graphic requirements are all satisfied.
- Dashboard tests are authored but have not been executed in this environment. No test pass is claimed.

## Verification status

The repository has not yet had a complete local execution and test pass confirmed in this development session. Do not describe the full pipeline or test suite as passing until the commands have actually been run and their results recorded.

## Next validation tasks

- Inventory every phase CSV header and row count without exposing personal-level details.
- Compare actual CSV headers against the corresponding JSON schemas.
- Check duplicate identifiers and foreign-key consistency using aggregate diagnostics.
- Add tests for missing files, malformed dates, duplicate keys, and broken references.
- Reconcile historical README statements and dashboard labels with current, source-supported evidence.
