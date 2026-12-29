# CIVID Development Status

**Status: Under active development — not a finalized release.**

Last reviewed: 2026-12-29

## Current development focus

1. Audit the data model and document each table and field.
2. Separate source-reported claims, human-reviewed records, and computed aggregates.
3. Validate identifiers, dates, required fields, and cross-table references.
4. Keep automated source discovery in a staging/review queue.
5. Generate reproducible exports and dashboards only after validation.
6. Improve documentation and local test coverage before considering a release.

## Branch safety

- Ongoing modernization work is on `automation/quality-modernization`.
- The default `master` branch is kept separate.
- Do not merge or publish this modernization work to `master` without explicit human approval.
- Automated publishing is restricted to generated `exports/` and `output/` files on a non-default feature branch.
- The publisher runs in dry-run mode by default; `--push` is an explicit action.

## Data integrity and review rules

- Candidate discovery is not verification.
- A source being credible does not automatically make every claim in it verified.
- Human review is required before promoting a candidate into a verified dataset.
- Missing values remain unknown; they must not be converted to zero.
- Aggregates and incident-level records must not be summed together without overlap checks.
- Derived counts describe the rows available to the script; they are not automatically independent casualty estimates.
- No routine pipeline step should renumber source records or rewrite the original source CSVs.

## Current limitations

- Existing CSVs and historical README statements still need a complete cross-check.
- The data dictionary and taxonomy are being formalized.
- Local execution of the complete pipeline and test suite has not yet been confirmed in this development session.
- No production release is being claimed.

## Safe local checks

From the repository root:

```bash
python scripts/validate_dataset.py
python scripts/build_exports.py
python scripts/run_pipeline.py --no-infographic
```

Review the output and Git diff before committing. Do not run the publisher with `--push` until generated changes have been reviewed.
