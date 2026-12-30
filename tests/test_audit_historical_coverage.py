"""Synthetic tests for the aggregate-only historical coverage audit."""

import csv
import tempfile
import unittest
from pathlib import Path

from scripts.audit_historical_coverage import PHASES, build_coverage, parse_year


class HistoricalCoverageAuditTests(unittest.TestCase):
    def test_parse_year_requires_valid_iso_date(self):
        self.assertEqual(parse_year("1900-01-01"), 1900)
        self.assertEqual(parse_year("2026-12-30T12:00:00Z"), 2026)
        self.assertIsNone(parse_year(""))
        self.assertIsNone(parse_year("1900-02-30"))
        self.assertIsNone(parse_year("2026"))
        self.assertIsNone(parse_year("2026-12-30garbage"))

    def test_full_target_range_includes_empty_years(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for phase in PHASES:
                folder = root / phase
                folder.mkdir()
                with (folder / "events.csv").open("w", encoding="utf-8", newline="") as handle:
                    writer = csv.DictWriter(handle, fieldnames=["event_date", "notes"])
                    writer.writeheader()
                    writer.writerow({"event_date": "1900-01-01", "notes": "private synthetic"})
                    writer.writerow({"event_date": "2026-12-30", "notes": "private synthetic"})
                    writer.writerow({"event_date": "", "notes": "private synthetic"})
            report = build_coverage(root, 1900, 2026)
        self.assertEqual(report["total_event_rows"], 12)
        self.assertEqual(report["covered_year_count"], 2)
        self.assertEqual(report["empty_target_year_count"], 125)
        self.assertEqual(report["yearly_counts"][0], {"year": 1900, "records": 4})
        self.assertEqual(report["yearly_counts"][-1], {"year": 2026, "records": 4})
        self.assertEqual(report["missing_date_rows"], 4)

    def test_invalid_date_is_counted_without_exposing_row_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for phase in PHASES:
                folder = root / phase
                folder.mkdir()
                (folder / "events.csv").write_text(
                    "event_date,notes\nnot-a-date,PRIVATE-SYNTHETIC-NOTE\n",
                    encoding="utf-8",
                )
            report = build_coverage(root, 1900, 2026)
        self.assertEqual(report["invalid_date_rows"], 4)
        self.assertNotIn("PRIVATE-SYNTHETIC-NOTE", str(report))

    def test_missing_files_are_reported_without_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            report = build_coverage(Path(directory), 1900, 2026)
        self.assertEqual(report["total_event_rows"], 0)
        self.assertEqual(report["covered_year_count"], 0)
        self.assertTrue(all(value == "missing" for value in report["phase_file_status"].values()))


if __name__ == "__main__":
    unittest.main()
