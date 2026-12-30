# CIVID Development Status

**Status: UNDER ACTIVE DEVELOPMENT — no verified public data release is claimed.**  
**Last reviewed:** 2026-12-30

## Current public scope

CIVID's public branch is being constrained to a safe, reproducible aggregate-research workflow. Public outputs are limited to country-level aggregate indicators and source-catalogue metadata. Event-level, person-level, victim-level, media/person imagery, precise incident locations and operational material are outside the public product scope.

The current branch cleanup removes legacy phase tables, staging records, old detailed exports, notebooks and generated pages/images. This does not rewrite Git history or remove historical versions from earlier commits. Third-party raw aggregate snapshots remain local and Git-ignored.

## Implemented capabilities

- Source registry and searchable source-coverage dashboard. Catalogue counts represent metadata leads only, not downloaded, verified or approved datasets.
- Local-only aggregate acquisition with source-specific manifests and checksums.
- World Bank WDI aggregate intake with response and metadata validation.
- Intake-manifest auditing for path containment, checksum, row count and CSV structure.
- Non-destructive manifest column repair tooling.
- Synthetic unit tests for validation, intake, registry contracts and export safety.
- Fail-closed legacy export entry point.
- Separate aggregate-only export gate requiring an explicit approved status and human-review metadata.
- Public source registry restricted to national country/year and country/indicator/period aggregate discovery leads.
- Aggregate row, local intake manifest and approved publication manifest JSON Schemas.
- No-overwrite local acquisition writers for both the general adapter and World Bank adapter.
- Dashboard regression test that compares the committed HTML with the registry renderer.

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
- PR #54 merged the aggregate gate after that cleanup. Its branch was based on an earlier state and reintroduced legacy paths; this was detected in the live-tree audit and is being corrected in the current cleanup branch.
- The Python unit-test workflow is defined in `.github/workflows/python-tests.yml`. A change is considered CI-verified only when a matching GitHub Actions run reports success. No local test pass is claimed by this document.

## Development milestones

1. Restore the aggregate-only public repository boundary and update top-level documentation.
2. Harden aggregate export atomicity, metadata validation and malformed-input handling.
3. Retire legacy detailed-data scripts, schemas, configuration files and documentation that no longer belong to the aggregate product.
4. Align the source registry, intake documentation and dashboard claims.
5. Add automated safety, schema and reproducibility checks to CI without changing repository permissions or secrets.
6. Complete setup, troubleshooting, release and maintainer documentation.
7. Verify the complete test suite and release checks on GitHub Actions before declaring completion.

## Release criteria

A release is not ready until:
- The current public tree contains no legacy detailed data or generated artifacts.
- The aggregate export gate and its failure paths are covered by synthetic tests.
- All supported scripts have clear scope, input/output contracts and safe failure behavior.
- Registry, schemas, docs and dashboard descriptions agree.
- The complete CI suite passes on the exact release candidate commit.
- Every published aggregate has a reviewed source, licence, provenance manifest and final human publication approval.
