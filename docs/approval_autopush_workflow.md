# CIVID — Human Review & Safe Publishing Workflow

## Human-in-the-loop data workflow

1. **Discover** candidate sources with `scripts/daily_update.py`. New candidates belong in
   `data/staging/pending_review.csv`, not in verified production tables.
2. **Review** each candidate against its original source. Record source identity, URL,
   publication date and a precise citation. Keep uncertainty explicit.
3. **Reject or defer** candidates that cannot be verified. Record a reason in the review
   queue; do not fill missing facts by inference.
4. **Promote** only individually reviewed entries with `scripts/promote_entry.py`.
5. **Validate and build** with `python scripts/run_pipeline.py`. The routine pipeline
   validates first and does not automatically renumber source records.
6. **Review generated diffs** before publishing. A human must approve the pull request
   before any changes reach the default branch.

## Safe publisher

`scripts/github_autopush.py` is a convenience tool for derived artefacts only.

```bash
python scripts/github_autopush.py
python scripts/github_autopush.py --push
```

Safety rules:

- Refuses to run from `main` or `master`; publishing is limited to the current feature branch.
- Runs validation before generating derived outputs.
- Does not run record renumbering.
- Stages only `exports/` and `output/`; it never uses `git add -A`.
- Refuses to continue if the Git index already contains staged files, preventing unrelated staged work from being included.
- Never stages source datasets, staging queues, scripts, documentation or unrelated files.
- A push is not a merge. Open a pull request and require human review before merging.

## Scheduling

Automated discovery may run on a schedule, but it must only create review candidates.
Do not schedule unattended promotion or publication of factual records. Any scheduled
build/publish job should run on an isolated feature branch and retain a reviewable diff.

## Data ethics

CIVID is a humanitarian research dataset. Preserve source provenance, distinguish reported
figures from independently verified facts, and represent unknown information as unknown.
Do not add private personal data, graphic victim imagery, tactical details or operational
information that could facilitate violence.
