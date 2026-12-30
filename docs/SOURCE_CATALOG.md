# CIVID public source catalogue

**Status:** aggregate discovery leads only.  
**Canonical source:** [global_dataset_registry.json](../data/reference/global_dataset_registry.json)

The registry is the single source of truth for the public catalogue. Browse all records in the [domain-organized dataset catalogue index](DATASET_CATALOG_INDEX.md); regenerate it with `python scripts/generate_dataset_catalog_index.py`. CI checks that the index exactly matches the canonical registry; it is a navigational view, not a second source of truth. It currently contains 153 records: 119 UN SDG indicator-family leads plus 34 other source records after consolidation of three repeated portal aliases. These are catalogue records, not downloaded files or verified datasets.

## UN Sustainable Development Goal indicator families

CIVID indexes 119 indicator families from the official UN Global SDG Indicators Database. They cover national context such as health, food security, education, livelihoods, public services, displacement-related context, disaster resilience, environment and governance.

The 119 entries all point to the same official database and are not 119 independent sources. The exact data series, reporting country, years, units, custodian agencies, methodology and reuse conditions must be checked individually. See the [complete indicator-family index](SDG_INDICATOR_CATALOG.md), the [official SDG database](https://unstats.un.org/sdgs/indicators/database/) and the [official metadata repository](https://unstats.un.org/sdgs/metadata/).

## Other source families

The remaining catalogue records cover public aggregate series from:
- National health and population statistics.
- Refugee and displacement population aggregates.
- Country-level humanitarian needs and funding context.
- National disaster-impact summaries.
- UN Sustainable Development Goal (SDG) national indicator series, education, labour, food-security and development indicators.
- Country-year historical and contemporary conflict-impact indicators where the unit is explicitly aggregate.

Use the registry's unit, coverage, status, licence and intake-scope fields. Preserve each publisher's definitions, reporting period, units, estimate/model flags, revisions and source attribution.

## Excluded material

CIVID's public intake does not accept event-level or incident-level datasets, person/victim records, social-media posts, precise locations, routes, site-level operational data, or source products whose unit is not clearly a national aggregate time series. Do not add a source merely because it appears in a catalogue or community mirror.

## Intake requirements

Before acquiring a source:
1. Confirm that the exact product is a national country/year or country/indicator/period aggregate.
2. Verify the original publisher, source URL, version and reporting period.
3. Review the dataset-specific licence and attribution requirements.
4. Record definitions, units, coverage, estimation flags and revisions.
5. Check duplicate lineage and overlap with other series.
6. Keep the downloaded snapshot local and Git-ignored.
7. Require documented human review before any public export.

See [controlled data intake](DATA_INTAKE_GUIDE.md), [aggregate export gate](AGGREGATE_EXPORT_GATE.md) and [source coverage dashboard](SOURCE_COVERAGE_DASHBOARD.md).
