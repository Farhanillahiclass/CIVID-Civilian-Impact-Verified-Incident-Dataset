# CIVID repository audit — 2026-12-30

## Current repository state

- Default branch: `master`.
- Latest audited master baseline: aggregate-only project after PRs #51–#58.
- Public registry: 153 discovery entries across 67 research domains.
- Registry composition: 119 UN Global SDG indicator-series leads and 34 other aggregate source leads.
- Platform labels: 19.
- Public schemas: aggregate CSV row, local intake manifest and approved publication manifest.
- Supported scripts: aggregate acquisition, World Bank acquisition, manifest audit/repair, aggregate export, source dashboard, local data status and a fail-closed legacy export guard.
- Third-party raw snapshots: none committed under `data/external/`; this path remains Git-ignored.

The 153 registry entries are catalogue metadata only. They are not 153 downloaded, independently verified or publication-approved datasets.

## UN SDG catalogue review

The 119 UN SDG indicator entries:
- Use the national `country_indicator_year` observation unit.
- Have unique indicator series codes and stable registry identifiers.
- Share the official UN SDG Global Database landing-page URL. This is one portal URL, not 119 distinct download endpoints.
- Remain `discovery_only_pending_series_metadata_and_terms_review`.

Before any SDG series is acquired, record the exact indicator metadata, definitions, unit, country/time coverage, dataflow/version, licence and terms, estimation flags, revision policy and authoritative series endpoint. A landing page is not proof of a downloadable table or redistribution permission.

## Public scope and safety

The public project is limited to national country/year and country/indicator/period aggregate series. Event/incident, person/victim, social-media, precise-location, route, site-level operational and personal imagery workflows have been retired from the current branch.

The legacy export entry point remains as a fail-closed guard and does not read source tables or write outputs. The aggregate export gate:
- Accepts one explicitly reviewed local snapshot at a time.
- Enforces an exact source schema, checksum, row count, path containment and duplicate observation checks.
- Preserves blank values and never combines sources.
- Refuses overwrites and rolls back a partial CSV/manifest publication failure.
- Requires human review metadata and still requires final publication review.

No Git history was rewritten. Historical commits may contain retired material; current-branch cleanup is not historical erasure.

## Intake and provenance

- Raw third-party snapshots remain local and Git-ignored.
- Registry entries are discovery leads, not downloads.
- General aggregate and World Bank acquisition writers refuse to overwrite existing snapshots.
- World Bank API fetching uses bounded retries for transient network failures; permanent HTTP errors are not retried.
- Each source requires original publisher, URL, licence, definitions, coverage, units, reporting periods, estimation flags, duplicate/overlap review and human approval.
- Mirrors are derivatives, not independent corroboration.

## Automated checks

The CI workflow runs:
1. Python unit tests.
2. Python bytecode compilation for supported scripts and tests.
3. Ruff checks for imports, syntax, undefined names and core correctness.
4. Source coverage dashboard generation.
5. A reproducibility check that fails if the committed dashboard differs from the registry renderer.

Recent PR checks passed for the aggregate registry, schemas, export gate, intake writers and dashboard. The current PR adds retry-specific tests and stronger registry metadata assertions.

## Known limitations and remaining work

- The SDG entries are discovery leads; individual series metadata and terms still need review before acquisition.
- No third-party source has been promoted automatically to publication-approved status.
- The registry's repeated SDG URL is a shared portal link; it must not be treated as an individual series download URL.
- Production publication remains blocked until a source-specific human review is documented.
- Retry policy currently applies to the World Bank API adapter; other optional source adapters may need provider-specific retry handling.
