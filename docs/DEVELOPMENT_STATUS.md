# Development Status

**Project status: UNDER ACTIVE DEVELOPMENT**

CIVID is a humanitarian research and data-quality project. It is not an official casualty register, a real-time incident feed, or an independently authoritative account of any conflict.

## Current development focus

- Improve structural validation for phase tables and supporting CSV files.
- Keep dedicated table schemas aligned with observed CSV headers, including empty/header-only files.
- Keep source discovery separate from factual verification.
- Require documented human review before a candidate is promoted into a verified dataset.
- Preserve unknown values as unknown; do not silently convert missing values to zero.
- Distinguish source-reported aggregates from incident-level records and derived estimates.
- Document provenance, schema limitations, data licensing, and reproducible export behavior.
- Keep public outputs privacy-conscious and avoid publishing identifiable victim-level details unnecessarily.

## Repository state checked on 2026-12-29

- Default branch: `master`.
- Development work is kept on feature branches; changes are not merged automatically.
- The quality-modernization pull request has been merged into `master`.
- The prior `automation/daily-quality-followup` branch remains separate from `master`; it is not treated as the current base for new work.
- No open pull requests were returned by the repository API at the time of this check.

## Important audit caveats

The existing README contains conflicting descriptions of phase coverage, table contents, and aggregate counts. Those statements have not been reconciled in this update because doing so requires a fresh row-level audit and source review. Treat historical counts and phase summaries in the README as **unreconciled**, not as a current verified snapshot.

The repository contains person-level tables and references to named individuals. This development note intentionally does not reproduce personal records. Any future public release of person-level information requires a separate privacy, provenance, and licensing review.

The existing schema and CSV validation rules also need continued alignment. A successful structural validator run would establish only that selected file and field checks passed; it would not independently verify the underlying claims.

## Latest schema and validator work

- CSV headers for core and supporting tables were inspected across all four phase directories.
- Added `schema/events_csv_row.schema.json` for the observed 18-column event CSV contract.
- Updated `scripts/validate_dataset.py` so event and source headers are checked even when a table has no data rows; the event header list now matches the observed contract.
- Added synthetic tests in `tests/test_event_header_contract.py`; they have not yet been executed.
- No source CSV rows were changed and no factual claims were promoted.

## Verification status

- GitHub branch and pull-request state: checked on 2026-12-29.
- Source-data rows: not re-audited; this work inspected CSV headers only.
- Local automated tests: not run in this environment; synthetic tests were added but remain unexecuted.
- No source CSV records were changed by this update.
- No candidate records were promoted and no pull request was merged by this update.

## Safe contribution workflow

1. Work on a dedicated feature branch.
2. Make documentation, validation, or test changes without modifying source facts.
3. Run the relevant local tests where an execution environment is available.
4. Review generated outputs separately from source records.
5. Request human review for factual, privacy, licensing, or publication decisions.
6. Merge only after a human review of the pull request.
