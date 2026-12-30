# CIVID Development Status

**Status: UNDER ACTIVE DEVELOPMENT — no verified public data release is claimed.**  
**Last reviewed:** 2026-12-30

## Current public scope

CIVID is a reproducible humanitarian research project limited to national country/year and country/indicator/period aggregate research, source-catalogue metadata, provenance controls and human-reviewed aggregate exports. Event-level, person-level, victim-level, imagery, precise incident locations, social-media intelligence and operational/tactical material are outside the public product scope.

The public tree cleanup was merged in PR #57. It removed obsolete detailed-data scripts, adapters, schemas, configurations, tests and documentation without rewriting Git history. Third-party raw aggregate snapshots remain local and Git-ignored.

## Implemented capabilities

- Aggregate-only source registry and searchable source-coverage dashboard.
- 119 UN SDG indicator-family discovery leads plus 34 other source records; these are catalogue records, not downloaded datasets.
- Local-only aggregate acquisition with source-specific manifests and checksums.
- World Bank WDI aggregate intake with response and metadata validation.
- Intake-manifest auditing for path containment, checksum, row count and CSV structure.
- Non-destructive manifest column repair tooling.
- Synthetic unit tests for validation, intake, registry contracts and export safety.
- Fail-closed legacy export entry point.
- Separate aggregate-only export gate requiring explicit approval and human-review metadata.
- Aggregate row, local intake manifest and approved publication manifest JSON Schemas.
- No-overwrite local acquisition writers.
- Dashboard regression test comparing committed HTML with the registry renderer.
- Repository audit recorded in [REPOSITORY_AUDIT_2026-12-30.md](REPOSITORY_AUDIT_2026-12-30.md).

## Aggregate publication contract

A publishable snapshot must have:
- A single source and a local manifest within the configured intake root.
- Publisher, source URL, licence, definitions, coverage, reporting period, estimation flags and overlap review.
- Human-review metadata: reviewer, review date and approval reference.
- Exact approved CSV columns, matching checksum and row count.
- Valid country ISO3, year and indicator fields, with duplicate country/year/indicator observations rejected.

The export gate writes only allowlisted aggregate columns. Blank values remain blank. It does not combine sources or read legacy phase tables. Manifest approval is a process control, not evidence that a source is accurate or that an approval is genuine. Every generated output requires final publication review.

## Data integrity and ethics

- Source discovery is not verification.
- Do not treat catalogue entries as acquired datasets.
- Do not convert unknown or missing values to zero.
- Do not sum overlapping estimates without a documented method.
- Preserve publisher definitions, units, coverage and reporting periods.
- Check licensing and attribution before reuse.
- Do not commit third-party raw snapshots.
- Do not publish event/person/victim-level records, personal imagery, precise incident locations, social-media intelligence, graphic imagery or operational/tactical details.
- Do not infer religious classifications from the identity or religion of affected populations or parties.

## Verification history

- PR #51 disabled the legacy detailed export builder.
- PR #52 added the aggregate-only export gate and synthetic tests.
- PR #53 removed an initial set of legacy public artifacts.
- PR #54 was followed by a live-tree audit that detected legacy paths reintroduced from an earlier branch.
- PR #57 retired the obsolete detailed-data implementation and merged after its GitHub Actions test workflow succeeded.
- PR #58 added Python compilation and Ruff checks; its full unit-test, lint and dashboard reproducibility checks passed on the expanded registry.
- The subsequent master workflow run also passed after PR #58 merged.

## Remaining milestones

1. [DONE] Expand the source registry to 153 aggregate discovery entries, including 119 UN SDG series with unique indicator codes.
2. [DONE] Enforce registry metadata, aggregate units, indicator-family codes and alias uniqueness through synthetic tests.
3. [IN PROGRESS] Add bounded retries and structured logging to transient World Bank API failures.
4. [DONE] Enforce atomic no-overwrite local acquisition and aggregate export publication.
5. [DONE] Reconcile registry, schemas, documentation and the generated dashboard; CI verifies dashboard reproducibility.
6. [DONE] Complete core setup instructions, optional intake dependencies and Python developer tooling.
7. [IN PROGRESS] Run the complete unit, compile, Ruff and dashboard checks on the current retry/registry-quality candidate.

## Release criteria

A release is not ready until:
- The current public tree contains no legacy detailed data or generated artifacts.
- The aggregate export gate and failure paths are covered by synthetic tests.
- All supported scripts have clear scope, input/output contracts and safe failure behavior.
- Registry, schemas, docs and dashboard descriptions agree.
- The complete CI suite passes on the exact release candidate commit.
- Every published aggregate has a reviewed source, licence, provenance manifest and final human publication approval.
