# Community dataset intake policy

**Status:** community mirrors are discovery references only. No community-hosted dataset is automatically accepted into CIVID.

CIVID's active public intake is limited to national country/year and country/indicator/period aggregates. A Kaggle or Hugging Face listing is not proof of original provenance, licence, schema, accuracy or permission to redistribute.

## Required checks

Before considering a community-hosted copy:
1. Identify and prefer the original publisher and authoritative source.
2. Confirm the exact observation unit is an allowed national aggregate.
3. Compare the mirror's version, schema, definitions and coverage with the upstream source.
4. Verify licence and attribution requirements for both the upstream source and the mirror.
5. Check whether the mirror contains extra dimensions, granular rows or personal information outside the CIVID scope.
6. Record provenance, checksum, retrieval time and review status in a local manifest.
7. Keep the raw snapshot local and Git-ignored until human review is complete.

## Rejected intake classes

Do not import event or incident rows, person/victim records, social-media posts, imagery, precise locations, routes, site-level information, operational data or mixed-granularity files that cannot be reliably restricted to national aggregates.

## No automatic promotion

Community mirrors are derivatives, not independent corroboration. A successful checksum or schema audit does not verify facts. A pending snapshot cannot be exported. Any public aggregate still requires a documented human publication decision.
