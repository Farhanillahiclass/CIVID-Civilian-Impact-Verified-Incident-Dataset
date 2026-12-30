#!/usr/bin/env python3
"""Read-only, aggregate-only audit of CIVID's year coverage (1900–2026).

Reports year buckets and date-quality counts only. It never prints source rows,
locations, notes, casualty values, or person-level information.
"""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATA = ROOT / "data"
PHASES = (
    "phase1_palestine",
    "phase2_sudan",
    "phase3_iran",
    "phase4_additional",
)
START_YEAR = 1900
END_YEAR = 2026


def parse_year(value: str) -> int | None:
    value = (value or "").strip()
    try:
        if len(value) == 10:
            parsed = date.fromisoformat(value)
        else:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except (TypeError, ValueError):
        return None
    return parsed.year


def build_coverage(data_dir: Path | str, start_year: int = START_YEAR,
                   end_year: int = END_YEAR) -> dict:
    """Return aggregate counts by year and phase; no source row values."""
    data_dir = Path(data_dir)
    counts: Counter[int] = Counter()
    phase_counts: dict[str, Counter[int]] = {phase: Counter() for phase in PHASES}
    total_rows = 0
    valid_dates = 0
    missing_dates = 0
    invalid_dates = 0
    out_of_range = 0
    file_status: dict[str, str] = {}

    for phase in PHASES:
        path = data_dir / phase / "events.csv"
        if not path.is_file():
            file_status[phase] = "missing"
            continue
        try:
            with path.open("r", encoding="utf-8-sig", newline="") as handle:
                reader = csv.DictReader(handle, strict=True)
                if not reader.fieldnames or "event_date" not in reader.fieldnames:
                    file_status[phase] = "invalid_header"
                    continue
                file_status[phase] = "readable"
                for row in reader:
                    total_rows += 1
                    raw_date = (row.get("event_date") or "").strip()
                    if not raw_date:
                        missing_dates += 1
                        continue
                    year = parse_year(raw_date)
                    if year is None:
                        invalid_dates += 1
                        continue
                    valid_dates += 1
                    if not start_year <= year <= end_year:
                        out_of_range += 1
                        continue
                    counts[year] += 1
                    phase_counts[phase][year] += 1
        except (OSError, UnicodeDecodeError, csv.Error):
            file_status[phase] = "unreadable"

    year_rows = [
        {"year": year, "records": counts[year]}
        for year in range(start_year, end_year + 1)
    ]
    covered_years = [item["year"] for item in year_rows if item["records"]]
    return {
        "mode": "read_only_historical_coverage_audit",
        "target_range": {"start_year": start_year, "end_year": end_year},
        "total_event_rows": total_rows,
        "valid_date_rows": valid_dates,
        "missing_date_rows": missing_dates,
        "invalid_date_rows": invalid_dates,
        "out_of_range_date_rows": out_of_range,
        "covered_year_count": len(covered_years),
        "empty_target_year_count": (end_year - start_year + 1) - len(covered_years),
        "covered_years": covered_years,
        "yearly_counts": year_rows,
        "phase_file_status": file_status,
        "limitations": [
            "A year with records is not necessarily comprehensively covered.",
            "Counts are source-record counts, not unique conflicts or casualty totals.",
            "Overlapping sources are not deduplicated.",
            "No source CSV is modified.",
        ],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--start-year", type=int, default=START_YEAR)
    parser.add_argument("--end-year", type=int, default=END_YEAR)
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    if args.start_year > args.end_year:
        parser.error("--start-year must be <= --end-year")
    report = build_coverage(args.data_dir, args.start_year, args.end_year)
    if args.format == "json":
        print(json.dumps(report, indent=2, sort_keys=True))
    else:
        print("CIVID historical coverage audit (aggregate metadata only)")
        print(f"Target: {args.start_year}–{args.end_year}")
        print(f"Event rows: {report['total_event_rows']}")
        print(f"Valid date rows: {report['valid_date_rows']}")
        print(f"Missing / invalid dates: {report['missing_date_rows']} / {report['invalid_date_rows']}")
        print(f"Years with records: {report['covered_year_count']}")
        print(f"Empty target years: {report['empty_target_year_count']}")
        print("Yearly record counts:")
        for item in report["yearly_counts"]:
            if item["records"]:
                print(f"  {item['year']}: {item['records']}")
        print("Counts are source records, not unique conflicts or casualty totals.")
    return 0 if not report["invalid_date_rows"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
