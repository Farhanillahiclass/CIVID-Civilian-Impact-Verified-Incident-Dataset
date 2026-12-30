import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.audit_intake_manifests import audit_root


class IntakeManifestAuditTests(unittest.TestCase):
    def write_snapshot(self, root: Path, content: str = "year,country_iso3,value\\n2020,PAK,12\\n"):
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
        (folder / "snapshot.manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        return data, folder / "snapshot.manifest.json"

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
            data.write_text("year,country_iso3,value\\n2020,PAK,99\\n", encoding="utf-8")
            _, errors = audit_root(root)
            self.assertTrue(any("SHA-256 mismatch" in error for error in errors))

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
            outside.write_text("year,country_iso3\\n2020,PAK\\n", encoding="utf-8")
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

    def test_reports_empty_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            count, errors = audit_root(Path(tmp))
            self.assertEqual(count, 0)
            self.assertTrue(any("No intake manifests" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
