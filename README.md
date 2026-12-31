# CIVID — Civilian Impact Verified Incident Dataset

**Status: research software under active development. No verified public dataset release is currently claimed.**

CIVID is a reproducible humanitarian research project focused on responsible source discovery, data-quality controls, provenance, and carefully reviewed **country-level aggregate indicators**. It is not an official casualty register, a live incident tracker, or an independent source of truth.

## Public-data scope

The public repository is intentionally restricted to:
- Source-catalogue metadata and research documentation.
- Aggregate country/year or country/indicator/period intake tooling.
- Validation, provenance, licensing and human-review controls.
- Synthetic tests and safe aggregate source-coverage visualizations.

The public repository must not contain event-level, person-level, victim-level, media/person imagery, precise incident locations, social-media intelligence, or operational/tactical material. Historical legacy material may remain in Git history; removing files from the current branch does not rewrite history or erase prior commits.

## What CIVID does — and does not — establish

- Catalogue entries are discovery leads, not downloaded datasets.
- A successful download, checksum, schema check or test does not verify a source's factual accuracy.
- Missing values remain missing; they are never silently converted to zero.
- Estimates from overlapping sources are not added together without a documented method.
- Third-party snapshots stay local under the Git-ignored data/external/ directory.
- No source is promoted for publication without documented licence, definitions, coverage, reporting period, estimation flags, overlap review and human approval.

## Aggregate-only workflow

```text
public source catalogue
        ↓
local aggregate acquisition
        ↓
manifest, checksum and schema audit
        ↓
read-only local dataset inventory
        ↓
independent source and licence review
        ↓
documented human publication approval
        ↓
single-source aggregate export gate
        ↓
final publication review
```

The export gate accepts one approved local country/year snapshot at a time. It writes only an allowlisted aggregate schema to exports/aggregate/, never reads legacy phase tables, and refuses overwrites. Approval metadata is a workflow gate, not proof of source accuracy.

See [Project audit and delivery roadmap](docs/PROJECT_AUDIT_AND_ROADMAP.md), [Global conflict monitoring dashboard specification](docs/GLOBAL_CONFLICT_MONITORING_DASHBOARD.md), [Public news ingestion](docs/PUBLIC_NEWS_INGESTION.md), [Registry readiness audit](docs/REGISTRY_READINESS_AUDIT.md), [Aggregate export gate](docs/AGGREGATE_EXPORT_GATE.md), [Data intake guide](docs/DATA_INTAKE_GUIDE.md), [Local dataset inventory](docs/LOCAL_DATASET_INVENTORY.md), [UNHCR source review](docs/UNHCR_DATA_REVIEW.md), [World Bank intake](docs/WORLD_BANK_INTAKE.md), [UN SDG indicator-family catalogue](docs/SDG_INDICATOR_CATALOG.md), [SDG API feasibility and licensing gate](docs/SDG_API_FEASIBILITY.md), [Operations and troubleshooting](docs/OPERATIONS_AND_TROUBLESHOOTING.md), and [Development status](docs/DEVELOPMENT_STATUS.md).

## Public source catalogue

The registry currently contains **153 catalogue records**, including **119 UN SDG indicator-family discovery leads** and 34 other source records after alias consolidation. These are not 153 downloaded datasets: the SDG entries are indicator families from one official database, and every entry remains subject to series-level metadata, licence, schema, coverage and overlap review. Browse all 153 records in the [domain-organized dataset catalogue index](docs/DATASET_CATALOG_INDEX.md). The [source catalogue](docs/SOURCE_CATALOG.md) explains the discovery policy, the [SDG indicator-family index](docs/SDG_INDICATOR_CATALOG.md) lists the 119 UN indicator-family leads, and the [interactive coverage dashboard](docs/SOURCE_COVERAGE_DASHBOARD.md) provides search, domain/platform/status/licence-note filters, sortable columns, pagination and spreadsheet-safer filtered CSV export. Regenerate the domain index with `python scripts/generate_dataset_catalog_index.py` after editing the registry.

## Repository layout

```text
assets/              Safe aggregate workflow illustration
data/external/       Local-only third-party aggregate snapshots (Git-ignored)
data/reference/      Public source registry and controlled reference metadata
docs/                Scope, methodology, provenance and review guidance
exports/aggregate/   Generated aggregate-only outputs (not auto-published)
output/              Reproducible dashboard; local news cache is Git-ignored
schema/              Data contracts used by validators and intake tools
scripts/             Acquisition, auditing, validation and export tools
tests/               Synthetic unit tests; no live third-party data required
```

## Setup

Python 3.12 or newer is recommended. From the repository root:

```bash
bash setup.sh
python -m pip check
python -m unittest discover -s tests -v
python scripts/audit_registry_readiness.py --strict
python -m compileall -q scripts tests
bash -n setup.sh scripts/check_local_data_status.sh
python -m ruff check --select E4,E7,E9,F scripts tests
python scripts/generate_source_coverage_dashboard.py
python scripts/generate_dataset_catalog_index.py
python scripts/inventory_local_datasets.py
python -m http.server 8000 --directory output
```

Open http://localhost:8000/source_coverage.html to view the dashboard. If Ruff is missing, run `python -m pip install -r requirements-dev.txt` and then invoke it as `python -m ruff`. The setup script already installs the development requirements.

### Local dataset inventory

```bash
python scripts/inventory_local_datasets.py
python scripts/inventory_local_datasets.py --json
```

The inventory is read-only. It counts local manifests, validates snapshot checksums and CSV structure, detects byte-identical files, and reports review status. It does not print data values, make network requests, change files, approve sources or publish data. A valid checksum does not establish source accuracy or licensing.

### Optional World Bank aggregate intake

```bash
python scripts/acquire_world_bank_wdi.py --indicator SM.POP.FDIP
python scripts/acquire_world_bank_wdi.py --indicator SM.POP.FDIP --execute
python -m unittest tests.test_world_bank_intake -v
```

Downloaded snapshots remain local and pending human review. See [World Bank intake](docs/WORLD_BANK_INTAKE.md) and [Data intake guide](docs/DATA_INTAKE_GUIDE.md). The optional source adapters require requirements-data-intake.txt.

## Public news briefing (initial ingestion milestone)

The public-news adapter fetches enabled RSS/Atom headline feeds and writes a local link-only cache. It is separate from the aggregate research pipeline and does not verify claims or ingest article bodies.

```bash
python scripts/fetch_public_news.py --help
python scripts/fetch_public_news.py
```

The default cache is `output/news_feed.json` and is Git-ignored. The source registry is `data/reference/news_sources.json`; only UN News is enabled initially. Other candidate publishers remain disabled until their current reuse terms are reviewed. See [Public news ingestion](docs/PUBLIC_NEWS_INGESTION.md) for source policy, cache states, limits and tests. The cache is local runtime output, not a committed dataset or live service endpoint.

## Read-only public news briefing

Run the local dashboard and API from the repository root:

```bash
python scripts/serve_public_news.py
```

Open `http://127.0.0.1:8765/`. The server refreshes enabled feeds at startup and every 30 minutes by default. It provides `GET /api/news` (search, publisher filter and pagination) and `GET /api/health`. The API is read-only; it does not accept uploads, edits or incident reports. Bind to localhost by default. Public deployment requires TLS, access controls, a trusted reverse proxy and an operator-managed process; do not expose the development server directly to the internet.

```bash
python scripts/serve_public_news.py --help
python -m unittest tests.test_public_news_api -v
```

## Export safety

The former detailed export builder is disabled and exits with a blocked status. Do not restore event/person/victim-level exports. Use only the aggregate-only export gate after all required reviews. Generated aggregate files still require a final publication review and must not be treated as verified facts merely because the gate accepted their manifest.

## Licensing

Repository code is governed by [LICENSE](LICENSE). Third-party datasets and source materials remain governed by their own publisher terms. See [DATA_LICENSE.md](DATA_LICENSE.md); verify the applicable licence and attribution requirements for each source before reuse.

## Disclaimer

CIVID is a research and educational software project. It does not replace primary humanitarian reporting, does not certify the truth of source claims, and does not provide definitive measures of civilian impact. Consult original sources and their methodology before citing any aggregate.
