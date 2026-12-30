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

The registry at `data/reference/global_dataset_registry.json` was initially version 1.1 with 37 records at this audit's first baseline. It was subsequently expanded to version 1.3 and now contains **153 catalogue records**. These are discovery leads, not 153 acquired or verified datasets.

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

1. Maintain and periodically re-review the 153-record discovery catalogue; do not inflate the count with mirrors or aliases.
2. Continue validating source metadata and exact series-level provenance before any acquisition.
3. Keep the domain-organized index, README, registry and generated dashboard synchronized.
4. Review setup commands, dependencies and all retained scripts/tests for consistency.
5. Run the full test suite and dashboard reproducibility checks on each release candidate.
6. Review remaining files for actual references and purpose before removal; preserve local-only data and historical audit records.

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


## Catalogue organization follow-up

- The current registry contains 153 records across 67 research domains: 119 UN SDG indicator-family discovery leads and 34 other source records.
- `docs/DATASET_CATALOG_INDEX.md` provides a domain-organized index generated from the canonical registry.
- The count is intentionally described as catalogue records, not downloaded datasets. The 119 SDG indicator families all point to one official database and require series-level review.
- The previously reported local dashboard output of 58 entries is inconsistent with the current GitHub registry. The current committed dashboard is generated from the 153-record registry; an older local checkout can display a stale count until synchronized.
- `scripts/bulk_promote.py` is not present in the current GitHub `master` tree. The reported local indentation error therefore refers to a local-only or stale file and cannot be reproduced or safely patched from the public branch. CIVID intentionally does not bulk-promote discovery leads to approved status; that would bypass source-specific human review.


## Post-PR-70 and catalogue-index automation

- Current master baseline before this index-generator change: `f68efa3f9b45e7529b5c2e37ca133214e2b5c303`.
- PR #69 added bounded response reads before buffering: 512 MiB for selected public-source downloads and 16 MiB for World Bank API responses, with synthetic oversize-response tests.
- PR #67's domain index is now backed by `scripts/generate_dataset_catalog_index.py`; CI regenerates the index and dashboard and checks for drift.
- The index groups all 153 registry records across 67 research domains. Its 119 UN SDG entries remain indicator-family discovery leads, not separate acquired files or independent publishers.
- ISO 3166 alpha-3 validation is enforced at World Bank acquisition and aggregate publication boundaries; region codes are rejected and `XKX` is explicitly supported for compatibility.


## Final master verification after PR #72

- Current master: `e74ee2832a6e558d4d4abe56e0bb75eb1467cfa8`.
- The domain-organized catalogue index is generated from the canonical registry by `scripts/generate_dataset_catalog_index.py`.
- CI regenerates both `docs/DATASET_CATALOG_INDEX.md` and `output/source_coverage.html` and fails if either committed artifact drifts.
- PR #72 workflow run #146 and master push run #147 passed 110 unit tests, Python compilation, direct CLI smoke checks, Ruff and generated-artifact reproducibility.
- Catalogue scope remains 153 metadata records across 67 domains, including 119 UN SDG indicator-family discovery leads. No raw third-party datasets were downloaded or committed.
- This verification establishes the repository's current synthetic software checks; it does not establish that catalogue sources have been individually acquired, verified, licensed or approved for publication.


## Final documentation verification update

- The current master documentation baseline is `08b75cded5e1ae7a3e7a368ef59bcf71805180c1`.
- The development status records PR #72's 110-test verification and the successful post-merge master run #147.
- The follow-up documentation-only master run #149 also passed.


## Fail-closed export API hardening

- The public `write_export` API now accepts a manifest path and intake root, then reloads and validates the source snapshot before publication. Callers cannot pass arbitrary in-memory rows to the public writer.
- Empty publication snapshots are rejected; the publication manifest schema now requires at least one row.
- Review timestamps must be ISO dates or timezone-aware RFC 3339 datetimes, matching the schema.
- The row schema documents that country-code membership is checked at runtime against current/historic ISO 3166 codes plus the explicit `XKX` compatibility exception.
- Regression tests cover the public writer's pending-review and checksum checks, empty snapshots, naive timestamps and schema/runtime alignment.


- The manifest column-repair utility is dry-run by default and now refuses approved/unknown-status manifests, empty snapshots and manifest symlinks.


## Final fail-closed export and manifest verification

- Current master: `b249cd0162a8350ea7255bd546c36bcc672c7697`; current public tree contains 63 files.
- PR #74 changed the public export writer to accept only a manifest path and intake root, then reload and validate the source snapshot before publication.
- Publication and local-intake manifest schemas now require at least one row; runtime audit, repair and export paths enforce the same non-empty snapshot rule.
- Review timestamps must be ISO dates or timezone-aware RFC 3339 datetimes. Naive datetimes are rejected.
- Intake audit and repair utilities enforce `local_snapshot_pending_human_review`; repair is dry-run by default and refuses approved/unknown-status manifests and manifest symlinks.
- PR #74 run #160 and master push run #161 passed 120 unit tests, compilation, direct CLI checks, Ruff and generated-artifact reproducibility.
- The catalogue remains 153 metadata records across 67 domains, including 119 UN SDG indicator-family discovery leads. No raw third-party data files were downloaded or committed.


## Repository tree recheck — 2026-12-30 after PR #84

- Current master commit: `fe9161f67cb1a2acc379c674664045b2a0f2f1e2`.
- Recursive tree inventory: 81 entries, comprising 67 files and 14 directories. The tree includes 1 GitHub Actions workflow, 2 VS Code settings files, 1 SVG illustration, the canonical registry, 1 generated dashboard, 3 JSON schemas, retained scripts, synthetic tests and project documentation.
- PR #84 is merged. Its Windows snapshot-writer regression fix, setup guidance and tests passed the pull-request workflow; master push run #194 also passed.
- The current audit found no clearly disposable file from the retained-tree inventory. The generated dashboard, workflow illustration, fail-closed compatibility script, policy/audit documents and local-only data instructions all have an identifiable purpose. No deletion is justified merely to reduce file count.
- Current source counts remain 153 catalogue records, including 119 UN SDG indicator-family leads and 34 other source records. They are discovery metadata, not 153 downloaded datasets. No raw third-party snapshots are committed.
- User-requested profile/leader photographs are excluded: this public product's scope expressly excludes personal imagery and person-level records. A future map must be an aggregate choropleth or similarly coarse national view based on reviewed data, never an incident-point map.
