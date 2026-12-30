# CIVID public source catalogue

**Status:** research reference only. Inclusion here does not mean that a source has been queried, downloaded, independently verified, or approved for redistribution.

CIVID should discover public material from multiple publishers, preserve the original attribution chain, and stage source leads for human review. A source catalogue is not a factual incident dataset.

## Recommended source families

| Source | What it can contribute | Important limits / handling |
|---|---|---|
| [Humanitarian Data Exchange (HDX)](https://data.humdata.org/) — [CKAN API](https://docs.ckan.org/en/2.11/api/) | Searchable humanitarian dataset metadata and links to publisher-provided resources. | Treat a dataset listing as a discovery lead, not an incident claim. Check the individual dataset's publisher, update date, methodology, access conditions, and licence before using its files. HDX says shared data must not be personal or sensitive. |
| [ReliefWeb](https://reliefweb.int/) — [API documentation](https://apidoc.reliefweb.int/) | Humanitarian situation reports, assessments, updates, maps, and publisher/source metadata. | API requests require a pre-approved `appname`. Respect ReliefWeb terms and the rights of original publishers. A ReliefWeb-hosted item may be authored by another organization; cite the original publisher where possible. |
| [UNHCR Operational Data Portal](https://data.unhcr.org/en) | Refugee-emergency situation views, operational updates, displacement context, maps, and datasets. | Dataset licences vary; the portal says many datasets use CC BY 4.0 except where otherwise indicated. Check each resource's licence, date, coverage, and definition. |
| [OHCHR Universal Human Rights Index (UHRI)](https://uhri.ohchr.org/en/our-data-api) and [Human Rights Data Exchange](https://innovation.ohchr.org/ghro/) | Official human-rights observations, recommendations, indicators, and country-level context. | These are not interchangeable with event-level casualty or incident records. UHRI notes that country/mechanism/year coverage may be incomplete. Preserve the mechanism, document type, and reporting period. |
| [ACLED conflict data](https://acleddata.com/conflict-data) — [codebook](https://acleddata.com/methodology/acled-codebook) | Structured event-level conflict and political-violence data, with published methodology and update information. | Access and reuse are governed by ACLED's terms and attribution policy. Its event definition and coding rules differ from CIVID's civilian-impact scope; do not merge totals or copy rows without a documented mapping and licence review. |
| [International Committee of the Red Cross (ICRC)](https://www.icrc.org/en) | Primary humanitarian analysis, protection updates, and reports that may provide context or attributed figures. | Reports are often narrative/context sources rather than a uniform event feed. Capture the exact report and attribution; do not turn broad situation estimates into incident-level records. |

## Initial country-specific discovery leads (metadata only)

These are starting points for source review, not imported records. No figures or event rows have been copied into CIVID.

| Existing phase | Publisher / item | Publication or coverage metadata | Review note |
|---|---|---|---|
| Phase 1 — Palestine | [OCHA oPt Humanitarian Situation Report](https://www.ochaopt.org/content/humanitarian-situation-report-17-december-2026) | Published 17 December 2026. | Review the report's own attribution and reporting period. It covers humanitarian conditions and may contain different reporting streams; do not flatten them into one event count. |
| Phase 2 — Sudan | [UNHCR Sudan Situation Map Weekly Regional Update — 21 December 2026](https://data.unhcr.org/en/documents/details/125291) | Published 24 December 2026; weekly regional update. | Primarily a displacement / cross-border context source, not automatically an incident-level source. Check the individual resource licence and definitions. |
| Phase 2 — Sudan | [OCHA statement on the humanitarian situation in Gedaref](https://www.unocha.org/publications/report/sudan/statement-united-nations-resident-and-humanitarian-coordinator-sudan-denise-brown-escalation-conflict-gedaref) | Published 27 December 2026. | Official statement and contextual lead. Review the full source before deciding whether it supports any discrete CIVID record. |
| Phase 3 — Iran | [OCHA Iran Humanitarian Update No. 10](https://www.unocha.org/publications/report/iran-islamic-republic/islamic-republic-iran-humanitarian-update-no-10-31-october-2026) | Covers 1–31 October 2026; published in late 2026. | Multi-sector humanitarian update. Separate conflict-related reporting from non-conflict hazards and general needs indicators. |
| Phase 4 — Additional / Yemen lead | [OCHA Yemen Humanitarian Needs and Response Plan 2026](https://www.unocha.org/publications/report/yemen/yemen-humanitarian-needs-and-response-plan-2026-march-2026) | Published 18 March 2026. | A planning and needs-analysis document, not an incident register. Use for context only unless a clearly attributed, time-bounded claim is identified. |

Before any of these leads becomes a staging record, confirm the exact page/PDF, source author, date, covered period, unit of observation, attribution chain, and licence. A country match alone is not enough.

## Candidate intake rules

For every discovered item, capture only the minimum source metadata needed for review:

- Publisher / original author and hosting platform, if different.
- Exact source URL, title, publication date, and retrieval date.
- Country or area and reporting period covered, at the level safely published by the source.
- Source type (primary report, dataset, official statement, secondary reporting, or analysis).
- Unit of observation (incident, person, monthly aggregate, population estimate, recommendation, etc.).
- The source's own wording and attribution chain, kept separate from CIVID's interpretation.
- Methodology, known limitations, licence / terms, and whether the resource is a revision of an earlier release.
- Candidate status and reviewer decision.

Do not infer that a source is primary merely because it is hosted by an international organization. Record when one publisher is relaying another organization's figure.

## Cross-source comparison

1. Compare only records with compatible definitions, periods, geography, and units of observation.
2. Keep each publisher's estimate as a separate attributed claim until a documented reconciliation is completed.
3. Treat cumulative totals, monthly counts, incident-level rows, and population estimates as different measures.
4. Do not add overlapping reports or datasets together. Document any deduplication or overlap method before calculating derived totals.
5. Preserve revisions and retrieval dates so a later source update does not silently overwrite an earlier claim.
6. Never convert a blank or unavailable value to zero.
7. Never treat source discovery, a matching title, or agreement between two summaries as independent verification.

## Safety and privacy

- Do not collect or publish private personal information, victim-level identifying details, graphic imagery, or operational/tactical information.
- Prefer aggregate and institutional reporting. Do not reproduce sensitive row-level content from source downloads in logs, pull requests, or public examples.
- Do not use scraped content where the publisher's terms prohibit it. Store source metadata and links where full-text redistribution is not permitted.
- Keep all new source leads in staging. Human review is required before any factual claim is approved for a verified table or public export.

## Current automation coverage

The existing `scripts/daily_update.py` currently discovers **HDX dataset metadata** and attempts **ReliefWeb report metadata** for the configured active phase. It does not yet ingest event-level facts from the catalogue above. ReliefWeb discovery will only work when the configured appname is approved. The script's output is a review queue, not a verified dataset.

The next engineering steps are to make candidate identifiers deterministic, make staging writes non-destructive, record source licence and retrieval metadata, and add separately tested adapters only where an official access method and reuse conditions are clear.
