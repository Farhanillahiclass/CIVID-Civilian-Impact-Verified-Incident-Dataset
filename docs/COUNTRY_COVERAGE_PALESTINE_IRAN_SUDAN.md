# Country Coverage Review: Palestine, Iran and Sudan

**Status:** source discovery and coverage planning only  
**Last reviewed:** 2026-12-30  
**Data policy:** published national or country-year aggregates only

This review improves the catalogue for Palestine, Iran and Sudan without implying that every source contains a complete series for each country. A source is a candidate until its exact indicator, reporting period, country definition, licence, schema and provenance have been checked.

## Coverage matrix

| Source family | Palestine | Iran | Sudan | Appropriate aggregate use |
|---|---|---|---|---|
| UN OCHA / HDX HAPI | Check indicator availability | Check indicator availability | Check indicator availability | Published country-level humanitarian indicators |
| UNHCR Refugee Data | Check relevant population series and country definitions | Check origin/asylum series | Check relevant population series | Country-year refugee and asylum aggregates |
| WHO Global Health Observatory | Indicator-specific | Indicator-specific | Indicator-specific | National health indicators by year |
| World Bank WDI | Indicator-specific | Indicator-specific | Indicator-specific | Country-year development and health context |
| UNICEF Data | Indicator-specific | Indicator-specific | Indicator-specific | Published national child-wellbeing indicators |
| IOM DTM | Check country reporting | Check country reporting | Check report periods and definitions | Published national displacement summaries only |
| FAO GIEWS | Check country brief history | Check country brief history | Check country brief history | National food-security and market context |
| OCHA Financial Tracking Service | Appeal/year availability varies | Appeal/year availability varies | Appeal/year availability varies | Funding and requirements, kept separate from impact |

Country coverage must be established from each source's own records. Do not infer a zero when a country or year is absent. Palestine, Iran and Sudan must remain separate geographic entities; preserve the source's country labels and codes rather than silently substituting another jurisdiction.

## Conflict and humanitarian data are different measures

- Conflict research datasets describe source-defined conflict categories or annual aggregates. Keep each source's unit and definitions separate.
- Displacement measures describe people or populations reported under a source's definitions. Do not add them to casualty or conflict measures.
- Health indicators, food-security indicators, humanitarian needs and funding are contextual measures, not casualty counts.
- Funding pledges, commitments, contributions and requirements are distinct financial concepts. Do not label funding as assistance received or needs met without source evidence.

## Safe intake requirements

Before any source is downloaded or used:

1. Confirm the publisher and exact dataset or indicator, not just the portal homepage.
2. Read the codebook, methodology, date coverage, geographic definition and revision notes.
3. Verify the current licence, attribution and redistribution terms.
4. Confirm the schema is country-level and aggregate. Reject person-level, social-media, facility-level, precise-location and incident/event-level records from this workflow.
5. Record retrieval date, source URL, version, row count, columns and SHA-256 in a local manifest.
6. Compare overlapping sources without summing duplicate or differently defined estimates.
7. Keep the snapshot pending human review until provenance and limitations are checked.

## Current catalogue additions

Nine source candidates have been added to `data/reference/global_dataset_registry.json`. The registry now contains **50 catalogue entries**. These are not 50 downloaded datasets. All nine additions are marked `discovery_only_country_coverage_candidate`; no new downloader is enabled by this change.

Official entry points:

- [OCHA Humanitarian Data Exchange](https://data.humdata.org/)
- [HAPI documentation](https://hapi.humdata.org/docs/)
- [UNHCR Refugee Statistics](https://www.unhcr.org/refugee-statistics/)
- [WHO Global Health Observatory](https://www.who.int/data/gho)
- [World Bank Data](https://data.worldbank.org/)
- [UNICEF Data](https://data.unicef.org/)
- [IOM Displacement Tracking Matrix](https://dtm.iom.int/)
- [FAO GIEWS](https://www.fao.org/giews/)
- [OCHA Financial Tracking Service](https://fts.unocha.org/)

## Visual asset

`assets/visuals/country-coverage-palestine-iran-sudan.svg` is a non-geographic planning graphic. It contains no incident markers, operational details, identifiable people or conflict-scene imagery. It illustrates the source-review workflow, not the level of data completeness.
