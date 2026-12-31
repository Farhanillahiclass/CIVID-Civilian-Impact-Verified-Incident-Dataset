# CIVID operations and troubleshooting

This guide is the practical command reference for the current aggregate-only repository. Run commands from the repository root with Python 3.12 or newer.

## 1. First-time setup

```bash
bash setup.sh
```

Expected result includes:

```text
[ok] Python 3.12...
[ok] Core dependencies installed.
[next] Run: python -m unittest discover -s tests -v
```

The setup installs core/test dependencies, including Ruff. If Ruff is unavailable in the active Python environment, run `python -m pip install -r requirements-dev.txt` and invoke it as `python -m ruff`. Optional community and source adapters require:

```bash
python -m pip install -r requirements-data-intake.txt
```

## 2. Quality checks

Run the same checks used by GitHub Actions:

```bash
python -m unittest discover -s tests -v
python -m compileall -q scripts tests
python -m ruff check --select E4,E7,E9,F scripts tests
python scripts/generate_source_coverage_dashboard.py
python scripts/generate_dataset_catalog_index.py
```

Expected outcomes:
- Unit tests finish with `OK`.
- Compilation exits with code 0 and no error output.
- Ruff prints `All checks passed!`.
- Dashboard generation reports the current catalogue count and writes `output/source_coverage.html`.
- Catalogue-index generation writes `docs/DATASET_CATALOG_INDEX.md`, grouping every registry record by research domain.

The unit suite uses synthetic fixtures. It does not download third-party data or approve sources.

## 3. Inspect local data safely

```bash
bash scripts/check_local_data_status.sh
```

This reports the current branch/worktree, local files under `data/external/`, manifest status and whether Git ignores the external-data directory.

Audit manifests and CSV structure:

```bash
python scripts/audit_intake_manifests.py --root data/external
```

Repair missing column metadata only after reviewing the dry-run report:

```bash
python scripts/repair_intake_manifest_columns.py --root data/external
python scripts/repair_intake_manifest_columns.py --root data/external --apply
```

Repair is restricted to non-empty snapshots explicitly marked `local_snapshot_pending_human_review`. Approved, unknown-status, empty, checksum-mismatched or path-escaping manifests are refused. The default is dry-run; `--apply` is an explicit local metadata change.

If no local manifest exists yet, the audit intentionally exits non-zero and reports that no snapshots were audited. This is not a test-suite failure; it means no local acquisition is recorded.

## 4. Acquire a supported aggregate snapshot

World Bank country-year intake:

```bash
python scripts/acquire_world_bank_wdi.py --indicator SM.POP.FDIP --start-year 2010 --end-year 2025
```

The writer stores a CSV and sidecar manifest under the Git-ignored `data/external/world_bank_wdi/` directory. The manifest remains `local_snapshot_pending_human_review`.

Optional public aggregate adapter:

```bash
python scripts/acquire_public_aggregates.py --help
python scripts/acquire_public_aggregates.py --source hcd-country-year
```

Only run a source after checking the original publisher, exact observation unit, licence, schema and coverage. Direct HTTPS requests use bounded retries for transient failures and read caps before buffering (512 MiB for the selected public-source adapter and 16 MiB for World Bank API responses). Permanent HTTP errors fail immediately. TLS verification is not disabled, and both download clients reject a redirect whose final URL is not HTTPS. World Bank acquisition and aggregate publication require recognized ISO 3166 alpha-3 country/territory codes; region labels such as `HIC` and `WLD` are rejected, with `XKX` explicitly supported for compatibility.

## 5. Review before any export

A downloaded file is not verified simply because its checksum and schema are valid. Before considering export, review:
- Original publisher and authoritative source URL.
- Licence and attribution.
- Definitions, units, country/territory scope and reporting period.
- Observed coverage, missingness, revisions and estimation flags.
- Duplicate lineage and overlap with other sources.
- Human reviewer, review date and approval reference.

Do not replace missing values with zero. Do not sum overlapping sources without a documented method. Keep third-party snapshots local and Git-ignored.

## 6. Aggregate-only export

Only a reviewed snapshot with explicit approval metadata can pass the gate. Example for the World Bank forcibly displaced people snapshot:

```bash
python scripts/build_aggregate_exports.py \
  --manifest data/external/world_bank_wdi/forcibly_displaced_people.manifest.json \
  --intake-root data/external \
  --output-root exports/aggregate
```

The gate refuses pending-review manifests, incomplete metadata, unsafe paths, checksum/row-count mismatches, unexpected columns, duplicate observations and overwrites. A successful gate result is not source verification or final publication approval. Perform a final human publication review before sharing any output.

## 7. Troubleshooting

| Symptom | Meaning and safe response |
|---|---|
| HTTP 429 or 5xx | A temporary service/rate-limit issue may be retried automatically. If retries are exhausted, wait and retry later. |
| HTTP 400/401/403/404 | Permanent request or access error; it is not retried. Recheck the documented endpoint and source availability. Do not bypass access controls. |
| Response exceeds the configured size cap | The download is rejected before the full response is buffered. Review whether the endpoint or requested product is appropriate; do not simply remove the cap. |
| Empty API result | No observations were returned for that indicator and period. No snapshot is written; review the official coverage metadata. |
| Existing CSV or manifest | The writer refuses overwrites to protect prior snapshots. Preserve the existing file and use a separate reviewed workflow for a new version. |
| Manifest checksum or row-count mismatch | The snapshot and manifest do not agree. Do not export it; investigate provenance and integrity first. |
| No intake manifests found | No local snapshot has been recorded. The audit reports this state rather than treating an empty folder as verified data. |
| Dashboard differs from registry | Run the dashboard generator, inspect the generated change, and commit the regenerated HTML with the registry update. |
| Git shows external data as untracked | Check `.gitignore` with `git check-ignore data/external/example.csv`. Never force-add third-party raw snapshots. |

## 8. Catalogue navigation

The canonical registry contains 153 discovery records across 67 research domains. Browse them in the [domain-organized catalogue index](DATASET_CATALOG_INDEX.md). These are catalogue records, not downloaded or verified datasets; the 119 SDG indicator-family entries refer to one official database and require series-level review.

## 9. Public release boundary

The public product accepts national aggregate research only. Do not add event/incident, person/victim, social-media, precise-location, imagery or operational/tactical records. Historical legacy commits are not erased by current-branch cleanup. The project does not claim to be an official casualty register or an independent source of truth.
### Windows / Git Bash first-time test setup

The test suite imports the country-code validator, which requires `pycountry`. Install the repository's declared development dependencies once before running tests:

```bash
python -m pip install -r requirements-dev.txt
python -m pip check
python -m unittest discover -s tests -v
```

If you are using Conda, activate the intended environment first. Check that `python` and `python -m pip` refer to the same environment with `python -c "import sys; print(sys.executable)"`. The aggregate snapshot writer uses a writable temporary-file handle for `fsync`, which is required by Windows and remains compatible with POSIX systems.


## 10. Public news link cache

Fetch the enabled public RSS/Atom sources:

```bash
python scripts/fetch_public_news.py --help
python scripts/fetch_public_news.py
python -m unittest tests.test_public_news -v
```

The adapter writes a local, Git-ignored `output/news_feed.json` cache. It stores headline links and publisher attribution only; it does not download article bodies, images, comments or personal profiles. A headline is unreviewed context, not a verified finding. The source registry enables only sources whose initial reuse decision permits link-only display; disabled sources remain inactive pending terms review.

The adapter uses HTTPS-only endpoints, exact feed-host and article-host allowlists, a 2 MiB response limit, bounded retries and atomic cache writes. If all providers fail, it retains last-known-good headlines and marks the cache `stale`; with no prior cache it reports `unavailable`. Do not commit the runtime cache or move it into the aggregate export pipeline. Full details are in [Public news ingestion](PUBLIC_NEWS_INGESTION.md).


## 11. Local public news briefing and read-only API

Start the combined page and API:

```bash
python scripts/serve_public_news.py
```

Open `http://127.0.0.1:8765/`. The default server binds to localhost and refreshes enabled feeds immediately, then every 30 minutes. Use `--no-auto-refresh` when another scheduler owns refreshes. The API exposes only GET routes: `/api/news` and `/api/health`. Keep the built-in server local; public hosting requires a production server, TLS, access controls and a trusted reverse proxy.

Run API tests:

```bash
python -m unittest tests.test_public_news_api -v
```
