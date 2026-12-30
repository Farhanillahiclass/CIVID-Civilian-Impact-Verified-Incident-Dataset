# Controlled Kaggle and Hugging Face data intake

**Status:** local-only acquisition workflow; no third-party data is committed.  
**Last reviewed:** 2026-12-30

## Dataset intake batch

The script now supports seven sources. All downloaded files stay local under the Git-ignored `data/external/` folder.

| Source | Platform | Domain and unit | Coverage stated by source | Intake treatment |
|---|---|---|---|---|
| UNHCR Refugee Population Statistics | Hugging Face: `yuiseki/unhcr-refugee-stats` | Origin country × asylum country × year | Refugee series begin in 1951; other measures begin later | Population subset only; current UNHCR terms and attribution apply. |
| Pakistan health indicators | Hugging Face: `junaid008/pak_health_indicators` | Pakistan national indicator × year | 2000–2025; 26 rows, indicator coverage varies | National-level context only; WHO-derived. |
| World Bank WDI health subset | Hugging Face: `yuiseki/worldbank-wdi` | Economy × selected health indicator × year | Snapshot 2026-10-01; WDI release covers 1960–2025 | Stream source and retain seven selected health indicators only. Includes economies/regions as defined by WDI, not necessarily sovereign countries only. |
| Asia natural-disaster yearly impact | Hugging Face: `electricsheepasia/asia-owid-natural-disasters-by-yearly-impact` | Country × year | Advertised 47 Asian countries, 1900–2025 | Aggregate impact-class counts; cite OWID and repackager. |
| Asia deaths from natural disasters | Hugging Face: `electricsheepasia/asia-owid-deaths-from-natural-disasters` | Country × year | Asian country-year series; indicator coverage varies | Separate OWID-derived measure; do not add to other disaster series. |
| UNHCR Refugee Data | Kaggle: `unitednations/refugee-data` | Country/year and country-pair/year | Historical; individual files have different periods | Annual aggregate tables only; same underlying UNHCR source as the HF mirror. |
| Global life expectancy at birth | Kaggle: `programmerrdai/global-life-expectancy-at-birth` | Country × year | World Bank WDI historical series; actual years depend on file | Extract only life expectancy indicator from the workbook; verify Kaggle card terms and upstream attribution. |

The two UNHCR mirrors are not independent evidence. The WDI Kaggle life-expectancy table is also derived from World Bank data; compare packaging/snapshots, not independent source confirmation. The two disaster tables both derive from Our World in Data and describe different measures.

## Run locally

From the repository root:

```bash
python -m pip install -r requirements-data-intake.txt
python scripts/acquire_public_aggregates.py --source hf-unhcr
python scripts/acquire_public_aggregates.py --source hf-pak-health
python scripts/acquire_public_aggregates.py --source hf-wdi-health
python scripts/acquire_public_aggregates.py --source hf-asia-disasters
python scripts/acquire_public_aggregates.py --source hf-asia-disaster-deaths
python scripts/acquire_public_aggregates.py --source kaggle-unhcr
python scripts/acquire_public_aggregates.py --source kaggle-life-expectancy
```

To attempt all seven supported sources:

```bash
python scripts/acquire_public_aggregates.py --source all
```

The WDI health subset streams the large WDI release and retains only seven selected indicator codes. This can take time and needs a stable connection. Hugging Face public datasets normally do not require a token. Kaggle requires approved account credentials and acceptance of terms where required. Never place API tokens in this repository, scripts, notebooks, screenshots or commits.

## Local file status

Run this one command from the repository root in Git Bash:

```bash
bash scripts/check_local_data_status.sh
```

It reports the local branch and worktree, lists downloaded files, reads intake manifests, shows checksums/status values, and checks that the external-data ignore rule is active. It reports local presence only; a file's presence does not mean it has passed source, licence or quality review.


Verify manifest integrity and CSV structure without displaying dataset values:

```bash
python scripts/audit_intake_manifests.py
```

The audit checks that each manifest points to a file inside `data/external/`, validates the SHA-256 checksum, checks the declared row count and normalized header, rejects duplicate normalized column names, and detects CSV rows whose field count differs from the header. It is a structural/integrity check only; it does not approve a source, licence, definition or dataset. If no manifests exist locally, the command exits non-zero and reports that no snapshots were audited.

## Output and verification

- Files are written under `data/external/`, which is Git-ignored.
- Each output receives a JSON manifest with source ID, source URL, retrieval time, row/column metadata and SHA-256.
- The schema gate requires annual and country/economy keys, and rejects personal/contact fields, precise coordinates, and event-level identifiers or dates.
- The script does not transform canonical CIVID event/source CSV files.
- No third-party data files are uploaded to GitHub by the script.

## Source limitations

- UNHCR mirrors are snapshots of the same public UNHCR statistics source. Historical values can be revised.
- The Pakistan health table is a small national-level WHO GHO selection, not a global health dataset.
- The WDI release contains many economies and indicators; this script filters to seven health-related indicator codes. Preserve indicator definitions and distinguish country from regional aggregates.
- The Asia disaster tables are OWID repackagings. They are not global disaster coverage and should not be treated as EM-DAT records.
- The Kaggle life-expectancy file is a World Bank-derived mirror. Verify the current Kaggle dataset card and terms before use.
- EM-DAT access is separate and registration/terms-controlled; this script does not download EM-DAT.
- Do not sum health indicators, displacement counts, disaster impacts and conflict estimates together.
- No conflict event-level files are acquired by this script. Conflict analysis should use reviewed country/year aggregates and never expose precise incident locations or operational detail.

## Primary references

- UNHCR dataset terms: https://www.unhcr.org/what-we-do/data-and-publications/data-and-statistics/terms-use-datasets
- UNHCR Hugging Face snapshot: https://huggingface.co/datasets/yuiseki/unhcr-refugee-stats
- WHO Global Health Observatory: https://www.who.int/data/gho
- Pakistan WHO-derived Hugging Face table: https://huggingface.co/datasets/junaid008/pak_health_indicators
- World Bank WDI Hugging Face release: https://huggingface.co/datasets/yuiseki/worldbank-wdi
- Asia OWID disaster impact: https://huggingface.co/datasets/electricsheepasia/asia-owid-natural-disasters-by-yearly-impact
- Asia OWID disaster deaths: https://huggingface.co/datasets/electricsheepasia/asia-owid-deaths-from-natural-disasters
- Kaggle UNHCR Refugee Data: https://www.kaggle.com/datasets/unitednations/refugee-data
- Kaggle global life expectancy: https://www.kaggle.com/datasets/programmerrdai/global-life-expectancy-at-birth
- EM-DAT access conditions: https://doc.emdat.be/docs/data-accessibility/


## Global and regional source expansion (discovery-only)

The registry now includes additional official sources to improve geographic coverage. These are catalogue candidates only: **no new downloader is enabled and no rows are imported automatically**.

| Region / scope | Official source | Potential country-year content | Current status |
|---|---|---|---|
| Global | UNHCR Refugee Data Portal API | Refugee population, asylum applications/decisions, solutions and selected IDMC/UNRWA series; coverage varies by series | Review each series metadata, terms and dimensions before use. |
| Global | WHO Global Health Observatory API | Country-level health indicators by year | Select indicators individually; review definitions, missingness and WHO terms. |
| Africa | African Development Bank Statistical Data Portal / Africa Information Highway | Economic, social and development indicators | Select specific datasets and verify their licences and country coverage. |
| Europe | Eurostat Statistics / SDMX APIs | European country-level statistical series | Preserve dataset codes, dimensions, revision dates and extraction timestamps. |
| Asia-Pacific | Asian Development Bank Key Indicators Database / Data Library | Economic, social and SDG indicators for member economies | Respect API rate limits; verify whether each geography is a country or economy. |
| Latin America & Caribbean | ECLAC CEPALSTAT Open Data API | Demographic, social, economic and environmental indicators | Retain indicator-level sources, notes and country/year coverage. |
| Global humanitarian funding | OCHA Financial Tracking Service | Reported humanitarian funding and appeal requirements by situation/country and time | Funding is contextual information, not a measure of civilian harm or needs met. |

### Geographic coverage notes

- Africa, Europe, Asia-Pacific and Latin America/Caribbean now have named regional statistical sources in the registry.
- Middle East, North America and Oceania are not represented by a dedicated new regional portal in this batch. Global UNHCR, WHO and other global series may include countries in those regions, but country-level coverage must be checked per indicator and year; do not claim complete regional coverage.
- Regional organisations may publish economy groupings, territories or regional totals. Keep those distinct from sovereign-country records and do not silently convert them.
- Global sources and regional sources can overlap. They are not independent corroboration when they reuse the same upstream series.

### Safe acquisition policy for this batch

1. Keep all additions at `discovery_only` or `pending_review` until exact datasets, terms, definitions and schema are checked.
2. Prefer official API/portal records over community mirrors when both expose the same upstream data.
3. Restrict any future intake to published country/economy-year aggregates. Do not ingest person-level records, social posts, exact coordinates or event-level conflict details.
4. Preserve publisher, original source, dataset/indicator code, unit, geographic definition, year range, revision date, retrieval timestamp, licence and checksum.
5. Do not combine funding, health, displacement, disaster and conflict measures into a single total. Unknown and missing values are not zero.

### Official documentation references

- UNHCR Data API: https://refugeedata.unhcr.org/en/documentation/technical-reference/api/
- WHO Global Health Observatory API: https://www.who.int/data/gho/info/gho-odata-api
- African Development Bank Statistical Data Portal: https://dataportal.opendataforafrica.org/
- Eurostat API introduction: https://ec.europa.eu/eurostat/en/web/user-guides/data-browser/api-data-access/api-introduction
- ADB Key Indicators Database API: https://kidb.adb.org/api
- CEPALSTAT Open Data/API: https://statistics.cepal.org/portal/cepalstat/open-data.html?lang=en
- OCHA Financial Tracking Service: https://fts.unocha.org/


## Additional regional coverage: Arab States, Pacific and North America

A second discovery pass adds sources for geographic gaps. These remain catalogue-only candidates and are **not enabled for automatic downloads**.

| Region / scope | Source | Potential coverage | Intake boundary |
|---|---|---|---|
| Arab States / Western Asia | UN ESCWA datasets through the Arab Development Portal API | Published demographic, social, economic, health and environment series for Arab countries; individual datasets vary | National country-year aggregates only; exclude detailed demographic disaggregation from CIVID intake. |
| Pacific / Oceania | Pacific Community Pacific Data Hub .Stat API | Pacific Island countries and territories, depending on dataflow | Select individual dataflows and verify terms, definitions and country coverage. |
| North America — Canada | Statistics Canada Web Data Service | National Canadian statistical tables and time series | Use aggregate national tables only; preserve table/vector identifiers. |
| North America — United States | U.S. Census Bureau International Database API | More than 200 countries/areas in global demographic series; API key required | Use total-population annual aggregates only; do not use age/sex detail in this intake. |
| Global cross-region | UN World Population Prospects 2024 | 237 countries or areas; estimates and projections | Keep observed estimates and projections clearly separated; use total population only. |

### Coverage is not the same as completeness

The catalogue now identifies sources relevant to Africa, Europe, Asia-Pacific/Pacific Islands, Arab States/Western Asia, Latin America and the Caribbean, and selected North American national statistics. Global UN sources provide additional cross-region series. This does **not** mean every country, territory, year or indicator is covered. Mexico is within the CEPALSTAT regional scope; country coverage still needs to be checked at indicator level. No regional portal should be treated as a substitute for source-specific metadata.

### Additional official references

- UN ESCWA / Arab Development Portal API example and dataset metadata: https://data.arabdevelopmentportal.org/
- Pacific Data Hub .Stat API interface: https://docs.pacificdata.org/dotstat/api/interface
- Statistics Canada Web Data Service: https://www.statcan.gc.ca/en/microdata/api
- U.S. Census International Database API: https://www.census.gov/data/developers/data-sets/international-database.html
- UN World Population Prospects 2024: https://population.un.org/wpp


## Historical conflict, disaster and health expansion (1900–2026)

The catalogue and local intake script have been expanded for safe, non-operational aggregate research. This is **not a complete global event register**. There is no single consistent source covering every country and every year from 1900 through 2026.

### Historical conflict coverage

| Dataset | Period | Unit | Treatment |
|---|---:|---|---|
| H-DATA Historical Conflict Dataset — country-year | 1816–1945 | Country-year participation indicators | Download only the country-year table; do not acquire war-level or incident-level extracts. |
| PRIO Battle Deaths historical series | 1900–2008 | Conflict-year aggregate | Historical annual conflict aggregate; preserve its coding/version limitations. |
| UCDP/PRIO Armed Conflict Dataset 26.1 | 1946–2025 | Conflict-year | Annual conflict-level summaries only. |
| UCDP Country-Year Organized Violence Dataset 26.1 | 1989–2025 | Country-year | Country-level annual aggregates only. |
| UCDP Battle-Related Deaths Dataset 26.1 — conflict level | 1989–2023 | Conflict-year aggregate | Conflict-level annual summary only. |

These sources overlap and use different definitions. Do not add their counts together. H-DATA helps cover the pre-1946 period; PRIO extends historical battle-death estimates back to 1900; UCDP/PRIO provides later annual series. **2026 is not a complete historical year**: any 2026 observations must be labelled provisional, dated, and kept separate from final annual statistics. Current UCDP yearly releases listed here end in 2025.

### Regions and country coverage

Use neutral geographic and political categories rather than labelling a conflict as religious based on the population. The catalogue is intended to support country/territory-year coverage checks for Palestine, Israel, Lebanon, Iran, Iraq, Kuwait, Gulf states, Pakistan, Afghanistan, other Arab countries, Africa, Europe, the Americas and other regions. Historical state borders, names and country codes change over time; preserve source identifiers and do not silently map historical polities to modern countries.

### Natural disasters

| Dataset | Period | Unit | Treatment |
|---|---:|---|---|
| EM-DAT / HDX Country Profiles | 1900–present; exact series coverage varies | Country × disaster type × year | Annual aggregates only; check EM-DAT/HDX reuse terms and attribution. |
| Existing Asia OWID disaster impact/deaths candidates | Source-specific, mostly historical through recent years | Country-year | Regional OWID-derived measures only; not global disaster coverage. |

EM-DAT public data requires registration for non-commercial use; the archive carries CC BY-NC-ND 4.0 terms. HDX Country Profiles provide annual country-level aggregates and are a safer fit for this aggregate intake, subject to terms and provenance review.

### Health and COVID-19

| Dataset | Period | Unit | Treatment |
|---|---:|---|---|
| OWID COVID-19 compact dataset | 2020 onward; latest reporting varies | Country-day | Country/territory daily totals only; discard OWID world/region aggregates. |
| WHO COVID-19 Dashboard downloads | 2020 onward; reporting cadence varies | Country-date aggregate | Preserve reporting dates and weekly/daily reporting differences. |
| WHO GHO and World Bank WDI | Indicator-specific historical series | Country-indicator-year | Select indicators individually and retain metadata/definitions. |

OWID's older GitHub repository is archived and no longer updated; its current data catalogue is the preferred entry point. WHO reporting changed from daily to weekly in many places, so apparent drops or gaps must not be interpreted as zero incidence.

### Local storage — keep downloads on the CIVID drive

The intake script now sets these cache locations relative to the repository root before loading Hugging Face or Kaggle libraries:

- Downloaded, reviewed source snapshots: `data/external/`
- Hugging Face cache: `.cache/huggingface/`
- KaggleHub cache: `.cache/kagglehub/`
- General application cache: `.cache/`

All of `.cache/` and `data/external/` must remain Git-ignored. The script does not save these datasets under the Windows user profile's C: cache when run normally from the CIVID repository. Python packages installed by pip/conda may still reside in the active environment (often C:); that is separate from dataset storage.

### Current local download commands

Run from the CIVID repository root in Git Bash:

```bash
python scripts/acquire_public_aggregates.py --source hcd-country-year
python scripts/acquire_public_aggregates.py --source owid-covid
```

The existing seven-source intake options remain available. Use `--source all` only when you want to retry all supported sources; it may take time and some sources may still fail or require separate credentials. Never interpret a successful download as verification. Review the generated manifest, checksum, source licence, year coverage, units, missingness and country identifiers before using data.

### Explicit exclusions

- No georeferenced conflict incident/event files, tactical details, precise incident locations, person-level victim records, social-media posts or raw images are downloaded by this workflow.
- The UCDP GED incident-level product is excluded from CIVID's public intake scope; use reviewed country-year/conflict-year aggregates instead.
- EM-DAT event-level data remains registration/terms-controlled and is not automatically downloaded.
- Do not classify conflicts by assumed religion or ethnicity. Use documented conflict categories, geography and source-defined parties.
- Do not merge conflicts, disaster impacts, displacement, disease and funding into a single casualty/impact total.

### Additional primary references

- H-DATA historical conflict country-year dataset: https://www.su.se/english/research/research-catalogue/research-projects/6/h-data--/datasets
- PRIO Battle Deaths Dataset: https://www.prio.org/data/1
- UCDP Dataset Download Center and codebooks: https://ucdp.uu.se/downloads/
- EM-DAT access and HDX country profile documentation: https://doc.emdat.be/docs/data-accessibility/
- OWID COVID-19 current compact dataset and documentation: https://catalog.ourworldindata.org/garden/covid/latest/compact/compact.csv
- WHO COVID-19 Dashboard: https://data.who.int/dashboards/covid19/about


### OWID COVID endpoint compatibility note (2026-12-30)

The live OWID compact catalogue endpoint has changed its exported schema and no longer matches the legacy wide CSV contract expected by this intake adapter. To avoid silently misreading or dropping columns, the automated adapter now uses OWID's documented stable historical CSV URL:

`https://covid.ourworldindata.org/data/owid-covid-data.csv`

**Important limitation:** the legacy OWID GitHub dataset was last updated on 2024-08-19. This adapter therefore provides a historical COVID series through that archived snapshot, not a complete 2025–2026 feed. The newer OWID catalogue and WHO dashboard remain discovery-only until their current schema, reporting cadence, source metadata and reuse terms are validated. The adapter continues to require `iso_code`, `location` and `date`, and filters out OWID regional/world aggregates.

### H-DATA HTTPS certificate troubleshooting

The H-DATA downloader now uses the operating system certificate trust store through the `truststore` package, while keeping normal TLS certificate verification enabled. Install the updated optional dependencies before retrying:

```bash
python -m pip install -r requirements-data-intake.txt
```

If the HTTPS request still fails with a self-signed certificate error, do not disable certificate verification or use an insecure download. The machine's trusted root certificate configuration may need to be corrected by its administrator; keep the source pending until a verified HTTPS download is possible.


## Multi-source historical coverage plan (1900–2026)

CIVID will build a harmonised research index from several independently documented datasets. The objective is broad temporal and geographic coverage, not a claim that every source observes every country or conflict.

| Timeline | Candidate source family | Intended aggregate unit | Key limitation |
|---|---|---|---|
| 1900–1945 | H-DATA country-year + PRIO historical series | Country-year participation and conflict-year historical estimates, stored separately | Different concepts and coding; no direct row-level equivalence |
| 1946–1988 | UCDP/PRIO Armed Conflict + PRIO overlap where available | Conflict-year aggregates | Source definitions and thresholds differ |
| 1989–2008 | UCDP/PRIO + UCDP country-year + PRIO historical overlap | Conflict-year and country-year aggregates | Keep products separate; do not add overlapping estimates |
| 2009–2025 | Latest UCDP country-year/conflict-year releases and separately reviewed official aggregate sources | Country-year and conflict-year aggregates | Availability and finality vary by product |
| 2026 | Only dated releases explicitly covering 2026 | Provisional country-year or conflict-year aggregates | Incomplete year; never label complete or compare as final |

### How datasets will be combined

1. Keep an immutable source snapshot and its manifest in the local, Git-ignored `data/external/` directory.
2. Create a source-specific staging table; do not directly append unlike schemas into one canonical table.
3. Standardise country identifiers with time-aware reference mappings. Preserve historical country names, predecessor/successor notes and the original source code.
4. Preserve each source's original unit, definition, estimate type, uncertainty, reporting period, version, licence and retrieval date.
5. Compare overlaps using source IDs and documented matching rules. Never sum overlapping conflict estimates or treat duplicate mirrors as independent confirmation.
6. Publish a harmonised index only after schema, licence, provenance, temporal coverage and human-review checks pass. Missing values remain missing, not zero.

### Geographic scope

The country/territory coverage review will include the Levant (including Palestine, Israel and Lebanon), Iran, Iraq, Kuwait and other Gulf states, Pakistan and Afghanistan, other Arab states, and countries across Africa, Europe, the Americas and Asia-Pacific. This is a geographic research scope, not a religious classification. Each source's historical political entities and country-code conventions must be preserved. No country or conflict is labelled religious solely because a population or party is Muslim.

### Current acquisition errors and handling

- H-DATA's CSV contains bytes that are not valid UTF-8. The intake adapter now tries UTF-8 with BOM, Windows-1252, then ISO-8859-1/Latin-1, and records the selected decoding in console output. It does not discard or silently replace undecodable bytes.
- OWID's latest attempt failed at DNS resolution (`getaddrinfo failed`). This is a network/name-resolution failure, not evidence that the data schema or endpoint is invalid. Retry when DNS/network access is restored.
- Neither error should create a success manifest. Existing local snapshots remain untouched.


## Priority country coverage review: Palestine, Iran and Sudan

![CIVID priority country coverage infographic](assets/country-coverage-focus.svg)

The next country-focused research pass prioritises **Palestine, Iran and Sudan**. This is a coverage-planning priority, not a claim that the current registry or local snapshots contain complete records for these places. Each indicator must be checked independently for country/territory definition, reporting years, unit, source mandate, licence and missingness.

| Priority | Candidate source families | Review requirements |
|---|---|---|
| Palestine | OCHA/HDX published humanitarian needs and population aggregates; UNRWA published Palestine refugee aggregates; World Bank country-year indicators where available | Keep UNRWA and UNHCR mandates separate. UNHCR refugee statistics do not include Palestine refugees under UNRWA's mandate in UNRWA areas of operation. Preserve territorial naming and source geography. |
| Iran | UNHCR population statistics; World Bank country-year indicators; OCHA/HDX humanitarian context where published | Confirm each indicator's country/year coverage. A missing humanitarian response plan or series is not zero impact. |
| Sudan | OCHA/HDX humanitarian needs and population aggregates; IOM DTM published displacement aggregates; UNHCR population statistics; World Bank country-year indicators | Use national or broad administrative aggregates only after privacy and terms review. Exclude site-level operational details, access/security coordinates and movement routes. |

### Official discovery references

- UNHCR Refugee Data Finder and published API descriptions: https://www.unhcr.org/refugee-statistics/ and https://www.unhcr.org/refugee-statistics/insights/explainers/forcibly-displaced-api.html
- OCHA humanitarian data services and HDX: https://www.unocha.org/ocha-digital-services and https://data.humdata.org/
- World Bank indicator catalogue and API: https://data.worldbank.org/ and https://api.worldbank.org/
- OCHA Financial Tracking Service: https://fts.unocha.org/

These are source families, not four new independent datasets per country. Registry entries that point to mirrors of the same upstream source must retain shared lineage and must not be counted as independent corroboration. Country-specific downloads remain disabled until exact dataset records, licence terms, schemas and safe aggregation levels are reviewed.

### Visual materials

CIVID visuals should be non-identifying and derived from reviewed aggregate data: year trends, indicator coverage matrices, broad country-level maps and source-provenance diagrams. Every visual must show its source, retrieval/version date, unit and missing-data caveat. Do not add raw conflict-scene photos, identifiable people, graphic imagery, exact incident locations, access/security coordinates or operational movement imagery. Where an approved public image is genuinely necessary, verify its licence and attribution before inclusion; otherwise prefer charts and diagrams.
