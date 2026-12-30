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

The repository is being modernized in stages. Current work focuses on schema and CSV audits, validation, provenance, reproducible aggregate outputs, and safe review workflows.

The [source coverage dashboard](output/source_coverage.html) presents the research-source catalogue with searchable domain and review-status filters, plus an aggregate-only workflow illustration. Its counts describe catalogue metadata only, not downloaded or verified datasets. See [dashboard methodology and limits](docs/SOURCE_COVERAGE_DASHBOARD.md).

- No finalized public data release is claimed.
- Automated source discovery creates review candidates; it does not verify claims.
- A script passing validation does not independently verify the underlying facts.
- Historical figures and descriptive counts require source-by-source re-audit before reuse.
- Local execution of the full test and build workflow must be confirmed before a release is considered.

See [Development status](docs/DEVELOPMENT_STATUS.md), the [public source catalogue](docs/SOURCE_CATALOG.md), and the [machine-readable dataset registry](data/reference/global_dataset_registry.json). The [controlled data intake guide](docs/DATA_INTAKE_GUIDE.md) documents local-only acquisition; downloaded files are Git-ignored and are not committed.

## Repository structure

```text
data/
  reference/       Controlled vocabularies and reference tables
  phase*/          Phase-organized research tables (legacy/local review scope)
  staging/         Candidate records awaiting human review
schema/            JSON schema definitions
scripts/           Validation, discovery, review, and aggregate-data tools
exports/           Historical local outputs; not approved for public release
output/            Generated source-coverage dashboard and visual output
docs/              Methodology, ethics, review, and development documentation
```

## Safe local checks

Run commands from the repository root:

```bash
python scripts/validate_dataset.py
python scripts/audit_staging.py
python scripts/audit_intake_manifests.py
python -m unittest discover -s tests -v
python scripts/generate_source_coverage_dashboard.py
```

The intake-manifest audit checks local snapshot checksums and CSV structure; it does not verify source accuracy or approve data.

### Export safety

The former `scripts/build_exports.py` emitted event/person/victim-level outputs and is now **disabled**. Running it fails closed without reading source tables or changing files. Existing local files under `exports/` are not deleted, rewritten, or approved for publication. Do not upload or share those legacy outputs.

CIVID public research outputs must be aggregate-only (country/year or country/indicator/period), with source provenance, licence, definitions, coverage, units, reporting periods, estimation flags, and human publication review. Missing values remain missing; overlapping estimates must not be summed without a documented method.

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
aggregate validation and derived outputs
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
