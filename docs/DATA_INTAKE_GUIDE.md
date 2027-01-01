# Controlled aggregate data intake

**Status:** local-only acquisition workflow. No third-party raw snapshots are committed.  
**Last reviewed:** 2026-12-30

CIVID accepts only national country/year or country/indicator/period aggregate series. Community mirrors are discovery references, not authoritative publishers. Use original sources where possible and retain source-specific definitions, units, reporting periods, revisions and estimation flags.

## Supported local acquisition sources

The optional adapter in `scripts/acquire_public_aggregates.py` currently exposes:
- Pakistan national health indicator series.
- Country/year disaster-impact class aggregates.
- Country/year disaster-death indicator aggregates.
- Historical country-year conflict participation aggregates.
- Country/day public-health aggregates.
- Country/year life-expectancy aggregates.

The separate World Bank adapter is documented in [WORLD_BANK_INTAKE.md](WORLD_BANK_INTAKE.md). The source registry remains the authoritative discovery catalogue; not every registry lead has an implemented adapter.

## Run the optional adapter

Install optional dependencies:

```bash
python -m pip install -r requirements-data-intake.txt
```

List the supported source identifiers:

```bash
python scripts/acquire_public_aggregates.py --help
```

The command is **dry-run by default**: it prints the selected source metadata and performs no network request or local write. Bulk `--source all` is intentionally unsupported. Acquire one source only after checking its publisher, licence, schema and scope:

```bash
python scripts/acquire_public_aggregates.py --source hf-pak-health --execute
```

The explicit `--execute` flag writes under the Git-ignored `data/external/` directory. Downloads require valid absolute HTTPS URLs; embedded credentials, malformed hosts/ports, whitespace and unsafe redirect destinations are rejected. Retry counts and timeouts are bounded. Do not run an acquisition if the source terms or exact unit have not been reviewed. The adapter does not approve data for publication.

## Required manifest and review

For every local snapshot, preserve:
- Original publisher and source URL.
- Dataset identifier, version and retrieval timestamp.
- Licence and attribution requirements.
- Row count, exact columns and SHA-256 checksum.
- Definitions, units, country coverage and reporting period.
- Modelled/estimated/observed flags, revisions and limitations.
- Duplicate lineage and overlap review.
- Human review decision before any public aggregate export.

The intake audit checks manifest integrity and file structure. It does not verify facts, licence authenticity, comparability or publication approval.

## Strict exclusions

Reject event/incident rows, person/victim records, social-media posts, precise locations, routes, site-level operational data and country-pair or economy-group data that cannot be restricted to national aggregates. Do not infer missing values as zero or combine overlapping estimates.
