"""Synthetic tests for the read-only CIVID structural audit."""

import json
import tempfile
import unittest
from pathlib import Path

from scripts.audit_structure import audit_dataset, inspect_csv, render_text


class InspectCsvTests(unittest.TestCase):
    def test_counts_rows_without_exposing_cell_values(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.csv"
            path.write_text(
                "record_id,event_id\nSYN-001,EVT-001\nPRIVATE-SYNTHETIC-NAME,EVT-002\n",
                encoding="utf-8",
            )
            report = inspect_csv(path, required=True)
            self.assertEqual(report["status"], "ok")
            self.assertEqual(report["data_rows"], 2)
            self.assertNotIn("PRIVATE-SYNTHETIC-NAME", json.dumps(report))

    def test_detects_malformed_row_width(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.csv"
            path.write_text("a,b\n1,2\n3\n", encoding="utf-8")
            report = inspect_csv(path, required=True)
            self.assertEqual(report["status"], "malformed_rows")
            self.assertEqual(report["malformed_rows"], 1)

    def test_detects_duplicate_and_blank_headers(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "events.csv"
            path.write_text("id,id,\n", encoding="utf-8")
            report = inspect_csv(path, required=True)
            self.assertEqual(report["status"], "invalid_header")
            self.assertEqual(report["duplicate_header_count"], 1)
            self.assertEqual(report["blank_header_count"], 1)

    def test_distinguishes_missing_empty_and_header_only_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(inspect_csv(root / "missing.csv", True)["status"], "missing")
            empty = root / "empty.csv"
            empty.write_text("", encoding="utf-8")
            self.assertEqual(inspect_csv(empty, True)["status"], "empty_file")
            header_only = root / "header.csv"
            header_only.write_text("id,name\n", encoding="utf-8")
            self.assertEqual(inspect_csv(header_only, True)["status"], "header_only")


class DatasetAuditTests(unittest.TestCase):
    def test_reports_cross_phase_header_drift_and_required_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for phase in ("phase_a", "phase_b"):
                (root / phase).mkdir()
                (root / phase / "events.csv").write_text(
                    "id,event\n", encoding="utf-8"
                )
            (root / "phase_b" / "events.csv").write_text(
                "id,event,extra\n", encoding="utf-8"
            )
            (root / "phase_a" / "sources.csv").write_text("", encoding="utf-8")

            report = audit_dataset(
                root,
                phases=("phase_a", "phase_b"),
                tables={"events.csv": True, "sources.csv": True},
            )
            self.assertEqual(report["summary"]["missing_required_files"], 1)
            self.assertEqual(report["summary"]["empty_required_files"], 1)
            self.assertEqual(report["summary"]["header_mismatch_tables"], 1)
            self.assertEqual(report["summary"]["structural_issues"], 3)
            self.assertFalse(report["header_consistency"]["events.csv"]["consistent"])
            self.assertEqual(
                report["header_consistency"]["events.csv"]["mismatch_phase_count"], 1
            )

    def test_text_report_is_aggregate_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "phase_a").mkdir()
            (root / "phase_a" / "events.csv").write_text(
                "id\nSYNTHETIC-ROW-VALUE\n", encoding="utf-8"
            )
            report = audit_dataset(
                root,
                phases=("phase_a",),
                tables={"events.csv": True},
            )
            rendered = render_text(report)
            self.assertIn("Files checked: 1", rendered)
            self.assertNotIn("SYNTHETIC-ROW-VALUE", rendered)


if __name__ == "__main__":
    unittest.main()
