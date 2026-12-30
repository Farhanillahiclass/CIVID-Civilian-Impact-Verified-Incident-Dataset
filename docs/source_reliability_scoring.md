# CIVID source review and provenance

CIVID does not assign a universal numeric reliability score to a publisher. A single score can hide differences between indicators, reporting periods, methods and upstream sources.

## Required source review

For each aggregate snapshot, document:

1. **Publisher:** the organization responsible for the original series, not only a mirror or hosting platform.
2. **Provenance:** source URL, dataset title/version, retrieval time and upstream lineage.
3. **Licence:** exact terms, attribution requirements and redistribution permissions.
4. **Methodology:** indicator definition, unit, collection method and known limitations.
5. **Coverage:** country/territory definition, reporting period and missingness.
6. **Estimation:** observed, estimated, modelled or projected status and revisions.
7. **Overlap:** whether the series duplicates or overlaps another publisher's figures.
8. **Review:** named human reviewer, review date and approval reference.

## Interpret status correctly

- `discovery_only`: catalogue lead; not an acquired dataset.
- `local_snapshot_pending_human_review`: local file acquired; not approved.
- `approved_for_aggregate_publication`: explicit workflow approval metadata is present; still requires final publication review.

A platform label, publisher reputation, checksum or schema match does not prove factual accuracy. Review each indicator and period on its own merits. Mirrors are derivatives, not independent corroboration.
