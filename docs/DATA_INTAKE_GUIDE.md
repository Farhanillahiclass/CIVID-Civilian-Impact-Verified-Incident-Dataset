# Controlled Kaggle and Hugging Face data intake

**Status:** local acquisition workflow; no third-party data is committed by this guide.  
**Last reviewed:** 2026-12-30

## First approved intake batch

The first batch is deliberately limited to non-identifying country/year or country-pair/year aggregates:

| Source | Platform | Unit | Coverage stated by publisher/card | Intake treatment |
|---|---|---|---|---|
| UNHCR Refugee Population Statistics mirror | Hugging Face: `yuiseki/unhcr-refugee-stats` | Origin-country × asylum-country × year | Refugee series begin in 1951; other measures begin later | Download the population subset only; retain UNHCR terms and attribution. Community mirror, not an independent source. |
| Pakistan health indicators | Hugging Face: `junaid008/pak_health_indicators` | Pakistan national indicator × year | 2000–2025, 26 annual rows; indicator coverage varies | Country-level context only. Preserve missing values and WHO indicator definitions. |
| UNHCR Refugee Data | Kaggle: `unitednations/refugee-data` | Country/year and country-pair/year tables | Historical; individual files have different periods | Use only yearly aggregate tables after schema review. It is another packaging of UNHCR data, not independent corroboration. |

The Kaggle card describes six CSV files. The local intake script selects only the annual population and country-pair tables when present; it does not ingest monthly asylum application data or person-level records.

## Run locally

From the repository root:

```bash
python -m pip install -r requirements-data-intake.txt
python scripts/acquire_public_aggregates.py --source hf-unhcr
python scripts/acquire_public_aggregates.py --source hf-pak-health
python scripts/acquire_public_aggregates.py --source kaggle-unhcr
```

To attempt all three sources:

```bash
python scripts/acquire_public_aggregates.py --source all
```

Hugging Face public datasets normally do not require a token. Kaggle access requires the account's approved Kaggle API credentials and acceptance of the dataset's terms where required. Never place API tokens in this repository, scripts, notebooks, screenshots or commits.

## Output and verification

- Files are written under `data/external/`, which is Git-ignored.
- Each source receives a local `intake_manifest.json` containing the source identifier, source URL, retrieval time, row/column metadata and SHA-256 checksums.
- The script checks for year and country-level keys and rejects columns suggesting person-level identifiers, contact details or precise coordinates.
- The script does not transform the canonical CIVID event/source CSV files.
- No third-party data files are uploaded to GitHub by the script.

## Source limitations

- The Hugging Face UNHCR repository is a community snapshot of UNHCR's public statistics API. Its card says it is not made, sponsored or endorsed by UNHCR. UNHCR revises historical figures; preserve the snapshot date and use UNHCR's current terms.
- The Pakistan health table is a 26-row, national-level selection of WHO GHO indicators. Many values are modelled estimates, some years are missing, and the table is not global. Use WHO as the original publisher and do not imply WHO endorsement of CIVID.
- The Kaggle UNHCR copy and Hugging Face UNHCR copy derive from the same UNHCR source. They can be compared for schema or snapshot differences but must not be counted as two independent sources.
- Do not sum health indicators, displacement counts, disaster impacts and conflict estimates together.
- This intake batch does not add conflict event-level files. Any future conflict analysis must be based on appropriately aggregated, reviewed data and must not expose precise incident locations or operational detail.

## Primary references

- UNHCR dataset terms: https://www.unhcr.org/what-we-do/data-and-publications/data-and-statistics/terms-use-datasets
- UNHCR Hugging Face snapshot: https://huggingface.co/datasets/yuiseki/unhcr-refugee-stats
- WHO Global Health Observatory: https://www.who.int/data/gho
- Pakistan WHO-derived Hugging Face table: https://huggingface.co/datasets/junaid008/pak_health_indicators
- Kaggle UNHCR Refugee Data: https://www.kaggle.com/unitednations/refugee-data
