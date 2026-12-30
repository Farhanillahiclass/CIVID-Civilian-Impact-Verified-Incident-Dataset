# Staging queue audit

Run from the repository root:

```bash
python scripts/audit_staging.py
python scripts/audit_staging.py --format json
python scripts/audit_staging.py --file /path/to/pending_review.csv --format json
```

The audit is read-only. It checks the staging CSV header, candidate ID presence and duplication, required metadata, phase values, retrieval timestamps, HTTP(S) source URLs, and staging-only status/confidence vocabulary.

The output contains aggregate counts only. It does not print candidate titles, URLs, citation text, row contents, or personal-level details. It does not verify source claims, approve candidates, modify the queue, or promote records.

A non-zero exit code indicates one or more structural or metadata issues. Review the original source and the staging row locally; do not paste sensitive row contents into public issues or pull requests. A candidate remains unverified regardless of whether this audit reports zero structural issues.
