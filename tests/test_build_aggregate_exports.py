"""Synthetic tests for the aggregate-only publication gate."""
import csv
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts import build_aggregate_exports as exports


class AggregateExportTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.intake = self.root / "intake"
        self.intake.mkdir()
        self.output = self.root / "output"
        self.data = self.intake / "sample.csv"
        self.rows = [
            {"country_name": "Example", "country_iso3": "AAA", "year": "2020",
             "indicator_code": "TEST.1", "indicator_name": "Test indicator",
             "value": "", "unit": "persons"},
        ]
        with self.data.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=exports.SOURCE_COLUMNS)
            writer.writeheader()
            writer.writerows(self.rows)
        self.manifest_path = self.intake / "sample.manifest.json"
        self.manifest = {
            "source_id": "sample_source", "publisher": "Example publisher",
            "source_url": "https://example.org/data", "licence": "CC BY 4.0",
            "definitions": "Synthetic test definition", "coverage": "Example country",
            "reporting_period": "2020", "estimation_flags": "Not estimated",
            "overlap_review": "Single source; no combination performed",
            "human_review": {"reviewer": "Test reviewer", "reviewed_at": "2026-12-30",
                             "approval_reference": "TEST-APPROVAL-1"},
            "file": "sample.csv", "sha256": hashlib.sha256(self.data.read_bytes()).hexdigest(),
            "rows": 1, "columns": list(exports.SOURCE_COLUMNS),
            "status": exports.APPROVED_STATUS,
        }
        self.save_manifest()

    def tearDown(self):
        self.temp.cleanup()

    def save_manifest(self):
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")

    def test_exports_only_allowlisted_aggregate_columns_and_preserves_missing(self):
        manifest, rows = exports.load_reviewed_snapshot(self.manifest_path, self.intake)
        path = exports.write_export(manifest, rows, self.output)
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(reader.fieldnames, list(exports.OUTPUT_COLUMNS))
            result = next(reader)
        self.assertEqual(result["value"], "")
        self.assertNotIn("country_name", result)

    def test_rejects_pending_human_review(self):
        self.manifest["status"] = "local_snapshot_pending_human_review"
        self.save_manifest()
        with self.assertRaisesRegex(exports.ExportError, "not explicitly approved"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)

    def test_rejects_missing_licence_metadata(self):
        self.manifest["licence"] = ""
        self.save_manifest()
        with self.assertRaisesRegex(exports.ExportError, "licence"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)

    def test_rejects_unsafe_or_unexpected_columns(self):
        self.manifest["columns"] = [*exports.SOURCE_COLUMNS, "person_name"]
        self.save_manifest()
        with self.assertRaisesRegex(exports.ExportError, "approved aggregate schema"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)

    def test_rejects_duplicate_country_year_indicator(self):
        self.rows.append(dict(self.rows[0]))
        with self.data.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=exports.SOURCE_COLUMNS)
            writer.writeheader()
            writer.writerows(self.rows)
        self.manifest["rows"] = 2
        self.manifest["sha256"] = hashlib.sha256(self.data.read_bytes()).hexdigest()
        self.save_manifest()
        with self.assertRaisesRegex(exports.ExportError, "Duplicate"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)

    def test_refuses_overwrite(self):
        manifest, rows = exports.load_reviewed_snapshot(self.manifest_path, self.intake)
        exports.write_export(manifest, rows, self.output)
        with self.assertRaisesRegex(exports.ExportError, "overwrite"):
            exports.write_export(manifest, rows, self.output)

    def test_rejects_snapshot_path_escape(self):
        self.manifest["file"] = "../outside.csv"
        self.save_manifest()
        with self.assertRaisesRegex(exports.ExportError, "escapes"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)


if __name__ == "__main__":
    unittest.main()
