# Global conflict, health and disaster data catalogue

**Status:** source discovery and intake planning only  
**Reviewed:** 2026-12-30  
**Coverage ambition:** worldwide, with historical coverage where the original source supports it. This is not a claim of complete country, year or event coverage.

## Purpose and separation

CIVID research is expanding to three related but distinct domains:

1. Conflict and civilian impact.
2. Public health and humanitarian health context.
3. Natural hazards and disaster impact.

These domains must remain separate in storage, definitions, charts and exports. Do not add conflict deaths, disease deaths and disaster deaths into one combined total. A country-year health indicator is not an incident record. A disaster event is not a conflict event.

Public geographic views should use country or suitably broad administrative aggregation. Do not expose exact coordinates, small settlements, personal-level records, social-media handles, private health information, or sensitive free text.

## A. Conflict and civilian impact

| Candidate | Platform / original publisher | Coverage and unit | Licence / provenance status | CIVID intake decision |
|---|---|---|---|---|
| UCDP Georeferenced Event Dataset (GED) Global 26.1 | Official UCDP | Global event-level organised-violence records, 1989–2025 | Official source and codebook available; UCDP states CC BY 4.0 and citation requirements. | **Priority source.** Obtain official release, preserve codebook/version and source IDs. Public outputs only at country or broad admin level; do not publish village-level coordinates. |
| UCDP/PRIO Armed Conflict Dataset 26.1 | Official UCDP / PRIO | Global conflict-year, 1946–2025 | Official release and codebook; distinct unit from GED. | **Priority source.** Keep conflict-year records in their own collection. Never count them as GED events. |
| UCDP One-sided Violence / Non-state Conflict / Dyadic datasets | Official UCDP | Global actor-year, conflict-year or dyad-year series; check each codebook | Official source; release-specific citation and terms must be retained. | **Priority secondary series.** Separate tables by dataset and unit. |
| COW War Data | Kaggle mirror of Correlates of War material | Kaggle listing describes historical war data from 1816–2007; unit and included COW release need confirmation. | Community mirror; uploader licence and upstream COW terms must be checked. | **Discovery lead only.** Prefer original COW release and codebook. No direct import from mirror. |
| ACLED African Conflicts 1997–2017 | Kaggle community copy derived from ACLED | Regional event data; categories and geographic precision require original codebook. | ACLED access/reuse restrictions may apply; Kaggle listing alone is not permission to redistribute. | **Blocked pending permission.** Do not download or redistribute without explicit upstream permission. |
| Global War & Battle Deaths 1946–2025 | Kaggle community summary | Advertised global historical summary; unclear aggregation and source lineage. | Upstream data, methodology and licence not yet independently verified. | **Low-confidence comparison lead only.** Never treat battle deaths as civilian deaths. |
| Pakistan conflict events | Hugging Face community dataset derived from UCDP GED 26.1 | Pakistan subset, advertised 1989–2025 | Dataset card declares CC BY 4.0 and UCDP provenance; derivative mirror, not independent evidence. | **Schema/coverage comparison only.** Canonical source remains official UCDP. |
| Global armed-conflict events | Kaggle community dataset | Advertised GED-derived event collection; verify its exact release, transformations and geographic fields. | Community mirror; upstream provenance and licence need checking. | **Discovery lead only.** No duplicate row import if it mirrors UCDP. |

Official references:
- UCDP downloads: https://ucdp.uu.se/downloads/
- PRIO data: https://www.prio.org/data/
- Correlates of War: https://correlatesofwar.org/
- ACLED: https://acleddata.com/

## B. Public health and humanitarian health

| Candidate | Platform / original publisher | Coverage and unit | Licence / provenance status | CIVID intake decision |
|---|---|---|---|---|
| WHO Global Health Observatory (GHO) | Official WHO API | Global country/indicator/year series; indicators have different time coverage and definitions. | Use WHO's current API/data terms and indicator metadata; do not assume one blanket licence for every series. | **Priority source.** Country-year aggregate indicators only; store indicator code, unit, estimation status and source update date. |
| World Bank World Development Indicators / health indicators | Official World Bank | Global country-year indicators; many series extend back decades. | Review each indicator's metadata, source attribution and current reuse terms. | **Priority source.** Keep each indicator and unit separate; do not infer individual health outcomes. |
| WHO health indicators for Pakistan | Hugging Face community repackaging of WHO GHO | Pakistan, annual rows advertised for 2000–2025; 52 selected series. | Dataset card declares CC BY 4.0 and cites WHO GHO API; derivative selection/pivot. | **Validation lead only.** Compare against WHO original API; not global coverage. |
| World Bank health indicators for Pakistan | Hugging Face repackaging of World Bank/HDX data | Pakistan country-year indicator records; advertised 1960–2025. | Dataset card identifies World Bank Group/HDX; verify the underlying indicator terms and exact source files. | **Validation lead only.** Do not assume this is a global dataset. |
| WHO health series repackaged for Asian countries | Hugging Face Electric Sheep Asia collections | Indicator-specific country/year series; geographic coverage varies by dataset. | Cards report CC BY 4.0 for some series and cite WHO; confirm each card and original WHO source separately. | **Discovery only.** Prefer direct WHO data; retain the individual indicator code and metadata. |
| Health-related humanitarian indicators | HDX / WHO / UNICEF / World Bank | Country-level health-system, nutrition, WASH, immunisation and health-emergency context; source-specific coverage. | Dataset-specific terms and metadata required. | **Priority source family.** Use aggregated, non-identifying indicators only. |

Official references:
- WHO GHO: https://www.who.int/data/gho
- WHO GHO API: https://ghoapi.azureedge.net/api/
- World Bank Data: https://data.worldbank.org/
- Humanitarian Data Exchange: https://data.humdata.org/

## C. Natural hazards and disasters

| Candidate | Platform / original publisher | Coverage and unit | Licence / provenance status | CIVID intake decision |
|---|---|---|---|---|
| EM-DAT International Disaster Database | Official CRED / UCLouvain | Global country-level disaster records from 1900 to present; natural and technological disasters. | Open access for non-commercial use under EM-DAT conditions; registration/access and citation requirements apply. Not a conflict database. | **Priority source.** Obtain through authorised portal or approved HDX aggregates. Store country/year and hazard type; preserve missing values and reporting thresholds. |
| EM-DAT country profiles | Hugging Face repackaging of HDX/CRED | Country/year/hazard-subtype aggregates; separate country collections are published. | Some cards report hdx-other, not a standard open licence. Check EM-DAT/HDX terms before reuse. | **Comparison only until terms confirmed.** Prefer official EM-DAT/HDX aggregate source. |
| DisasterChain | Hugging Face community dataset based on EM-DAT plus weather, satellite and news enrichment | Advertises 1,400+ events from 2014 onward; includes model-generated causal narratives. | Dataset card and each embedded component's terms need review; LLM-generated causal summaries are not verified facts. | **Research lead only.** Do not import model-generated causal chains or unverified impact values. |
| USGS Significant Earthquakes 1965–2016 | Kaggle dataset published by USGS | Global earthquake records meeting the dataset's magnitude threshold; event-level seismic observations. | Kaggle card declares CC0 and identifies USGS as source. Confirm source archive and schema. | **Potential approved source after checksum/schema review.** For public maps, use appropriately generalized geography. |
| Global earthquakes 2020–2026 | Hugging Face community dataset | Advertises global tabular earthquake observations, 2020–2026. | Dataset card declares MIT; underlying USGS feed attribution and exact extraction must be checked. | **Validation lead only.** Compare against authoritative USGS catalogue; not independent confirmation. |
| ImpactMesh-Flood | Hugging Face, IBM / DLR / ESA Φ-lab | Global flood mapping samples, 206 flood events; satellite imagery and Copernicus EMS annotations. | Dataset card declares CC BY 4.0. Verify component-level attribution and publication details. | **Research/imagery analysis only.** Do not publish identifiable people or unreviewed satellite-derived impact claims. |
| WorldFloods | Hugging Face / TACO Foundation | Global flood mapping dataset; event coverage advertised 2016–2023. | Dataset card declares CC BY-NC 4.0; non-commercial restriction applies. | **Non-commercial research only after terms review.** It is a remote-sensing dataset, not a casualty register. |
| CrisisMMD | Hugging Face / Qatar Computing Research Institute | Annotated social-media text and images from seven major natural disasters in 2017. | Dataset card declares CC BY-NC-SA 4.0; content includes social-media-derived material and human-impact labels. | **Do not import raw posts/images into public CIVID.** Use only for carefully governed research after privacy/ethics review; no personal data exposure. |
| Multilingual Disaster Response Messages | Kaggle | 30,000 multilingual response messages across several disasters and years. | Kaggle card declares CC0; confirm original dataset citation and ensure messages contain no personal data before any use. | **NLP research lead only.** Do not treat messages as verified incident reports. |

Official references:
- EM-DAT documentation: https://doc.emdat.be/
- EM-DAT public portal: https://www.emdat.be/
- HDX: https://data.humdata.org/
- USGS earthquake catalogue: https://earthquake.usgs.gov/earthquakes/search/
- Copernicus Emergency Management Service: https://emergency.copernicus.eu/

## D. Displacement and population movement

| Candidate | Platform / original publisher | Coverage and unit | Licence / provenance status | CIVID intake decision |
|---|---|---|---|---|
| UNHCR Refugee Data | Kaggle official UNHCR publisher account | Historical country-level refugee, asylum, IDP and resettlement tables; multiple CSVs and units. | Kaggle card declares CC BY-SA 4.0; verify current UNHCR dataset terms and attribution. | **Useful humanitarian context.** Use country/year aggregates; avoid demographic microdata or personal-level rows. |
| UNHCR Refugee Population Statistics | Hugging Face community mirror of UNHCR API | Global origin/asylum country pairs and annual population categories; series start years vary. | Card declares CC BY 4.0 subject to UNHCR terms and says it is not endorsed by UNHCR. | **Validation lead.** Prefer official UNHCR API and preserve the origin/asylum distinction. |
| IDMC Global Internal Displacement Database | Official IDMC / HDX | Global disaster- and conflict-related internal displacement series; definitions and coverage vary by release. | Dataset-specific licence and attribution must be recorded. | **Priority source.** Keep disaster displacement separate from conflict displacement and from refugee totals. |
| Pakistan disaster displacement | Hugging Face repackaging of IDMC GIDD via HDX | Pakistan disaster-related displacement events, advertised 2008–2025. | Card declares CC BY 3.0 IGO and identifies IDMC/HDX source. | **Pakistan validation lead only.** Compare against official IDMC/HDX data. |

Official references:
- UNHCR data: https://www.unhcr.org/refugee-statistics/
- IDMC: https://www.internal-displacement.org/
- HDX: https://data.humdata.org/

## Intake status and download rules

This catalogue is a discovery register, not evidence that the listed files have been downloaded, licensed for redistribution, or imported. A Kaggle or Hugging Face listing is not automatically the original publisher and its platform-level licence does not necessarily cover upstream data.

Before any file is downloaded or staged:
1. Confirm exact dataset ID, owner, version/revision, file list, publication/update date and source URL.
2. Read the dataset card, original publisher terms, codebook and attribution requirements.
3. Record licence at the individual dataset/file/component level; stop if unclear or incompatible.
4. Prefer the original publisher's download/API over a community mirror.
5. Record retrieval date, file size, SHA-256 checksum, schema, row count and coverage.
6. Keep original files immutable in a quarantined, access-controlled research area; do not overwrite existing CIVID source CSVs.
7. Map units of observation before any transformation: event, conflict-year, actor-year, country-year, indicator-year, disaster-year or country-pair-year.
8. Compare candidate copies to their upstream source and mark mirrors as derivatives, not independent evidence.
9. Run schema, date, geography, missingness, duplicate and range checks without printing sensitive row-level values.
10. Require human review before candidate facts enter any curated CIVID collection.

## Shared rules

- No personal health records, patient-level data, social-media handles, names, phone numbers or identifiable victim imagery.
- No graphic imagery or operational/tactical conflict information.
- No exact incident coordinates in public maps. Use country or broad administrative aggregation.
- Keep health, conflict, disaster and displacement domains separate.
- Never convert total battle deaths into civilian deaths.
- Never infer disease incidence from general health indicators.
- Never combine overlapping estimates or reporting periods without a documented method.
- Preserve unknown values as unknown, not zero.
- Record source definitions, coverage gaps, reporting thresholds and time bias.
- AI-generated labels, summaries and causal narratives remain unverified candidate metadata.
- Historical range is source-specific. EM-DAT starts in 1900; UCDP/PRIO begins in 1946 and GED in 1989. Do not claim every domain has 1900 coverage.

## Next implementation sequence

1. Add a machine-readable source registry with dataset IDs, domains, publishers, licence-review state, coverage, unit, update cadence and import status.
2. Build a non-destructive metadata-only discovery report for Kaggle/Hugging Face and official publisher sources.
3. Build separate validation adapters for conflict, health, disasters and displacement.
4. Start with authorised official aggregate sources: UCDP/PRIO, WHO GHO, World Bank, EM-DAT/HDX, UNHCR and IDMC.
5. Only after validation, add aggregate country/year views to the dashboard with source-specific caveats.

**Current result:** no third-party rows have been imported by this catalogue update. Existing event/source CSVs remain untouched. No completeness claim is made.
