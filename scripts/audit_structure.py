#!/usr/bin/env python3
"""Read-only structural audit for CIVID CSV files.

The report contains file/header/row-shape metadata only. It never emits cell values,
changes source files, promotes records, or decides whether a factual claim is true.
Run: python scripts/audit_structure.py [--format text|json] [--data-dir PATH]
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA_DIR = REPO_ROOT / "data"
PHASES = (
    "phase1_palestine",
    "phase2_sudan",
    "phase3_iran",
    "phase4_additional",
)
# True means the validator expects this file in every phase.
TABLES = {
    "events.csv": True,
    "sources.csv": True,
    "persons.csv": True,
    "entities.csv": False,
    "media.csv": False,
    "famous_victims.csv": False,
    "news_intelligence.csv": False,
    "dashboard_metadata.csv": False,
}


def inspect_csv(path: Path, required: bool) -> dict:
    """Inspect CSV structure without retaining or returning any cell values."""
    result = {
        "status": "missing",
        "required": required,
        "header_columns": 0,
        "duplicate_header_count": 0,
        "blank_header_count": 0,
        "data_rows": 0,
        "blank_lines": 0,
        "malformed_rows": 0,
    }
    if not path.is_file():
        return result

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle, strict=True)
            header = next(reader, None)
            if header is None:
                result["status"] = "empty_file"
                return result

            result["header_columns"] = len(header)
            result["duplicate_header_count"] = len(header) - len(set(header))
            result["blank_header_count"] = sum(not name.strip() for name in header)

            for row in reader:
                if not row or (len(row) == 1 and not row[0].strip()):
                    result["blank_lines"] += 1
                    continue
                result["data_rows"] += 1
                if len(row) != len(header):
                    result["malformed_rows"] += 1

        if result["duplicate_header_count"] or result["blank_header_count"]:
            result["status"] = "invalid_header"
        elif result["malformed_rows"]:
            result["status"] = "malformed_rows"
        elif result["data_rows"] == 0:
            result["status"] = "header_only"
        else:
            result["status"] = "ok"
    except (UnicodeDecodeError, csv.Error, OSError):
        result["status"] = "unreadable"
        result["malformed_rows"] += 1

    return result


def audit_dataset(
    data_dir: Path | str,
    phases: Iterable[str] = PHASES,
    tables: dict[str, bool] | None = None,
) -> dict:
    """Return aggregate structural diagnostics; never include source-row contents."""
    data_dir = Path(data_dir)
    table_rules = TABLES if tables is None else tables
    phase_results = {}
    headers_by_table = {name: {} for name in table_rules}

    for phase in phases:
        phase_dir = data_dir / phase
        phase_tables = {}
        for filename, required in table_rules.items():
            report = inspect_csv(phase_dir / filename, required)
            phase_tables[filename] = report
            if report["status"] not in {"missing", "empty_file", "unreadable"}:
                # Read only the header for cross-phase comparison.
                try:
                    with (phase_dir / filename).open(
                        "r", encoding="utf-8-sig", newline=""
                    ) as handle:
                        headers_by_table[filename][phase] = next(csv.reader(handle), [])
                except (OSError, UnicodeDecodeError, csv.Error):
                    pass
        phase_results[phase] = {
            "directory_present": phase_dir.is_dir(),
            "tables": phase_tables,
        }

    consistency = {}
    for filename, phase_headers in headers_by_table.items():
        ordered_headers = list(phase_headers.values())
        reference_header = tuple(ordered_headers[0]) if ordered_headers else ()
        mismatch_count = sum(
            tuple(header) != reference_header for header in ordered_headers[1:]
        )
        consistency[filename] = {
            "comparable_phase_count": len(phase_headers),
            "consistent": mismatch_count == 0,
            "mismatch_phase_count": mismatch_count,
        }

    file_reports = [
        report
        for phase in phase_results.values()
        for report in phase["tables"].values()
    ]
    summary = {
        "phase_count": len(phase_results),
        "files_checked": sum(report["status"] != "missing" for report in file_reports),
        "missing_required_files": sum(
            report["required"] and report["status"] == "missing"
            for report in file_reports
        ),
        "empty_required_files": sum(
            report["required"] and report["status"] == "empty_file"
            for report in file_reports
        ),
        "unreadable_files": sum(report["status"] == "unreadable" for report in file_reports),
        "invalid_headers": sum(report["status"] == "invalid_header" for report in file_reports),
        "malformed_rows": sum(report["malformed_rows"] for report in file_reports),
        "header_mismatch_tables": sum(
            item["mismatch_phase_count"] > 0 for item in consistency.values()
        ),
    }
    summary["structural_issues"] = (
        summary["missing_required_files"]
        + summary["empty_required_files"]
        + summary["unreadable_files"]
        + summary["invalid_headers"]
        + summary["malformed_rows"]
        + summary["header_mismatch_tables"]
    )

    return {
        "report_version": 1,
        "mode": "read_only_structural_audit",
        "data_directory_present": data_dir.is_dir(),
        "summary": summary,
        "header_consistency": consistency,
        "phases": phase_results,
    }


def render_text(report: dict) -> str:
    summary = report["summary"]
    lines = [
        "CIVID read-only structural audit",
        f"Phases: {summary['phase_count']}",
        f"Files checked: {summary['files_checked']}",
        f"Missing required files: {summary['missing_required_files']}",
        f"Empty required files: {summary['empty_required_files']}",
        f"Unreadable files: {summary['unreadable_files']}",
        f"Invalid headers: {summary['invalid_headers']}",
        f"Malformed rows: {summary['malformed_rows']}",
        f"Tables with cross-phase header differences: {summary['header_mismatch_tables']}",
        f"Structural issue total: {summary['structural_issues']}",
        "",
        "No CSV cell values are included in this report.",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)

    report = audit_dataset(args.data_dir)
    if args.format == "json":
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print(render_text(report))

    return 1 if report["summary"]["structural_issues"] else 0


if __name__ == "__main__":
    sys.exit(main())
