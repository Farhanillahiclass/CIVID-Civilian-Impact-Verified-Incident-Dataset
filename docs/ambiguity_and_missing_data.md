# CIVID — Missing values and uncertainty

CIVID preserves traceable gaps instead of inventing completeness. A blank value means unknown, unavailable or not reported according to the source context; it is never silently converted to zero.

## Aggregate handling rules

- Preserve the publisher's original indicator definition and unit.
- Record whether values are observed, estimated, modelled or projected.
- Keep reporting periods and revisions explicit.
- Do not compare values across incompatible definitions or units.
- Do not add overlapping cumulative reports or estimates.
- Keep one source per aggregate export.
- Document known gaps, breaks in series and uncertainty in the source manifest.
- Do not infer a missing country/year observation from neighbouring years or other sources.

## Review flags

A reviewer should defer an export when:
- A source's unit or geographic level is unclear.
- The source URL, publisher or licence cannot be verified.
- Definitions, units or reporting periods are missing.
- The checksum, row count or CSV header does not match the manifest.
- Values are non-numeric, negative or non-finite.
- Duplicate country/year/indicator observations exist.
- Estimates may overlap and the relationship is unresolved.
- Human review metadata is incomplete.

The aggregate export gate enforces structural and metadata checks. It does not verify source facts, establish licence authenticity or replace final human publication review.
