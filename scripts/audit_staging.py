#!/usr/bin/env python3
"""Aggregate-only audit for the CIVID pending-review staging queue.

This tool reads candidate metadata and reports counts only. It never prints
candidate titles, URLs, citations, row values, or personal-level information.
It does not modify files, verify claims, or promote candidates.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_FILE = ROOT / "data" / "staging" / "pending_review.csv"
FIELDS = [
    "staging_id", "fetched_at", "phase", "source_system", "query_used",
    "title", "date_or_modified", "org_or_source", "url", "citation_text",
    "verification_status", "confidence_level", "notes",
]
PHASES = {"1", "2", "3", "4"}
STATUSES = {"unverified"}
CONFIDENCE = {"low", "medium", "high"}


def valid_http_url(value: str) -> bool:
    parsed = urlparse(value.strip())
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def valid_timestamp(value: str) -> bool:
    try:
        datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return False
    return True


def audit_staging(path: Path | str) -> dict:
    """Return aggregate diagnostics without exposing candidate-row contents."""
    path = Path(path)
    result = {
        "file_status": "missing",
        "rows": 0,
        "duplicate_id_rows": 0,
        "blank_id_rows": 0,
        "missing_required_field_rows": 0,
        "invalid_phase_rows": 0,
        "invalid_timestamp_rows": 0,
        "invalid_url_rows": 0,
        "invalid_status_rows": 0,
        "invalid_confidence_rows": 0,
        "csv_parse_errors": 0,
        "header_errors": 0,
        "malformed_row_width_rows": 0,
    }
    if not path.is_file():
        result["issue_count"] = 0
        return {"mode": "read_only_staging_audit", **result}

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle, strict=True)
            if reader.fieldnames != FIELDS:
                result["file_status"] = "invalid_header"
                result["header_errors"] = 1
                result["issue_count"] = 1
                return {"mode": "read_only_staging_audit", **result}

            result["file_status"] = "header_only"
            seen_ids = set()
            for row in reader:
                result["rows"] += 1
                if None in row or any(value is None for value in row.values()):
                    result["malformed_row_width_rows"] += 1
                sid = (row.get("staging_id") or "").strip()
                if not sid:
                    result["blank_id_rows"] += 1
                elif sid in seen_ids:
                    result["duplicate_id_rows"] += 1
                else:
                    seen_ids.add(sid)

                required = ("staging_id", "fetched_at", "phase", "source_system", "title", "url")
                if any(not (row.get(field) or "").strip() for field in required):
                    result["missing_required_field_rows"] += 1
                if (row.get("phase") or "").strip() not in PHASES:
                    result["invalid_phase_rows"] += 1
                if not valid_timestamp(row.get("fetched_at") or ""):
                    result["invalid_timestamp_rows"] += 1
                if not valid_http_url(row.get("url") or ""):
                    result["invalid_url_rows"] += 1
                if (row.get("verification_status") or "").strip() not in STATUSES:
                    result["invalid_status_rows"] += 1
                if (row.get("confidence_level") or "").strip() not in CONFIDENCE:
                    result["invalid_confidence_rows"] += 1

        if result["rows"]:
            result["file_status"] = "populated"
    except (OSError, UnicodeDecodeError, csv.Error):
        result["file_status"] = "unreadable"
        result["csv_parse_errors"] = 1

    issue_keys = (
        "duplicate_id_rows", "blank_id_rows", "missing_required_field_rows",
        "invalid_phase_rows", "invalid_timestamp_rows", "invalid_url_rows",
        "invalid_status_rows", "invalid_confidence_rows", "csv_parse_errors",
        "header_errors", "malformed_row_width_rows",
    )
    result["issue_count"] = sum(result[key] for key in issue_keys)
    return {"mode": "read_only_staging_audit", **result}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", type=Path, default=DEFAULT_FILE)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    report = audit_staging(args.file)

    if args.format == "json":
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print("CIVID staging queue audit (aggregate metadata only)")
        for key, value in report.items():
            if key != "mode":
                print(f"{key}: {value}")
        print("Candidate row values are never included.")

    return 1 if report.get("issue_count", 0) else 0


if __name__ == "__main__":
    sys.exit(main())
