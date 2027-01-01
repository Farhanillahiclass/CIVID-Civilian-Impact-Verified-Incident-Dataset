# Interpreting Aggregate Catalogue Audits

**Status:** documentation for research-software quality controls. This document does not certify sources, measurements, licences, or publication readiness.

## What an audit count means

A registry audit describes the catalogue metadata supplied to the audit at the time it runs. A count of catalogue records is a count of registry entries, not a count of independent publishers, downloadable datasets, observations, incidents, or people.

A repeated source URL is a relationship that should remain visible for review. Different catalogue entries may point to the same landing page while describing different indicator families or series. Do not deduplicate or combine those entries solely because their URLs match.

## Identifier interpretation

- A canonical catalogue ID identifies one registry entry.
- An alias ID is an alternate reference to that entry; it is not a separate source or observation.
- Repeated aliases and collisions between aliases and canonical IDs are structural errors to investigate.
- Identifier-format checks establish only that an identifier follows the project's syntax. They do not establish that the underlying source is valid.

## Unknown and missing values

Missing, unavailable, not reported, and unknown values must remain distinguishable from numeric zero. A zero is a reported value; it must not be substituted for an unknown value during validation, aggregation, dashboard rendering, or export.

If a field is not supplied by a source, preserve the absence or the project's explicit unknown marker. Do not infer a value from a neighbouring period, another publisher, or a related catalogue entry.

## Provenance and source overlap

For each future aggregate intake, retain enough provenance to identify the publisher, source page or dataset, retrieval date, source period, geography, indicator definition, unit, and any transformation applied. Record the source's own revision or release identifier when available.

Before combining aggregate values, reviewers must assess whether sources cover overlapping populations, periods, geographies, or indicator definitions. Overlapping reports must not be added together merely because they come from different publishers or URLs. If overlap cannot be resolved, keep the values separate and document the uncertainty.

## Licence and review boundaries

A populated licence-description field is not a licence decision. A URL that passes structural validation is not proof that the resource is accessible, authoritative, accurate, or reusable. A successful audit or test run is not factual verification and is not publication approval.

Licence interpretation, factual claims, source suitability, privacy, and public-release decisions remain subject to human review. Do not promote candidate material to an approved or verified state automatically.

## Reproducible reporting

When publishing an audit summary, record:

1. The repository commit or version of the audit code.
2. The registry file and its checksum, where appropriate.
3. The audit command and relevant options.
4. The execution date and environment details needed to reproduce the result.
5. The resulting structural warnings and errors, without converting them into factual claims.

Do not include private source snapshots or identifiable personal information in public audit outputs. Keep third-party raw snapshots outside the public repository in the designated ignored local-data area.

## Scope

This document describes interpretation and review boundaries only. It does not modify source CSV records, registry facts, candidate status, licence status, or any public dataset release.
