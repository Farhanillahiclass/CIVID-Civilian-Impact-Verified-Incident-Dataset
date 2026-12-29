# Read-only structural audit

CIVID includes `scripts/audit_structure.py` for a quick structural inventory of phase CSV files.

## Run

```bash
python scripts/audit_structure.py
python scripts/audit_structure.py --format json
python scripts/audit_structure.py --data-dir /path/to/civid/data --format json
```

## What it checks

- Required core files are present in each configured phase.
- CSV files can be decoded and parsed.
- Headers do not contain blank or duplicate column names.
- Data rows have the same number of fields as the header.
- Header layouts are consistent across phases for the same table.
- Empty files and header-only files are distinguished from populated files.

## Privacy and data-integrity boundaries

The report contains only aggregate structural metadata: file status, column counts, row counts, and issue counts. It does not print or retain CSV cell values. It does not modify source files, infer missing values, deduplicate records, validate factual claims, or promote candidate records.

A non-zero exit code means a structural issue was detected. Review the report and source documentation before making any data change. A header difference is a review signal, not permission to rewrite a source table.
