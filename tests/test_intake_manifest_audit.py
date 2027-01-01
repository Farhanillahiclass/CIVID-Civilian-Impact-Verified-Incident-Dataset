import hashlib
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from scripts.audit_intake_manifests import audit_root


class IntakeManifestAuditTests(unittest.TestCase):
    def write_snapshot(self, root: Path, content: str = "year,country_iso3,value\n2020,PAK,12\n"):
        folder = root / "source"
        folder.mkdir()
        data = folder / "snapshot.csv"
        data.write_text(content, encoding="utf-8", newline="")
        manifest = {
            "file": "snapshot.csv",
            "sha256": hashlib.sha256(data.read_bytes()).hexdigest(),
            "rows": 1,
            "columns": ["year", "country_iso3", "value"],
            "status": "local_snapshot_pending_human_review",
        }
        manifest_path = folder / "snapshot.manifest.json"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        return data, manifest_path

    def test_accepts_matching_manifest_and_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_snapshot(root)
            count, errors = audit_root(root)
            self.assertEqual(count, 1)
            self.assertEqual(errors, [])

    def test_detects_checksum_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data, _ = self.write_snapshot(root)
            data.write_text("year,country_iso3,value\n2020,PAK,99\n", encoding="utf-8")
            _, errors = audit_root(root)
            self.assertTrue(any("SHA-256 mismatch" in error for error in errors))

    def test_reports_unreadable_snapshot_without_crashing_audit(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_snapshot(root)
            with patch(
                "scripts.audit_intake_manifests.sha256_file",
                side_effect=PermissionError("access denied"),
            ):
                count, errors = audit_root(root)
            self.assertEqual(count, 1)
            self.assertTrue(any("cannot read referenced file for SHA-256" in error for error in errors))

    def test_detects_row_count_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data, manifest_path = self.write_snapshot(root)
            item = json.loads(manifest_path.read_text(encoding="utf-8"))
            item["sha256"] = hashlib.sha256(data.read_bytes()).hexdigest()
            item["rows"] = 2
            manifest_path.write_text(json.dumps(item), encoding="utf-8")
            _, errors = audit_root(root)
            self.assertTrue(any("row count mismatch" in error for error in errors))

    def test_rejects_manifest_path_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "source"
            folder.mkdir()
            outside = root.parent / "outside.csv"
            outside.write_text("year,country_iso3\n2020,PAK\n", encoding="utf-8")
            item = {
                "file": "../../outside.csv",
                "sha256": hashlib.sha256(outside.read_bytes()).hexdigest(),
                "rows": 1,
                "columns": ["year", "country_iso3"],
                "status": "pending",
            }
            (folder / "escape.manifest.json").write_text(json.dumps(item), encoding="utf-8")
            _, errors = audit_root(root)
            self.assertTrue(any("escapes the audit root" in error for error in errors))

    def test_rejects_non_object_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "source"
            folder.mkdir()
            (folder / "invalid.manifest.json").write_text("[]", encoding="utf-8")
            _, errors = audit_root(root)
            self.assertTrue(any("root must be a JSON object" in error for error in errors))


    def test_rejects_empty_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data, manifest_path = self.write_snapshot(root, "year,country_iso3,value\\n")
            item = json.loads(manifest_path.read_text(encoding="utf-8"))
            item["rows"] = 0
            item["sha256"] = hashlib.sha256(data.read_bytes()).hexdigest()
            manifest_path.write_text(json.dumps(item), encoding="utf-8")
            _, errors = audit_root(root)
            self.assertTrue(any("positive integer" in error for error in errors))

    def test_rejects_non_pending_manifest_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, manifest_path = self.write_snapshot(root)
            item = json.loads(manifest_path.read_text(encoding="utf-8"))
            item["status"] = "approved_for_aggregate_publication"
            manifest_path.write_text(json.dumps(item), encoding="utf-8")
            _, errors = audit_root(root)
            self.assertTrue(any("status must remain local_snapshot_pending_human_review" in error for error in errors))

    def test_intake_schema_requires_non_empty_snapshot(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads(
            (root / "schema" / "aggregate_intake_manifest.schema.json").read_text(encoding="utf-8")
        )
        self.assertEqual(schema["properties"]["rows"]["minimum"], 1)
        self.assertEqual(schema["properties"]["status"]["const"], "local_snapshot_pending_human_review")

    def test_reports_empty_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            count, errors = audit_root(Path(tmp))
            self.assertEqual(count, 0)
            self.assertTrue(any("No intake manifests" in error for error in errors))

    def test_rejects_empty_manifest_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, manifest_path = self.write_snapshot(root)
            item = json.loads(manifest_path.read_text(encoding="utf-8"))
            item["status"] = " "
            manifest_path.write_text(json.dumps(item), encoding="utf-8")
            _, errors = audit_root(root)
            self.assertTrue(any("status must be a non-empty string" in error for error in errors))

    def test_rejects_duplicate_manifest_columns_after_normalisation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, manifest_path = self.write_snapshot(root)
            item = json.loads(manifest_path.read_text(encoding="utf-8"))
            item["columns"] = ["country-code", "country code", "year"]
            manifest_path.write_text(json.dumps(item), encoding="utf-8")
            _, errors = audit_root(root)
            self.assertTrue(any("manifest columns contain duplicates" in error for error in errors))

    def test_detects_malformed_csv_row_width_without_printing_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data, manifest_path = self.write_snapshot(root, "year,country_iso3,value\n2020,PAK\n")
            item = json.loads(manifest_path.read_text(encoding="utf-8"))
            item["sha256"] = hashlib.sha256(data.read_bytes()).hexdigest()
            manifest_path.write_text(json.dumps(item), encoding="utf-8")
            _, errors = audit_root(root)
            self.assertTrue(any("field count different from its header" in error for error in errors))
            self.assertFalse(any("2020" in error or "PAK" in error for error in errors))

    def test_rejects_non_string_file_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, manifest_path = self.write_snapshot(root)
            item = json.loads(manifest_path.read_text(encoding="utf-8"))
            item["file"] = None
            manifest_path.write_text(json.dumps(item), encoding="utf-8")
            _, errors = audit_root(root)
            self.assertTrue(any("file must be a non-empty relative path" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
