# Historical conflict coverage plan (1900–2026)

**Status:** research and ingestion plan; not a claim that CIVID currently covers every conflict or year.

## Why multiple sources are required

There is no single harmonized dataset that captures every conflict and civilian-impact measure from 1900 through 2026. Datasets differ in definitions, thresholds, units (war, conflict-year, dyad-year, event), geography, actor coverage, and whether deaths refer to combatants, civilians, or both. CIVID must preserve those distinctions rather than merge unlike measures into one total.

## Core historical source families

| Source | Published coverage relevant to CIVID | Unit / scope | Integration caution |
|---|---|---|---|
| PRIO Battle Deaths Dataset | Historical COW-compatible series begins in 1900; PRIO's later state-based series covers 1946–2008 | Conflict-year battle deaths; combatants and civilians killed in combat | Not a civilian-only measure; distinguish versions and coding frameworks. PRIO says it does not plan further updates beyond 2008. |
| Correlates of War (COW) | Several war datasets begin in 1816; coverage endpoints vary by dataset | Interstate, intrastate, extra-state and non-state war datasets | Different state-system and war-threshold rules; not directly equivalent to UCDP event records. |
| UCDP/PRIO Armed Conflict Dataset | 1946–2025 in version 26.1 | State-based armed conflict, conflict-year | Use codebook definitions; do not treat conflict-year as an individual incident. |
| UCDP Georeferenced Event Dataset (GED) | 1989–2025 in version 26.1 | Individual organized-violence events | Event-level data; definitions and estimates differ from historical COW/PRIO series. |
| Our World in Data conflict charts | UCDP-based indicators commonly cover 1989–2025 | Processed country/year measures | A secondary processed layer; retain UCDP as the underlying source and document OWID processing. |

## Official source references

- PRIO Battle Deaths Dataset: https://www.prio.org/data/1
- PRIO Battle Deaths project and historical COW-compatible downloads: https://www.prio.org/projects/1292
- UCDP Dataset Download Center and codebooks: https://ucdp.uu.se/downloads/
- UCDP Georeferenced Event Dataset: https://ucdp.uu.se/downloads/index.html
- Correlates of War project: https://correlatesofwar.org/
- Our World in Data conflict data methodology: https://ourworldindata.org/conflict-data-how-do-researchers-measure-armed-conflicts-and-their-deaths

## Ingestion rules

1. Obtain the original data file, codebook, version history and licence for each dataset.
2. Record publisher, dataset title, version, download URL, retrieval date, publication/update date, licence, and citation.
3. Preserve original files unchanged in a source archive; build separate normalized copies.
4. Map source units explicitly: war, conflict, conflict-year, dyad-year, event, country-year, or reporting-period aggregate.
5. Keep battle deaths, civilian deaths, total deaths, injuries, displacement, missing persons and arrests as separate measures.
6. Do not convert combatant-plus-civilian battle-death counts into civilian-only counts.
7. Do not sum overlapping source estimates or cumulative reporting periods. Keep each source estimate traceable.
8. Preserve uncertainty intervals and best/low/high estimates where supplied.
9. Use a human-reviewed crosswalk before linking two source identifiers as the same conflict or event.
10. Do not change existing phase CSV rows during historical ingestion; stage new candidates and review the import separately.

## Current CIVID coverage snapshot

The four current phase event tables contain **57 dated records** in total:
- Phase 1 (Palestine): 34 records, 2025–2026
- Phase 2 (Sudan): 18 records, 2023–2026
- Phase 3 (Iran): 5 records, 2025
- Phase 4 (additional): 0 records

This is the current repository snapshot, not a global coverage statistic. It demonstrates that historical 1900–2022 coverage has not yet been ingested into the four phase tables. The records also require source-by-source review before any public factual total is presented.

## Dashboard and imagery policy

The new research dashboard reads the existing phase event/source tables without modifying them. It shows source-linked record counts and evidence status, not summed casualty totals. The target year filter begins at 1900, but unavailable years remain empty.

Images may be displayed only when the media record identifies an HTTPS/HTTP image URL, a reuse licence, a reviewed non-graphic infrastructure subject, no identifiable person, and an approved ethics status. If any condition is absent, the image is omitted. No victim imagery or unreviewed conflict photographs are displayed.

## Release gate

Do not call the 1900–2026 dataset complete until:
- source coverage is mapped against a documented inclusion definition;
- each imported dataset has a versioned source manifest and codebook;
- source-specific units and measures are preserved;
- duplicate/overlap handling is documented and reviewed;
- structural and semantic tests pass locally;
- a human reviewer signs off on historical imports and image licensing.
