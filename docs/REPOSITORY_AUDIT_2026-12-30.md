# CIVID repository audit — 2026-12-30

## Audit baseline

- Repository: `Farhanillahiclass/CIVID-Civilian-Impact-Verified-Incident-Dataset`
- Default branch: `master`
- Audited commit before cleanup: `f658736df69143430a31fbb108de220a4307fcad`
- Cleanup pull request: [#57 — Retire legacy detailed-data workflows and schemas](https://github.com/Farhanillahiclass/CIVID-Civilian-Impact-Verified-Incident-Dataset/pull/57)
- Cleanup merge commit: `22f4d3c8f7552d310b940d056de6986914d3b7ee`
- Cleanup CI: GitHub Actions run `52722048586`, conclusion `success` on PR head `9907a787dddea5c914671885d1aa6b4599684461`.

## Current-tree inventory after cleanup

The recursive Git tree contains 68 entries: 54 files and 14 directories. The cleanup removed obsolete detailed-data scripts, adapters, schemas, legacy configurations, tests and documentation that no longer match the aggregate-only product.

The current tree retains the aggregate intake scripts, aggregate export gate, local manifest auditing, source registry, source-coverage dashboard generator, schemas, documentation and synthetic tests.

## Dataset registry audit

The registry at `data/reference/global_dataset_registry.json` is version 1.1 and contains **37 catalogue entries**. These are discovery leads, not 37 acquired or verified datasets.

The audit found three repeated landing-page URLs:
- WHO Global Health Observatory: `who_gho` and `who_global_health_observatory_api`.
- World Bank WDI: `world_bank_wdi_health` and `world_bank_wdi_country_indicators`.
- OCHA Financial Tracking Service: `ocha_financial_tracking_service` and `ocha_fts_country_appeals`.

These require record-level comparison before consolidation; distinct indicators or data products must not be discarded merely because they share a publisher portal.

No raw third-party dataset files are committed under `data/external/`; that directory contains only its ignore rule and usage README. Acquisition outputs remain local and must stay Git-ignored.

## Safety and product boundary

The public product is restricted to national country/year or country/indicator/period aggregates. Event-level, person-level, victim-level, precise-location, social-media, imagery and operational/tactical records are outside scope.

The fail-closed legacy export entry point and the approved aggregate export gate must remain in place. Do not restore retired detailed-data tooling. Do not infer missing values as zero, combine overlapping estimates without a documented method, or treat checksums and schema validation as factual verification.

## Outstanding work at the initial audit baseline

1. Expand the source registry beyond 100 carefully described candidate records, while marking discovery-only entries honestly.
2. Deduplicate same-product records and record common upstream provenance so mirrors are not counted as independent corroboration.
3. Add source metadata quality checks for URL, publisher, unit, geography, coverage, licence and status.
4. Reconcile registry counts, generated dashboard, README and source catalogue documentation.
5. Review setup commands, dependencies and all retained scripts/tests for consistency.
6. Run the full test suite and dashboard reproducibility checks on the final master commit.
7. Review remaining open pull requests for stale or duplicate work without changing repository permissions.

## Interpretation

A catalogue record is not a downloaded dataset. A downloaded file is not automatically a verified source. A verified source is not automatically approved for publication. CIVID must report these states separately.


## Follow-up after the initial audit

- The registry was expanded to 153 catalogue records, including 119 UN SDG indicator-family discovery leads.
- Three repeated publisher portal records were consolidated into canonical records with alias IDs preserved.
- The source-coverage dashboard and catalogue documentation were regenerated.
- PR #59 merged the catalogue expansion after the complete workflow passed.
- PR #60 added bounded HTTPS retry behavior to the direct public-source and World Bank download paths; its CI run passed 92 unit tests, Python compilation, Ruff checks and dashboard reproducibility.
- The SDG registry field is explicitly named `sdg_indicator_code`; it identifies an indicator family, not a specific series code.


## Final verification follow-up

- Registry metadata contracts require non-empty platform and intake-scope fields for every catalogue record.
- Catalogue status tests prevent entries from claiming download, verification or publication approval.
- World Bank retry tests cover transient HTTP 503, permanent HTTP 400, retry exhaustion and malformed JSON non-retry behavior.
- PR #63 CI run #126 passed 97 unit tests, Python compilation, Ruff and dashboard reproducibility.
- Master push run #127 passed after PR #63 merged.


## Post-PR-66 state

- Current master baseline: `7645f9cafa17f34d8dc89fd2a88b1b82b67b8c20`.
- Registry is version 1.3 with 153 catalogue records, including 119 SDG indicator-family leads identified by `sdg_indicator_code`.
- Three repeated portal aliases are preserved under canonical registry entries; source lineage is not counted as independent corroboration.
- The public intake and export boundaries validate ISO 3166 alpha-3 country/territory codes using `pycountry`, with explicit `XKX` compatibility support; region codes such as `HIC` and `WLD` are rejected.
- PR #64 passed CI run #128 with Node 24-compatible GitHub Actions and the operations guide.
- PR #66 passed CI run #135: 105 unit tests, Python compilation, direct CLI smoke checks, Ruff and dashboard reproducibility.
- No raw third-party dataset files have been added. The catalogue expansion is not a verified or acquired dataset release.
