# CIVID Development Status

**Status: UNDER ACTIVE DEVELOPMENT — no verified public data release is claimed.**  
**Last reviewed:** 2026-12-30  
**Current baseline:** `master` after PR #66 merge (`7645f9cafa17f34d8dc89fd2a88b1b82b67b8c20`)

## Current public scope

CIVID is a reproducible humanitarian research project limited to national country/year and country/indicator/period aggregate research, source-catalogue metadata, provenance controls and human-reviewed aggregate exports. Event-level, person-level, victim-level, imagery, precise incident locations, social-media intelligence and operational/tactical material are outside the public product scope.

The current public tree contains aggregate intake and review tooling, schemas, source registry, documentation, synthetic tests and a generated source-coverage dashboard. Obsolete detailed-data scripts, adapters, schemas, configurations, tests and documentation were retired in PR #57. Third-party raw aggregate snapshots remain local and Git-ignored. Historical Git commits were not rewritten.

## Implemented capabilities

- Aggregate-only source registry and searchable source-coverage dashboard.
- 119 UN SDG indicator-family discovery leads plus 34 other source records; these are catalogue records, not downloaded datasets.
- Registry contracts for required metadata, discovery-only status, indicator-family identifiers and alias/provenance consistency.
- Local-only aggregate acquisition with source-specific manifests and checksums.
- World Bank WDI aggregate intake with response and metadata validation.
- Bounded HTTPS retries for transient failures, with permanent failures and malformed responses handled without unsafe retry loops.
- Intake-manifest auditing for path containment, checksum, row count and CSV structure.
- Non-destructive manifest column repair tooling.
- Synthetic unit tests for registry, validation, intake, retry, dashboard and export-safety behaviour.
- Fail-closed legacy export entry point.
- Separate aggregate-only export gate requiring explicit approval and human-review metadata.
- Aggregate row, local intake manifest and approved publication manifest JSON Schemas.
- No-overwrite local acquisition and export writers.
- Atomic aggregate CSV and provenance-sidecar publication with rollback on sidecar failure.
- Dashboard regression test comparing committed HTML with the registry renderer.
- Setup and operations guidance in [OPERATIONS_AND_TROUBLESHOOTING.md](OPERATIONS_AND_TROUBLESHOOTING.md).
- ISO 3166 alpha-3 country/territory validation at World Bank acquisition and aggregate publication boundaries, including explicit `XKX` compatibility support and rejection of regional aggregates.
- Initial repository audit and cleanup history in [REPOSITORY_AUDIT_2026-12-30.md](REPOSITORY_AUDIT_2026-12-30.md).

## Aggregate publication contract

A publishable snapshot must have:
- A single source and a local manifest within the configured intake root.
- Publisher, absolute HTTP(S) source URL, licence, definitions, coverage, reporting period, estimation flags and overlap review.
- Human-review metadata: reviewer, ISO review date/datetime and approval reference.
- Exact approved CSV columns, matching checksum and row count.
- Valid country ISO3, year and indicator fields, with duplicate country/year/indicator observations rejected.
- A final human publication review after export.

The export gate writes only allowlisted aggregate columns. Blank values remain blank. It does not combine sources or read legacy phase tables. Manifest approval is a process control, not evidence that a source is accurate or that an approval is genuine.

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
- PR #57 retired the obsolete detailed-data implementation and merged after its GitHub Actions test workflow succeeded.
- PR #59 expanded the registry and dashboard; its pull-request and master push workflows passed.
- PR #60 added bounded HTTPS retry handling; its pull-request workflow passed 92 unit tests, Python compilation, Ruff checks and dashboard reproducibility.
- PR #61 corrected the SDG indicator-family code field.
- PR #63 strengthened registry provenance and intake retry tests; its pull-request workflow passed 97 unit tests, Python compilation, Ruff checks and dashboard reproducibility. The subsequent master push workflow also passed.
- PR #64 modernized CI to Node 24-compatible `actions/checkout@v7` and `actions/setup-python@v7`, disabled persisted checkout credentials and added the operations guide; PR workflow run #128 and master push run #129 passed.
- PR #66 added ISO 3166 country-code validation, dependency wiring, direct CLI smoke tests and regional-code rejection; PR workflow run #135 passed 105 unit tests, compilation, direct CLI checks, Ruff and dashboard reproducibility.

## Remaining engineering milestones

1. [IN PROGRESS] Complete the remaining file-by-file review of retained acquisition, audit, repair, export and dashboard scripts.
2. [IN PROGRESS] Finish cross-checking JSON Schemas and runtime validators for compatible malformed-input and boundary contracts.
3. [DONE] Align core, Conda and optional intake dependencies; clean installation and all CLI smoke checks passed in CI.
4. [DONE] Reconcile README, source catalogue, SDG index, dashboard, operations guide and development status for the current 153-record catalogue.
5. [DONE for current identified gaps] Add registry, retry, ISO country-code and CLI-entry-point regression tests; 105 tests passed in PR workflow #135.
6. [IN PROGRESS] Confirm the post-PR-66 master workflow and run the full suite again on the final candidate.
7. Keep the project in research-software status until real source-level reviews and publication approvals exist; do not manufacture approved datasets to demonstrate the pipeline.

## Release criteria

A release is not ready until:
- The current public tree contains no legacy detailed data or generated artifacts.
- All supported scripts have clear scope, input/output contracts and safe failure behaviour.
- The aggregate export gate and failure paths are covered by synthetic tests.
- Registry, schemas, docs and dashboard descriptions agree.
- Setup and dependency instructions work from a clean environment.
- The complete CI suite passes on the exact release candidate commit.
- Every published aggregate has a reviewed source, licence, provenance manifest and final human publication approval.
- No unreviewed third-party snapshot or private local data is included in the public repository.
