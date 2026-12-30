# CIVID aggregate deduplication rules

Deduplication applies to national aggregate observations, not incident or person records.

## Observation identity

The canonical observation key is:

```text
country_iso3 + year + indicator_code
```

A source snapshot must contain at most one row for each key. The aggregate export gate rejects duplicate keys within a single source.

## Cross-source overlap

Different publishers may report the same or overlapping indicator. Do not:
- Add values from different sources to create a larger total.
- Treat republished or mirrored data as independent corroboration.
- Merge series with different definitions, units, geographic scope or reporting periods.
- Replace a missing value with another publisher's estimate without documenting the method.

Keep each source in its own snapshot and export. Record upstream lineage, revisions and overlap decisions in its manifest. If two series appear comparable, document the comparison and its limitations separately; do not silently merge them.

## Duplicate handling

1. Confirm the same country/territory definition, reporting period and indicator.
2. Compare the publisher's definition, unit, estimation status and source version.
3. Check whether one file is a mirror or derivative of the other.
4. Preserve the original source snapshots and provenance.
5. Reject duplicate keys within a source; resolve cross-source overlap through documented human review.

A matching key does not prove two values are equivalent.
