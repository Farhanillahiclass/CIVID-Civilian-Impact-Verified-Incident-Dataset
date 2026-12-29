# CIVID Modernization Plan

## Goal

Improve CIVID as a reproducible, evidence-first humanitarian impact research dataset and software platform. Preserve the existing data, source attribution, history, and review decisions.

## Non-negotiable safeguards

- Discovery creates leads only; it never promotes a lead into verified data.
- Every factual record must retain source URL, source identity, source date, and supporting citation text.
- Verification and confidence are separate fields. Estimates and disputed claims must remain explicitly labeled.
- No invented casualty figures, inferred personal attributes, victim imagery, doxxing, or private personal data.
- Do not add operational targeting, tactical, or attack-replication details.
- Human approval is required before any candidate is promoted or any release is published.
- Never force-push, rewrite repository history, or delete source data as part of routine automation.

## Workstreams

### 1. Repository and data audit
- Inventory scripts, schemas, datasets, generated outputs, notebooks, docs, and GitHub workflows.
- Check README statements against the actual CSV files and generated summaries.
- Record baseline validation results before changing data.

### 2. Data integrity
- Validate required files and headers, schema types, controlled vocabularies, dates, numeric fields, primary keys, and foreign keys.
- Validate source provenance and citation completeness.
- Detect duplicate or overlapping aggregate records without silently merging them.
- Report warnings separately from blocking errors.

### 3. Safe discovery and review
- Keep external discovery separate from verified tables.
- Store stable source identifiers and deterministic staging IDs.
- Preserve rejected leads and reviewer decisions with reasons.
- Require a human reviewer to inspect the original source before promotion.

### 4. Reproducible pipeline
- Add a non-destructive validation and build mode.
- Make generated outputs deterministic where practical.
- Avoid automatic renumbering or other source-data mutation during ordinary validation.
- Produce a machine-readable run report with step status, duration, counts, and errors.

### 5. Dashboard and exports
- Generate exports and dashboards only from validated data.
- Display source attribution, verification status, confidence, aggregate flags, and last successful build.
- Avoid presenting incomplete or unverified rows as established facts.

### 6. Testing and release
- Add standard-library unit tests for critical data rules and pipeline behavior.
- Run tests and validation before release.
- Publish through a reviewed pull request; keep the default branch protected from unreviewed automation.
- Never automatically publish newly discovered leads or unreviewed dataset changes.

## Acceptance criteria

- A clean checkout can run documented setup, tests, validation, and build commands.
- Missing required data files fail visibly rather than being silently skipped.
- Invalid provenance, schema, or foreign-key relationships block release.
- Discovery cannot write to verified event/person tables.
- Re-running the build does not unexpectedly modify source datasets.
- README counts and phase descriptions are generated from, or checked against, the current data.
- Every release has a reviewable report and an explicit human approval.

## Development workflow

All modernization work is performed on `automation/quality-modernization`. The `master` branch remains unchanged until the changes have been reviewed and validated. Each change should be small, traceable, and independently testable.
