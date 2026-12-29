# CIVID Development Status

**Status: UNDER ACTIVE DEVELOPMENT — no finalized release is claimed.**

Last reviewed: 2026-12-29

## Current priorities

1. Reconcile README descriptions with the actual CSV files and JSON schemas.
2. Document exact table headers, field meanings, allowed values, and null semantics.
3. Separate source-reported claims, human-reviewed records, and computed outputs.
4. Improve structural validation and add isolated tests for validation and export logic.
5. Keep automated source discovery limited to a staging/review queue.
6. Make generated exports and dashboard outputs reproducible without modifying source records.
7. Review privacy, licensing, and public-release implications before publishing any sensitive material.

## Safety and data-integrity rules

- Source discovery is not verification.
- Human review is required before a candidate is promoted into a verified table.
- A successful script run does not establish that a factual claim is independently verified.
- Unknown values must remain unknown; do not silently replace them with zero.
- Aggregates may overlap. Do not add them together without a documented overlap method.
- Preserve original source records; routine jobs must not delete, rewrite, or renumber them.
- Keep personal information to the minimum necessary for the stated research purpose.
- Do not publish graphic imagery, private personal data, or operational/tactical conflict information.

## Branch and publishing rules

- Routine development belongs on a dedicated feature branch.
- Do not merge pull requests or change the default branch without explicit human authorization.
- Generated files must be reviewed before publication.
- Never automatically promote candidate factual records.
- If a change affects factual records, privacy, licensing, or public-release policy, stop and request human review.

## Verification status

The repository has not yet had a complete local execution and test pass confirmed in this development session. Do not describe the full pipeline or test suite as passing until the commands have actually been run and their results recorded.

## Next validation tasks

- Inventory every phase CSV header and row count without exposing personal-level details.
- Compare actual CSV headers against the corresponding JSON schemas.
- Check duplicate identifiers and foreign-key consistency using aggregate diagnostics.
- Add tests for missing files, malformed dates, duplicate keys, and broken references.
- Reconcile historical README statements and dashboard labels with current, source-supported evidence.
