# CIVID project audit and delivery roadmap

**Audit date:** 2026-12-30  
**Baseline:** `master` at merge commit `09ab00e0628598b071842c4a21f914f7e8dc7d87`  
**Product status:** research software under active development; no verified public dataset release is claimed.

## 1. Product boundary

CIVID is a humanitarian research and data-quality project for carefully reviewed national country/year or country/indicator/period aggregates. It is not an incident tracker, casualty register, operational intelligence product or independent source of truth.

The public repository must not publish event-level, person-level or victim-level records; personal or perpetrator imagery; exact incident coordinates; social-media intelligence; or operational/tactical details. Maps, when justified by reviewed data, must show only safe country-level aggregate indicators. Do not add leader/perpetrator profile galleries. Institutional publisher marks and neutral explanatory graphics may be used where licensing and context are clear.

## 2. Audited architecture

| Area | Current implementation | Audit finding |
|---|---|---|
| Source registry | `data/reference/global_dataset_registry.json` | 153 catalogue records across 67 domains; 119 are UN SDG indicator-family discovery leads. These are not 153 acquired datasets. |
| Catalogue index | `scripts/generate_dataset_catalog_index.py` and `docs/DATASET_CATALOG_INDEX.md` | Deterministic generated index with CI drift checks. |
| Coverage dashboard | `scripts/generate_source_coverage_dashboard.py`, `output/source_coverage.html` | Search, domain/platform/status/licence-note filters, sorting, pagination and filtered CSV export already exist. It visualizes registry metadata, not country outcome values. |
| Acquisition | `scripts/acquire_public_aggregates.py`, `scripts/acquire_world_bank_wdi.py` | Source allowlists, dry-run defaults, explicit `--execute`, bounded retries/reads and local-only snapshots. |
| Provenance | intake manifests, audit/repair tools, local inventory | Checksum and structural checks are present; they do not establish factual accuracy, legal permission or publication approval. |
| Publication | `scripts/build_aggregate_exports.py` | Separate aggregate-only gate, human-review metadata, allowlisted schema and no-overwrite behaviour. |
| Legacy boundary | `scripts/build_exports.py` | Detailed export entry point remains blocked; do not restore retired detailed workflows. |
| Validation | `schema/`, `tests/`, GitHub Actions | Synthetic tests and reproducibility checks protect key contracts. |
| Documentation | `docs/`, `DATA_LICENSE.md`, `data_dictionary.md` | Extensive guidance exists; future changes must keep README, status, generated catalogue and dashboard synchronized. |

### Current evidence from the local inventory

The latest user-provided inventory reports seven manifests and seven integrity-valid pending-review snapshots, zero invalid snapshots and zero duplicate-content groups. This is local-only evidence. It does not make those sources verified or approved. Six records were shown in the supplied excerpt, so the seventh identity is not inferred here.

## 3. Gaps and risks to close

1. **Local secret/data protection:** root `.gitignore` did not yet protect the local Kaggle credential paths, `data/raw/` and the local WDI metadata folder. Use narrow ignore rules; do not ignore all of `data/manifests/`, because future public provenance may belong in Git.
2. **Registry semantics:** maintain a strict distinction between discovery leads, acquired snapshots, integrity-valid snapshots, human-reviewed sources and approved public exports. Never describe the 153 catalogue entries as 153 downloaded datasets.
3. **Source quality:** verify publisher, exact dataset/series, licence, attribution, definitions, coverage, estimation flags, revision history and overlap before acquisition or promotion. Kaggle mirrors do not replace the upstream publisher's authority.
4. **Sensitive granularity:** inspect schemas before processing. Reject person-level, victim-level, event-level, free-text and precise-location fields. Keep only safe national aggregates.
5. **Dashboard scope:** improve usability and accessibility without implying that registry counts are country coverage or verified impact. Do not draw a map until reviewed country-level values and a defensible denominator/time basis exist.
6. **Data breadth:** expand discovery only through unique, source-backed records with exact identifiers and transparent licence status. A target of 100+ actual datasets cannot be met by counting aliases, indicators from one catalogue, mirrors or unreviewed leads.
7. **Repository hygiene:** remove only files proven obsolete, generated duplicates or out-of-scope artifacts. Never delete user-local snapshots or rewrite Git history as part of routine cleanup.
8. **Release quality:** keep deterministic generation, tests, lint, dependency checks, documentation links and CI green for every PR.

## 4. Autonomous delivery plan

### Milestone 1 — baseline audit and local safety
- Record the current architecture, scope, existing features and evidence limits.
- Add narrow ignore rules for raw local downloads and credentials.
- Publish this audit/roadmap and link it from the main README.
- Preserve local data and do not delete repository files without a verified reason.

### Milestone 2 — registry and provenance quality
- Audit all registry records for unique identity, exact source URL, publisher, licence wording, geographic/time unit and duplicate/alias lineage.
- Produce a machine-readable gap report; do not silently invent missing metadata.
- Add regression tests for catalogue counts, unique identifiers, unsafe units and link/URL shape.

### Milestone 3 — safe acquisition and local review
- Add or improve source adapters only for verified public aggregate endpoints with documented terms.
- Keep dry-run as the default and require explicit execution for network writes.
- Harden archive handling, response bounds, atomic writes, manifest path containment and schema validation.
- Keep raw snapshots local and pending review; never bulk-download unreviewed leads.

### Milestone 4 — dashboard experience
- Improve responsive layout, accessible controls, clear empty/error states, filter reset, result counts, column sorting and export feedback.
- Add data-source and licence review badges only when derived from explicit registry fields.
- Add charts only for supported metadata counts; label discovery leads clearly.
- Add country-level map support only after a separate approved aggregate dataset and safe geography contract exist.

### Milestone 5 — verified dataset expansion
- Grow the catalogue with unique, traceable source records rather than artificial volume.
- Acquire a dataset only after its source, terms and national aggregate schema pass review.
- Track discovery leads, local snapshots and approved publications as separate counts.
- Do not claim 100+ acquired datasets until at least 100 distinct, independently traceable datasets have actually passed the required intake and review gates.

### Milestone 6 — release hardening
- Run the complete unit suite, compilation, Ruff, dependency consistency, shell syntax, strict registry audit, dashboard/index regeneration and whitespace checks.
- Reconcile README, data dictionary, intake guide, development status and release notes.
- Review all public assets for licence, privacy, safety and relevance.
- Merge only PRs whose exact head SHA has all required checks passing.

## Delivery progress after the initial audit

- **PR #90:** published this audit/roadmap, linked it from the README and added narrow local data/credential ignore rules.
- **PR #91:** made the licence review queue actionable at record level; descriptions without review markers are explicitly still pending human review.
- **PR #92:** improved dashboard no-results feedback, export status feedback and accessible sorting.
- **PR #93:** added local schema-name screening for obvious personal, event-level, country-pair, subnational and precise-location fields; no-name-flag results still require human review.
- **PR #94:** documented UNHCR API use limitations, terms, data dimensions and the review requirements for the local Kaggle UNHCR snapshots.

The current delivery priority is source-specific provenance and safe-granularity review of local snapshots, followed by carefully verified source expansion. The existing 153 registry entries remain catalogue leads, not 153 downloaded datasets. Country maps remain deferred until approved country-level values and a valid geography contract exist. Personal/leader/perpetrator image galleries and incident-level maps are not project features.

## 5. Completion criteria

CIVID is ready for a public research release only when the documented scope is enforced end-to-end; registry records are traceable; each published value has source, licence, methodology, coverage and review provenance; no unsafe granularity is exposed; the dashboard accurately communicates evidence state; generated outputs are reproducible; and all tests and documentation checks pass.

**Non-goal:** adding leader/perpetrator portraits, incident-level maps, tactical detail or unreviewed bulk datasets. These would undermine the project's stated civilian-protection and aggregate-only scope.


## New product proposal — global conflict context monitoring

A design specification has been drafted in [GLOBAL_CONFLICT_MONITORING_DASHBOARD.md](GLOBAL_CONFLICT_MONITORING_DASHBOARD.md). This is a proposed extension, not an implemented or live feature.

Planned components:
- Public-source conflict and humanitarian news links with scheduled refresh, source attribution, publication/retrieval timestamps, deduplication and stale/error states.
- A country-level map using only reviewed and publication-approved country/period aggregate indicators. Until such values pass the existing review and export gates, the map must show an honest unavailable state.
- Country/region research briefs covering documented background, high-level chronology, displacement and other humanitarian indicators, source disagreements and uncertainty.
- Institutional and public-role context with citations, without personal dossiers, tracking or targeting features.
- Licensed, non-graphic imagery and original interface graphics.

Candidate public sources include GDELT news discovery, official publisher RSS/Atom feeds, UN OCHA/ReliefWeb, UNHCR, UCDP, ACLED subject to its access and reuse terms, and existing World Bank/UN SDG sources. Each adapter requires individual technical, licence, attribution, privacy and data-granularity review. A candidate list is not source approval.

The current dashboard is static HTML. Real scheduled updates require a server-side adapter/cache/API layer; hard-coded headlines and browser-side API secrets are not acceptable. Refresh frequency must respect provider terms and limits and must not be marketed as guaranteed instant or complete coverage.

**Non-negotiable boundary:** no event-level incident maps, exact coordinates, tactical/operational details, person-level victim data, personal tracking or leader/perpetrator galleries. News links remain separate from verified research observations. The existing aggregate-only export gate must remain unchanged.

Implementation sequence: source registry and synthetic tests; public news adapters and cache; read-only feed API; approved aggregate map; cited research briefs; security/accessibility/release testing. See the design specification for data contracts and acceptance criteria.


## Public news ingestion foundation

The feature branch `feat/public-news-ingestion-foundation` implements a first source-backed RSS/Atom ingestion layer. It is deliberately separate from aggregate observations and exports. It fetches only publisher-attributed headline links, retains publication and retrieval timestamps, applies HTTPS host allowlists and bounded retries, and preserves last-known-good cache entries on provider failure. The initial source registry enables UN News only; other candidate publishers remain disabled pending terms review. See [PUBLIC_NEWS_INGESTION.md](PUBLIC_NEWS_INGESTION.md). This is a local cache foundation, not yet a scheduled service or dashboard API.
