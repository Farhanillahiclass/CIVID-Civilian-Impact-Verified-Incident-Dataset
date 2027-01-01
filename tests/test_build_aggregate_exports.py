"""Synthetic tests for the aggregate-only publication gate."""
import csv
import hashlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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
            {"country_name": "Pakistan", "country_iso3": "PAK", "year": "2020",
             "indicator_code": "TEST.1", "indicator_name": "Test indicator",
             "value": "", "unit": "persons"},
        ]
        self.write_rows()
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

    def write_rows(self):
        with self.data.open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=exports.SOURCE_COLUMNS)
            writer.writeheader()
            writer.writerows(self.rows)

    def refresh_integrity(self):
        self.manifest["sha256"] = hashlib.sha256(self.data.read_bytes()).hexdigest()
        self.manifest["rows"] = len(self.rows)
        self.save_manifest()

    def save_manifest(self):
        self.manifest_path.write_text(json.dumps(self.manifest), encoding="utf-8")

    def test_exports_only_allowlisted_aggregate_columns_and_preserves_missing(self):
        path = exports.write_export(self.manifest_path, self.intake, self.output)
        with path.open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            self.assertEqual(reader.fieldnames, list(exports.OUTPUT_COLUMNS))
            result = next(reader)
        self.assertEqual(result["value"], "")
        self.assertNotIn("country_name", result)
        self.assertTrue(path.with_suffix(".manifest.json").is_file())

    def test_rejects_pending_human_review(self):
        self.manifest["status"] = "local_snapshot_pending_human_review"
        self.save_manifest()
        with self.assertRaisesRegex(exports.ExportError, "not explicitly approved"):
            exports.write_export(self.manifest_path, self.intake, self.output)


    def test_rejects_empty_snapshot(self):
        self.rows = []
        self.write_rows()
        self.refresh_integrity()
        with self.assertRaisesRegex(exports.ExportError, "positive integer"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)


    def test_accepts_timezone_aware_review_datetime(self):
        self.manifest["human_review"]["reviewed_at"] = "2026-12-30T12:00:00Z"
        self.save_manifest()
        manifest, rows = exports.load_reviewed_snapshot(self.manifest_path, self.intake)
        self.assertEqual(manifest["human_review"]["reviewed_at"], "2026-12-30T12:00:00Z")
        self.assertEqual(len(rows), 1)

    def test_rejects_naive_review_datetime(self):
        self.manifest["human_review"]["reviewed_at"] = "2026-12-30T12:00:00"
        self.save_manifest()
        with self.assertRaisesRegex(exports.ExportError, "ISO date or datetime"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)


    def test_public_writer_rechecks_source_checksum(self):
        self.data.write_text(
            ",".join(exports.SOURCE_COLUMNS) + "\\nPakistan,PAK,2020,TEST.1,Test indicator,,persons\\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(exports.ExportError, "SHA-256"):
            exports.write_export(self.manifest_path, self.intake, self.output)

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


    def test_rejects_three_letter_region_code_as_country(self):
        self.rows[0]["country_iso3"] = "HIC"
        self.write_rows()
        self.refresh_integrity()
        with self.assertRaisesRegex(exports.ExportError, "ISO 3166"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)

    def test_rejects_duplicate_country_year_indicator(self):
        self.rows.append(dict(self.rows[0]))
        self.write_rows()
        self.manifest["rows"] = 2
        self.manifest["sha256"] = hashlib.sha256(self.data.read_bytes()).hexdigest()
        self.save_manifest()
        with self.assertRaisesRegex(exports.ExportError, "Duplicate"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)


    def test_json_schemas_match_runtime_export_contract(self):
        root = Path(__file__).resolve().parents[1]
        row_schema = json.loads(
            (root / "schema" / "aggregate_snapshot_row.schema.json").read_text(encoding="utf-8")
        )
        manifest_schema = json.loads(
            (root / "schema" / "aggregate_snapshot_manifest.schema.json").read_text(encoding="utf-8")
        )
        self.assertEqual(row_schema["required"], list(exports.SOURCE_COLUMNS))
        self.assertEqual(row_schema["properties"]["year"]["type"], "string")
        self.assertEqual(row_schema["properties"]["value"]["type"], "string")
        self.assertEqual(
            manifest_schema["properties"]["columns"]["const"],
            list(exports.SOURCE_COLUMNS),
        )
        self.assertEqual(
            manifest_schema["properties"]["status"]["const"],
            exports.APPROVED_STATUS,
        )
        self.assertEqual(manifest_schema["properties"]["rows"]["minimum"], 1)
        self.assertIn(
            "runtime",
            row_schema["properties"]["country_iso3"]["description"].lower(),
        )

    def test_refuses_overwrite(self):
        exports.write_export(self.manifest_path, self.intake, self.output)
        with self.assertRaisesRegex(exports.ExportError, "overwrite"):
            exports.write_export(self.manifest_path, self.intake, self.output)

    def test_rejects_snapshot_path_escape(self):
        self.manifest["file"] = "../outside.csv"
        self.save_manifest()
        with self.assertRaisesRegex(exports.ExportError, "escapes"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)

    def test_rejects_non_http_source_url(self):
        self.manifest["source_url"] = "file:///tmp/source.csv"
        self.save_manifest()
        with self.assertRaisesRegex(exports.ExportError, "HTTP or HTTPS"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)

    def test_rejects_source_urls_with_credentials_or_malformed_authority(self):
        for url in (
            "https://user:password@example.org/data",
            "https://example.org:99999/data",
            "https://example.org/data ",
            "https://example.org/\ndata",
        ):
            with self.subTest(url=url):
                self.manifest["source_url"] = url
                self.save_manifest()
                with self.assertRaisesRegex(exports.ExportError, "absolute HTTP or HTTPS URL"):
                    exports.load_reviewed_snapshot(self.manifest_path, self.intake)

    def test_rejects_invalid_human_review_date(self):
        self.manifest["human_review"]["reviewed_at"] = "yesterday"
        self.save_manifest()
        with self.assertRaisesRegex(exports.ExportError, "ISO date or datetime"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)

    def test_rejects_extra_csv_fields(self):
        self.data.write_text(
            ",".join(exports.SOURCE_COLUMNS) + "\nExample,AAA,2020,TEST.1,Test indicator,,persons,extra\n",
            encoding="utf-8",
        )
        self.refresh_integrity()
        with self.assertRaisesRegex(exports.ExportError, "row width"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)

    def test_rejects_missing_csv_fields(self):
        self.data.write_text(
            ",".join(exports.SOURCE_COLUMNS) + "\nExample,AAA,2020,TEST.1,Test indicator,\n",
            encoding="utf-8",
        )
        self.refresh_integrity()
        with self.assertRaisesRegex(exports.ExportError, "row width"):
            exports.load_reviewed_snapshot(self.manifest_path, self.intake)

    def test_rolls_back_csv_if_sidecar_publication_fails(self):
        real_link = os.link
        calls = 0

        def fail_second_link(source, destination):
            nonlocal calls
            calls += 1
            if calls == 2:
                raise OSError("simulated sidecar publication failure")
            return real_link(source, destination)

        with patch("scripts.build_aggregate_exports.os.link", side_effect=fail_second_link):
            with self.assertRaisesRegex(OSError, "simulated"):
                exports.write_export(self.manifest_path, self.intake, self.output)
        self.assertFalse((self.output / "sample_source.csv").exists())
        self.assertFalse((self.output / "sample_source.manifest.json").exists())
        self.assertEqual(list(self.output.iterdir()), [])

    def test_refuses_existing_sidecar_without_creating_csv(self):
        self.output.mkdir()
        (self.output / "sample_source.manifest.json").write_text("reserved", encoding="utf-8")
        with self.assertRaisesRegex(exports.ExportError, "overwrite"):
            exports.write_export(self.manifest_path, self.intake, self.output)
        self.assertFalse((self.output / "sample_source.csv").exists())


    def test_preserves_reported_zero_separately_from_missing_value(self):
        self.rows.append({
            "country_name": "Pakistan",
            "country_iso3": "PAK",
            "year": "2021",
            "indicator_code": "TEST.1",
            "indicator_name": "Test indicator",
            "value": "0",
            "unit": "persons",
        })
        self.write_rows()
        self.refresh_integrity()

        path = exports.write_export(self.manifest_path, self.intake, self.output)
        with path.open(encoding="utf-8", newline="") as stream:
            values = [row["value"] for row in csv.DictReader(stream)]

        self.assertEqual(values, ["", "0"])



if __name__ == "__main__":
    unittest.main()
