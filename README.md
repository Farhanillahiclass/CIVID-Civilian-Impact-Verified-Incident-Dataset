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
- Third-party snapshots stay local under the Git-ignored `data/external/` directory.
- No source is promoted for publication without documented licence, definitions, coverage, reporting period, estimation flags, overlap review and human approval.

## Aggregate-only workflow

```text
public source catalogue
        ↓
local aggregate acquisition
        ↓
manifest, checksum and schema audit
        ↓
independent source and licence review
        ↓
documented human publication approval
        ↓
single-source aggregate export gate
        ↓
final publication review
```

The export gate accepts one approved local country/year snapshot at a time. It writes only an allowlisted aggregate schema to `exports/aggregate/`, never reads legacy phase tables, and refuses overwrites. Approval metadata is a workflow gate, not proof of source accuracy.

See [Registry readiness audit](docs/REGISTRY_READINESS_AUDIT.md), [Aggregate export gate](docs/AGGREGATE_EXPORT_GATE.md), [Data intake guide](docs/DATA_INTAKE_GUIDE.md), [World Bank intake](docs/WORLD_BANK_INTAKE.md), [UN SDG indicator-family catalogue](docs/SDG_INDICATOR_CATALOG.md), [SDG API feasibility and licensing gate](docs/SDG_API_FEASIBILITY.md), [Operations and troubleshooting](docs/OPERATIONS_AND_TROUBLESHOOTING.md), and [Development status](docs/DEVELOPMENT_STATUS.md).

## Public source catalogue

The registry currently contains **153 catalogue records**, including **119 UN SDG indicator-family discovery leads** and 34 other source records after alias consolidation. These are not 153 downloaded datasets: the SDG entries are indicator families from one official database, and every entry remains subject to series-level metadata, licence, schema, coverage and overlap review. Browse all 153 records in the [domain-organized dataset catalogue index](docs/DATASET_CATALOG_INDEX.md). The [source catalogue](docs/SOURCE_CATALOG.md) explains the discovery policy, the [SDG indicator-family index](docs/SDG_INDICATOR_CATALOG.md) lists the 119 UN indicator-family leads, and the [interactive coverage dashboard](docs/SOURCE_COVERAGE_DASHBOARD.md) provides search, domain/platform/status/licence-note filters, sortable columns, pagination, licence-note filtering and spreadsheet-safer filtered CSV export. Regenerate the domain index with `python scripts/generate_dataset_catalog_index.py` after editing the registry.

## Repository layout

```text
assets/              Safe aggregate workflow illustration
data/external/       Local-only third-party aggregate snapshots (Git-ignored)
data/reference/      Public source registry and controlled reference metadata
docs/                Scope, methodology, provenance and review guidance
exports/aggregate/   Generated aggregate-only outputs (not auto-published)
output/              Reproducible source-coverage dashboard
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
python -m pip install -r requirements-dev.txt  # provides Ruff in this environment
python -m ruff check --select E4,E7,E9,F scripts tests
python scripts/generate_source_coverage_dashboard.py
python scripts/generate_dataset_catalog_index.py
python -m http.server 8000 --directory output  # open localhost:8000/source_coverage.html
```

If `ruff` is reported as `command not found`, install the development dependencies first with `python -m pip install -r requirements-dev.txt`, then run `python -m ruff check --select E4,E7,E9,F scripts tests`. Using `python -m ruff` ensures the linter is invoked from the active Python environment.

The tests use synthetic fixtures. The intake-manifest audit only checks local file integrity and declared metadata; it does not approve datasets or establish factual accuracy. Optional source adapters require the additional packages in `requirements-data-intake.txt`. The setup script already installs `requirements-dev.txt`, which includes the core requirements and Ruff; there is no need to install the same file a second time.

### Optional World Bank aggregate intake

```bash
python scripts/acquire_world_bank_wdi.py --indicator SM.POP.FDIP  # dry-run; no download
python scripts/acquire_world_bank_wdi.py --indicator SM.POP.FDIP --execute  # explicit download
python -m unittest tests.test_world_bank_intake -v
```

Downloaded snapshots remain local and pending human review. See [World Bank intake](docs/WORLD_BANK_INTAKE.md).

## Export safety

The former detailed export builder is disabled and exits with a blocked status. Do not restore event/person/victim-level exports. Use only the aggregate-only export gate after all required reviews. Generated aggregate files still require a final publication review and must not be treated as verified facts merely because the gate accepted their manifest.

## Licensing

Repository code is governed by [LICENSE](LICENSE). Third-party datasets and source materials remain governed by their own publisher terms. See [DATA_LICENSE.md](DATA_LICENSE.md); verify the applicable licence and attribution requirements for each source before reuse.

## Disclaimer

CIVID is a research and educational software project. It does not replace primary humanitarian reporting, does not certify the truth of source claims, and does not provide definitive measures of civilian impact. Consult original sources and their methodology before citing any aggregate.
