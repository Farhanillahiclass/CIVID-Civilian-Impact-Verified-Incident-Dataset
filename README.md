# CIVID — Civilian Impact Verified Incident Dataset

<details>
<summary><strong>Project status: UNDER ACTIVE DEVELOPMENT</strong></summary>

CIVID is an evolving humanitarian research and data-quality project. It is **not a finalized dataset, production service, official casualty register, or independently verified source of truth**. Schemas, source coverage, historical records, validation rules, exports, and dashboard descriptions are still being audited.

Do not treat repository totals, historical README statements, or generated aggregates as current verified facts unless each item has been checked against its cited primary source and review history.
</details>

## Purpose

CIVID is being developed to organize publicly reported information about civilian impact and humanitarian conditions in a transparent, reproducible way.

The project prioritizes:

- **Source provenance:** preserve the originating publisher, report URL, publication date, and supporting citation.
- **Clear evidence status:** distinguish source-reported claims, human-reviewed records, estimates, disputed information, and computed summaries.
- **Data quality:** validate table structure, identifiers, dates, controlled vocabularies, and cross-table references.
- **Human review:** keep newly discovered leads in a staging queue until a person reviews the original source.
- **Responsible analysis:** retain unknown values as unknown, document limitations, and avoid combining overlapping aggregates as if they were independent totals.

## Development status

The repository is being modernized in stages. Current work focuses on schema and CSV audits, validation, provenance, documentation, reproducible exports, and safe review workflows.

The [source coverage dashboard](output/source_coverage.html) presents the research-source catalogue with searchable domain and review-status filters, plus an aggregate-only workflow illustration. Its counts describe catalogue metadata only, not downloaded or verified datasets. See [dashboard methodology and limits](docs/SOURCE_COVERAGE_DASHBOARD.md).

- No finalized public data release is claimed.
- Automated source discovery creates review candidates; it does not verify claims.
- A script passing validation does not independently verify the underlying facts.
- Historical figures and descriptive counts require source-by-source re-audit before reuse.
- Local execution of the full test and build workflow must be confirmed before a release is considered.

See [Development status](docs/DEVELOPMENT_STATUS.md) for the current work plan and limitations. The [public source catalogue](docs/SOURCE_CATALOG.md) lists research sources and their reuse limitations. The [global conflict, health and disaster source catalogue](docs/GLOBAL_DATA_SOURCE_CATALOG.md) and [machine-readable dataset registry](data/reference/global_dataset_registry.json) track discovery leads, coverage, provenance and licence-review status; they do not imply that third-party data has been downloaded or verified. The [controlled Kaggle and Hugging Face intake guide](docs/DATA_INTAKE_GUIDE.md) documents a local-only acquisition workflow for reviewed country-level aggregates; downloaded files are Git-ignored and are not committed. The [staging queue audit](docs/STAGING_AUDIT.md) documents a read-only check for candidate metadata. See the [CSV field reference](docs/CSV_FIELD_REFERENCE.md) for the current header-level schema audit, and [events CSV row schema](schema/events_csv_row.schema.json) for the dedicated event-table contract.

## Repository structure

```text
data/
  reference/       Controlled vocabularies and reference tables
  phase*/          Phase-organized event, person, and source tables
  staging/         Candidate records awaiting human review
schema/            JSON schema definitions
scripts/           Validation, discovery, review, export, and dashboard tools
exports/           Generated export artefacts
output/            Generated dashboard and visual output
notebooks/         Exploratory analysis and dashboard notebooks
docs/              Methodology, ethics, review, and development documentation
```

The exact table coverage and schema requirements are still under audit. Consult the CSV headers and schema files before building downstream integrations.

## Safe local checks

Run commands from the repository root:

```bash
python scripts/validate_dataset.py
python scripts/audit_staging.py
python scripts/audit_intake_manifests.py
python scripts/build_exports.py
```

The intake-manifest audit checks local snapshot checksums and CSV structure; it does not verify source accuracy or approve data. If no local manifests exist, it reports that no snapshots were audited.

Source discovery can stage new leads for review:

```bash
python scripts/daily_update.py
```

Candidate promotion is a separate human-review action. Do not automatically promote staging rows or overwrite source data.

## Evidence and data-handling principles

1. Keep the original source URL and citation with each claim.
2. Preserve the source's wording and qualification; do not upgrade a reported claim to verified status without documented review.
3. Leave missing or unknown values blank/unknown rather than converting them to zero.
4. Label computed values as derived estimates and explain their calculation.
5. Check overlap before combining cumulative reports, incident rows, or different reporting periods.
6. Minimize personal information and avoid publishing unnecessary identifying details.
7. Do not include graphic imagery, private personal data, or operational/tactical information.

Read the project's [usage and ethics guidance](docs/usage_disclaimer.md) before reusing data.

## Human review and publishing

The intended workflow is:

```text
source discovery
      ↓
staging / pending review
      ↓
source and citation review
      ↓
human decision: reject, defer, or approve
      ↓
validation and derived outputs
      ↓
reviewable feature-branch change
      ↓
human review before release
```

Automated collection is not independent verification. Factual changes, privacy-sensitive material, and public-release decisions require human review.

## Licensing

- Repository code is covered by the terms in [LICENSE](LICENSE).
- Underlying third-party data remains subject to the original publisher's terms and applicable restrictions. See [DATA_LICENSE.md](DATA_LICENSE.md) and each record's source information.
- CIVID does not claim ownership of third-party reports or their underlying data.

## Disclaimer

CIVID is a research and educational project under development. It is not an official record, a substitute for primary humanitarian reporting, or a definitive count of civilian impact. Always consult the original source and its publication context before citing or reusing a figure.
