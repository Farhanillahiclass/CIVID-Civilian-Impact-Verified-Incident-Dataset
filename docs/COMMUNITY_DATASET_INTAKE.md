# Community dataset intake: Kaggle and Hugging Face

**Status:** discovery register only. No data from the community-platform candidates below has been imported into CIVID's event tables.

**Last reviewed:** 2026-12-30

## Purpose

Kaggle and Hugging Face can help discover mirrors, subsets, research datasets and extraction tools. They are not automatically authoritative publishers. CIVID must trace each candidate to its original data producer and retain the original publisher's definitions, licence, attribution, version and limitations.

A platform page, notebook licence, model licence or uploader statement does not automatically grant rights to the underlying third-party data.

## Candidate register

| Platform / candidate | Reported scope | Provenance and licence status | CIVID decision |
|---|---|---|---|
| Kaggle — [COW War Data](https://www.kaggle.com/mexwell/cow-war-data) | Correlates of War data, 1816–2007, as described by the Kaggle page | Community mirror. Dataset-level licence and exact COW release/files must be checked against the original COW project before reuse. | **Research lead only.** Prefer the original COW release; no import until licence, version, codebook and file hashes are recorded. |
| Kaggle — [ACLED African Conflicts, 1997–2017](https://www.kaggle.com/datasets/jboysen/african-conflicts/data) | Community page describes event data across African countries, including political violence and protest categories. | Derived from ACLED reporting. The Kaggle page's current dataset-level reuse permission was not confirmed in this review. ACLED access and redistribution conditions may apply independently. | **Blocked pending permission review.** Do not download into CIVID, redistribute, or treat the Kaggle listing as a licence grant. |
| Kaggle — [Global War & Battle Deaths 1946–2025](https://www.kaggle.com/datasets/abidhussai512/global-war-and-battle-deaths-dataset-19462025) | Community-published global historical summary, advertised as 1946–2025. | Original upstream datasets, transformation steps, version, codebook and dataset licence have not yet been independently confirmed. | **Low-confidence lead.** Compare against official UCDP/PRIO and original publisher releases; do not import summary values. |
| Hugging Face — [Pakistan conflict events](https://huggingface.co/datasets/junaid008/pak_conflict_events) | Dataset card/viewer reports approximately 9,030 rows and dates spanning 1989–2025. | Dataset card says it is derived from UCDP GED global version 26.1 and declares CC BY 4.0. Treat it as a derivative mirror, not an independent source. Verify its files, transformation code and attribution against the official UCDP release. | **Promising validation lead.** Use official UCDP GED as canonical source; compare schema and coverage only. No row-level promotion from this mirror. |
| Hugging Face — [UCDP conflict extraction model](https://huggingface.co/ltg/t5-ucdp-conflict-extraction) | Research model card describes structured extraction from news articles and reports training/validation/test periods from 1949 to 2026. | Model card declares Apache 2.0 for the model. It says the training corpus is UCDP-derived; that does not make every input article or derived training item Apache-licensed. | **Tooling research only.** Model output must never be treated as a fact or verified record. No automatic production extraction or casualty-value population. |
| Hugging Face — [Crisis prediction dataset catalogue](https://huggingface.co/datasets/dwb2023/crisis_prediction_datasets) | Small metadata catalogue describing datasets such as ACLED. | Metadata index rather than a substantive incident dataset; its card declares CC BY 4.0. | **Discovery metadata only.** Follow each source to its publisher and licence. |

## Authoritative source priority

1. **UCDP official downloads:** https://ucdp.uu.se/downloads/ — official GED 26.1 event data (1989–2025) and UCDP/PRIO Armed Conflict Dataset 26.1 (1946–2025). UCDP states that its datasets are CC BY 4.0 and requires citation of the relevant publications.
2. **Correlates of War (COW):** https://correlatesofwar.org/ — use original project releases and codebooks rather than an unverified community mirror.
3. **ACLED:** https://acleddata.com/ — confirm account/access, attribution and redistribution conditions with ACLED before using any Kaggle-derived copy.
4. **PRIO:** https://www.prio.org/data/ — obtain the original release and documentation for historical series.

Official UCDP download and codebook index: https://ucdp.uu.se/downloads/index.html

## Intake checklist before any import

For every candidate, record:

- Original publisher and canonical source URL.
- Platform uploader and exact dataset/model identifier.
- Original dataset title, version, publication date and retrieval date.
- Dataset-level licence, upstream licence and redistribution permission.
- Required attribution and academic citation.
- Codebook, schema, unit of analysis and inclusion threshold.
- Date range, geographic coverage, known exclusions and missingness.
- Whether values refer to civilians, combatants, all fatalities, or another measure.
- Transformation lineage, source identifiers and file checksums.
- Potential overlap with existing CIVID sources and a documented deduplication plan.
- Human reviewer, review date and decision.

## Non-negotiable handling rules

- Community mirrors are not independent corroborating sources when they reproduce the same upstream dataset.
- Keep war-level, conflict-year, dyad-year, country-year and event-level observations distinct.
- Do not convert total battle deaths into civilian deaths.
- Do not sum overlapping estimates or reporting periods.
- Preserve missing values as unknown, not zero.
- Do not publish fine-grained location details or person-level records in the public dashboard.
- AI-extracted fields are candidate claims only and require source-level human verification.
- Never modify existing source CSV rows during discovery or intake. Stage candidate metadata separately.
- A candidate becomes eligible for ingestion only after licence, provenance, schema, overlap and human-review gates pass.

## Current outcome

This review adds discovery leads, not verified incident data. No Kaggle or Hugging Face rows have been imported, no existing event/source CSV records have been changed, and no historical coverage claim has been expanded. The 1900–2026 range remains a research target rather than a completeness statement.
