# CIVID registry readiness and retained-file audit

**Audit date:** 2026-12-30  
**Audited master baseline:** `2c10b119732b1c5da91c300cef51a9b99910376d`  
**Scope:** public Git tree, canonical source registry, acquisition tooling, generated catalogue artifacts and retained documentation.

## Executive result

The current public repository is an aggregate-only research-software project. It is not a verified incident database or a released civilian-casualty dataset.

| Measure | Audited result | Correct interpretation |
|---|---:|---|
| Public files in the audited master tree | 63 | Files across code, tests, schemas, docs and generated output |
| Catalogue records | 153 | Source/indicator discovery metadata, not downloaded datasets |
| Research domains | 67 | Registry groupings |
| UN SDG indicator-family leads | 119 | One official database, many indicator families; not 119 independent downloads |
| Other source records | 34 | Discovery metadata from other publishers/platforms |
| Third-party raw data files committed | 0 | Snapshots are intended to stay local under Git-ignored `data/external/` |
| Approved public aggregate release | 0 claimed | No verified public dataset release is claimed |

Run the live structural catalogue audit from the repository root:

```bash
python scripts/audit_registry_readiness.py --strict
```

The command prints a JSON summary of catalogue counts, domain/platform/status distributions, licence-review flags, adapter-status records, repeated source URLs and structural validation errors. It does not fetch external sources, validate the truth of measurements, grant reuse rights or approve publication.

## Registry quality findings

### 1. Catalogue count and grouping

The registry contains 153 unique catalogue records across 67 domains. The 119 UN SDG entries all point to the same UN SDG indicator database landing page. They represent distinct indicator-family leads, not separate publishers or independent files.

The registry contract checks that each record has a unique ID, required non-empty metadata, a valid HTTP(S) URL, an in-scope national time-series unit and a discovery-only status. The readiness audit additionally validates normalized catalogue/alias identifiers, rejects source URLs containing embedded credentials or malformed URL components, and reports exact repeated source URLs rather than silently deduplicating them. These are structural checks. They do not prove that the source exists today, that its data can be downloaded, or that its measurements are correct.

### 2. Licence readiness

All records have a non-empty licence-description field, but a non-empty field is not a licence approval. A text audit found that 147 licence descriptions explicitly contain review/verification/terms caveats. The remaining six include five CC BY 4.0 declarations or derivative-source statements and one generic statement that each HDX dataset has its own licence. These six are not automatically cleared either.

The readiness command returns two actionable record-level lists in its JSON output:

- `licence_review_records`: records whose text contains a review/verification/terms marker.
- `licence_no_marker_records_still_requiring_human_check`: records without those markers. This is **not** an approved or cleared list.

Each entry includes its catalogue ID, title, publisher, URL and current licence description. The marker check is only a triage heuristic; a human must inspect exact source and upstream terms for every record before reuse.

**Required before acquisition or reuse:** verify the exact publisher terms for the selected series or file, upstream data lineage, attribution, redistribution rights, version/date and any restrictions. Do not infer a licence from a platform-wide label or a community mirror.

### 3. Acquisition coverage

The repository contains selected local-only acquisition adapters, including a World Bank WDI API adapter and a small allowlisted public-source adapter. The World Bank adapter supports four explicitly configured indicator codes. The presence of an adapter means tooling is available; it does not mean a snapshot has been downloaded, reviewed or approved.

Most registry entries remain discovery-only. The project must not claim that all 153 records are acquired or executable. Adding an adapter requires source-specific schema, licence, unit, country coverage, pagination, response-size, retry and provenance tests.

### 4. Dashboard interpretation

The dashboard summarizes catalogue metadata: record counts, domains, platform labels, unit candidates and workflow statuses. Those metrics are not counts of verified datasets or confirmed civilian-impact observations. The interactive source explorer exports registry metadata only.

## Retained-file review

Run the live structural catalogue audit at any time:

```bash
python scripts/audit_registry_readiness.py --strict
```

The command prints JSON summary counts, source-URL groups, licence-review flags, adapter-status counts and validation errors. It does not fetch sources or approve licences.

The audited master tree has 63 files:

- **10 root files:** repository policy, licences, README, data dictionary, environment and dependency/setup files.
- **1 workflow file:** GitHub Actions test and generated-artifact checks.
- **2 editor configuration files:** VS Code launch/settings support.
- **1 illustration:** referenced by the source-coverage dashboard.
- **3 data files:** external-data usage/ignore guidance and the canonical registry.
- **22 documentation files:** scope, methodology, data intake, licensing, operations, audit and source catalogues.
- **1 generated dashboard:** deterministic HTML output from the registry.
- **3 JSON Schemas:** aggregate intake, publication manifest and aggregate row contracts.
- **10 scripts:** acquisition, country-code validation, manifest audit/repair, aggregate export, catalogue and dashboard generation, plus the deliberately fail-closed legacy export entry point.
- **10 test files:** synthetic regression tests for the retained contracts.

No retained file was identified as clearly disposable from repository references and current purpose. In particular:

- `scripts/build_exports.py` is intentionally retained as a fail-closed compatibility entry point; deleting it could make old commands fail less safely.
- `output/source_coverage.html` is a generated artifact and is checked for reproducibility in CI.
- `assets/illustrations/civid-aggregate-data-workflow.svg` is referenced by the dashboard.
- Historical audit and policy documents explain why the project is aggregate-only and why legacy detailed-data paths were retired.
- `data/external/` is intentionally local-only; no local third-party snapshots should be committed or deleted as part of public repository cleanup.

For these reasons, this audit does not remove files. A later deletion should require proof that the file is unreferenced, not required by CI/setup, not a compatibility boundary and not user/source data.

## Priority engineering work

1. Complete source-level review of every retained acquisition and export path, including redirect handling, path containment, response limits and failure rollback.
2. Improve dashboard usability while preserving registry-renderer reproducibility and accessible controls.
3. [DONE] Add a machine-readable readiness audit that separates catalogue discovery, adapter-status metadata, licence-review flags and approval claims.
4. [IN PROGRESS] Strengthen registry identity and URL structural checks; preserve duplicate source-URL groups as visible catalogue relationships.
5. Review every selected source's exact licence, series definitions, coverage, methodology, revision history and overlap before downloading or publishing.
6. Expand acquisition adapters only for source series that pass those checks. Keep snapshots local and pending human review.
7. Continue running unit tests, compilation, CLI smoke checks, Ruff and generated-artifact drift checks on each change.

## Release gate

A project release is not complete merely because 100+ catalogue records exist or CI passes. Release requires exact source-level provenance and reuse review, safe aggregate snapshots, independent human review, reproducible outputs and a final publication decision. No source discovery count may be presented as a downloaded-data count.
