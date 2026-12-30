# UN SDG API feasibility and licensing gate

**Review date:** 2026-12-30  
**Current CIVID registry state:** 119 SDG indicator-family discovery leads; all remain discovery-only.

## Executive decision

The UN SDG Global Database has official API and SDMX documentation, so a technical path exists for metadata and data retrieval. However, this review does **not** establish that the UNdata website's reuse terms automatically govern the separate SDG Global Database API. CIVID therefore keeps all 119 indicator-family records in discovery-only status and does not bulk-download or redistribute their observations until the exact service and custodian terms are confirmed.

This is a deliberate licensing and provenance gate, not a technical limitation or a claim that the data are unavailable.

## Official technical evidence

1. The [UN Statistics Division SDG API Swagger page](https://unstats.un.org/SDGAPI/swagger/) describes an API for official SDG data reported by custodian agencies. The [published Swagger specification](https://unstats.un.org/SDGAPI/swagger/v1/swagger.json) describes endpoints for goals, indicators, series, geographies, dimensions and observations.
2. The [IAEG-SDGs SDMX working-group page](https://unstats.un.org/sdgs/iaeg-sdgs/sdmx-working-group/) states that the SDG Global Database is available through the UNSD SDMX Web Service and links to the SDMX data and metadata API manuals. It reports SDG DSD v1.27 released on 16 December 2026.
3. The [SDMX-SDGs API manual](https://unstats.un.org/sdgs/files/SDMX_SDG_API_MANUAL.pdf) documents the dataflow and the structure of SDMX queries. It is an older technical manual, so any implementation must confirm current endpoint/version details against the live Swagger specification.

## Licensing distinction

The [UNdata conditions of use](https://data.un.org/Host.aspx?Content=UNdataUse) say data and metadata provided on the UNdata website may be copied, duplicated and further distributed provided UNdata is cited. That page describes the UNdata service. The SDG Global Database/API is documented separately by UNSD.

CIVID will not assume that the UNdata website terms automatically apply to every SDG API endpoint, every custodian-agency series or every underlying source. Before acquisition or redistribution, record and review:

- The terms applicable to the exact SDG API service and endpoint.
- The custodian agency and underlying source for each series.
- Any source-specific licence, attribution and redistribution conditions.
- Whether the values are country-reported, adjusted, estimated, modelled or otherwise transformed.
- Indicator and series definitions, units, dimensions, disaggregations and footnotes.
- Country/time coverage, revision history, release date and update frequency.
- Whether a series overlaps with another source already in the CIVID registry.

## Meaning of the 119 registry entries

The 119 entries are distinct indicator-family discovery leads that point to one official SDG database landing page. They are not 119 downloaded files, independent publishers or verified data releases.

One indicator can have multiple series codes, disaggregations, countries and time periods. Those are not interchangeable observations. A future acquisition adapter must preserve the full series key and source attributes rather than flattening or summing unlike series.

## Requirements before an SDG adapter can be approved

A future adapter must:

1. Use the current official HTTPS API/SDMX endpoint and bounded response/retry controls.
2. Discover and validate series codes against the current official metadata.
3. Keep indicator, series, geography, period, unit, dimension and attribute metadata intact.
4. Reject global/regional aggregates when the target contract requires national country observations.
5. Preserve observation status, source, footnotes, estimation/adjustment flags and revision context.
6. Save snapshots only under the local Git-ignored `data/external/` directory with checksum/provenance manifests.
7. Keep every snapshot in pending human review; no automatic approval or public export.
8. Pass source-specific licence and overlap review before reuse or publication.

## Current action

- Keep the 119 SDG records as discovery-only catalogue metadata.
- Keep their licence notes flagged for source-specific review.
- Do not count them as downloaded datasets.
- Do not change their workflow status merely because an API exists.
- Revisit the adapter only after service-specific reuse terms and current metadata behaviour are verified.

