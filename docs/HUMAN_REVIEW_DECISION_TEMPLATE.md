# Human review decision record template

Use one copy of this template for each candidate claim or proposed record. This is a documentation aid, not a verification tool. Completing it does not make a claim verified and does not authorize automatic promotion into a canonical dataset.

Do not place victim names, contact details, precise private locations, graphic material, or operational/tactical information in this record. Keep the candidate identifier non-identifying. Link to the public source rather than copying sensitive source content.

## Candidate reference

- Non-identifying candidate ID:
- Dataset/table proposed:
- Candidate received date (UTC):
- Current workflow state: `pending_review`

## Source provenance

Record each source separately. Do not treat multiple reports that repeat the same original source as independent corroboration.

| Field | Value |
|---|---|
| Publisher / organization | |
| Public source URL | |
| Publication date (as stated by source) | |
| Accessed date (UTC) | |
| Source type (primary / secondary / other / unknown) | |
| Original source or upstream source identified? | |
| Possible overlap with another report? | |

Add more rows or a separate source entry when a candidate has multiple sources. Preserve the publisher's qualifications and uncertainty.

## Claim assessment

- Exact claim being assessed (brief, non-sensitive paraphrase):
- What the source directly states:
- What is inferred or computed:
- Unknown or unavailable fields:
- Conflicting or materially different reporting:
- Reporting period and geographic scope:
- Possible cumulative / overlapping aggregate:
- Evidence limitations:

Do not convert an unknown value to zero. Do not add overlapping totals unless a documented method establishes that the values are independent and comparable.

## Review checklist

- [ ] The public source opens and its relevant context was checked.
- [ ] Publisher, publication date, and source URL are recorded.
- [ ] The claim paraphrase preserves the source's wording and qualifications.
- [ ] Primary and secondary sources are distinguished.
- [ ] Potential upstream duplication and aggregate overlap were considered.
- [ ] Unknown values remain unknown.
- [ ] No unnecessary personal or identifying details are retained.
- [ ] No graphic imagery or operational/tactical details are included.
- [ ] Licensing and reuse restrictions were checked.
- [ ] Any factual conflict is recorded for human consideration.
- [ ] A second reviewer is required where project policy says so.

## Human decision

Choose exactly one outcome:

- [ ] `approve_for_structural_inclusion` — the reviewer considers the source and claim sufficiently documented for the project's stated inclusion criteria. This is not a claim of independent truth or official verification.
- [ ] `defer` — more evidence or clarification is needed.
- [ ] `reject` — the candidate does not meet inclusion criteria.
- [ ] `escalate_privacy_or_policy_review` — stop routine processing pending an appropriate human decision.

- Reviewer role (avoid unnecessary personal details):
- Review date (UTC):
- Decision rationale:
- Conditions or follow-up required:
- Second-review status, if applicable:

## Change-control record

- Was any source CSV changed? **No routine review decision should directly edit source CSV records.**
- If an approved change is later prepared, link its separate feature branch / pull request:
- Validation performed (command and environment):
- Test result: `not_run` / `passed` / `failed` (include evidence; never infer a pass):
- Final publication decision: requires the project's separate human release review.

---

**Important:** A reviewer decision records a process outcome. It does not establish that an underlying event or figure is independently verified. Keep the source provenance and uncertainty attached to any downstream representation.
