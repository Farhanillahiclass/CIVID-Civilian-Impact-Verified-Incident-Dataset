# UNHCR Refugee Data Finder — source and reuse review

**Review date:** 2026-12-30  
**CIVID status:** source-specific review guidance only; no UNHCR snapshot is approved or promoted by this document.

## Why this review exists

The local inventory previously reported two files under the `kaggle-unhcr` dataset ID:

- `persons_of_concern.csv`
- `time_series.csv`

The inventory showed `publisher: null` for those manifests. That means the local provenance record does not yet identify the publisher. The filenames and row counts do not prove that the contents are person-level or safely aggregated. Keep both snapshots pending human review until their exact Kaggle dataset page, upstream source series, extraction date, field definitions and licence lineage are confirmed.

## Official UNHCR source evidence

The official [UNHCR Refugee Data Finder API documentation](https://refugeedata.unhcr.org/en/documentation/technical-reference/api/) describes a read-only API for data and metadata published on the portal. The documented API is open without an account or API key, returns JSON for queries and CSV for downloads, and applies request limits. The documentation recommends downloading a complete data series through its export endpoint rather than repeatedly paging through results.

The API documentation also states that the service is not intended to be a high-availability backend, continuous high-volume extraction service, or data backend for third-party products and dashboards. CIVID must therefore not build its public dashboard around live UNHCR API calls. Any research snapshot must be obtained under the documented fair-use rules and kept local until the source-specific review is complete.

The official [UNHCR dataset terms of use](https://www.unhcr.org/terms-use-datasets) state that, except where otherwise provided, datasets in the Refugee Population Statistics Database are under CC BY 4.0 with supplemental terms. They require attribution to the **UNHCR Refugee Population Statistics Database** and a link to the terms when sharing access. The terms also warn that some datasets and indicators are supplied by third parties and may have different reuse or redistribution restrictions. A general CC BY statement must not be assumed to clear every underlying source.

The [UNHCR methodology page on data content and structure](https://www.unhcr.org/refugee-statistics/methodology/data-content) describes multiple data families, including end-year population stocks, solutions flows, IDMC displacement figures, UNRWA data and demographic data. The data structure includes year, population type, country/territory of asylum and country/territory of origin dimensions. These dimensions are not interchangeable.

## CIVID's safe aggregate boundary

CIVID's public workflow is limited to national country/year or country/indicator/period aggregates.

For any UNHCR-derived snapshot:

1. Confirm whether the file is a direct UNHCR export or a Kaggle/community repackaging.
2. Record the exact upstream series, source URL, retrieval date, publisher and licence terms in its manifest.
3. Review the actual CSV header and codebook. The phrase "persons of concern" can describe a population count; it does not, by itself, establish whether the file contains individual records.
4. Keep only a defensible national aggregate with one clearly defined country dimension and reporting period.
5. Exclude country-of-origin/country-of-asylum pair observations, individual records, demographic microdata, subnational fields, free text and precise locations from CIVID's public aggregate workflow.
6. Preserve stock versus flow definitions, population type, estimation notes, reporting period, missingness and revisions. Do not add unlike population categories or overlapping estimates.
7. Keep the snapshot pending human review. A checksum, row count or clean column-name scan does not establish accuracy, legal permission or publication approval.

The local inventory's schema-name screen is only a triage aid. A warning requires review; no warning is not a clearance.

## Dashboard and map decision

Do not show UNHCR figures on a CIVID country map until a specific series has passed source, licence, schema, definition, coverage, comparability and human publication review. Any future map must show only country-level aggregate values and must not expose country-pair, subnational or person-level detail.

Do not use UNHCR's name or emblem in a way that implies endorsement or affiliation. The dataset terms reserve the UNHCR name and emblem and prohibit implying endorsement.

## Review outcome

**Current decision: pending.** The local Kaggle UNHCR manifests need source and publisher metadata, exact series lineage, licence review and schema review. No adapter expansion, public chart, map or publication approval is implied by this document.
