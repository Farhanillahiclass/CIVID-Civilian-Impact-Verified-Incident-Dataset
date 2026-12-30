# CIVID Development Status

**Status: UNDER ACTIVE DEVELOPMENT — no verified public data release is claimed.**  
**Last reviewed:** 2026-12-30  
**Current baseline:** `master` after PR #65 merge (`c9bc952cfb3b433a24bd518ab130d7d887afb9d6`)

## Current public scope

CIVID is a reproducible humanitarian research project limited to national country/year and country/indicator/period aggregate research, source-catalogue metadata, provenance controls and human-reviewed aggregate exports. Event-level, person-level, victim-level, imagery, precise incident locations, social-media intelligence and operational/tactical material are outside the public product scope.

The current public tree contains aggregate intake and review tooling, schemas, source registry, documentation, synthetic tests and a generated source-coverage dashboard. Obsolete detailed-data scripts, adapters, schemas, configurations, tests and documentation were retired in PR #57. Third-party raw aggregate snapshots remain local and Git-ignored. Historical Git commits were not rewritten.

## Implemented capabilities

- Aggregate-only source registry and searchable source-coverage dashboard.
- 153 catalogue records across 67 research domains: 119 UN SDG indicator-family discovery leads plus 34 other source records; these are catalogue records, not downloaded datasets.
- Domain-organized 153-record navigation index at [DATASET_CATALOG_INDEX.md](DATASET_CATALOG_INDEX.md), with a contract test ensuring every registry title appears.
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
- Bounded response reads before buffering: 512 MiB for selected public-source adapters and 16 MiB for World Bank API responses, with synthetic oversize-response tests.
- Atomic aggregate CSV and provenance-sidecar publication with rollback on sidecar failure.
- Dashboard regression test comparing committed HTML with the registry renderer.
- Setup and operations guidance in [OPERATIONS_AND_TROUBLESHOOTING.md](OPERATIONS_AND_TROUBLESHOOTING.md).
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
- PR #67 added the domain-organized 153-record catalogue index and README guidance; master workflow run #139 passed.
- PR #69 bounded HTTP response reads before buffering and added oversize-response tests; pull-request workflow run #140 passed all unit, compile, CLI, Ruff and dashboard checks. A later documentation-only adjustment records the response limits in the operations guide.
- The latest operations/CI documentation update passed PR workflow run #128. Master push run #129 was in progress at the time of this review; its final result must be checked before a release decision.

## Remaining engineering milestones

1. Complete the remaining file-by-file review of all retained acquisition, audit, repair, export and dashboard scripts.
2. Reconcile any older local checkout with the current 153-record registry; the reported 58-entry output is stale relative to current master.
2. Verify that JSON Schemas and runtime validators enforce compatible contracts, including malformed and boundary inputs.
3. Review dependency pins/ranges, setup behaviour and optional adapter installation for reproducible environments.
4. Review public docs and generated dashboard for consistent source counts, scope labels, licence caveats and current commands.
5. Add tests for any newly identified correctness or safety gaps.
6. Run the complete CI suite on the final release candidate and confirm the master push workflow.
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
