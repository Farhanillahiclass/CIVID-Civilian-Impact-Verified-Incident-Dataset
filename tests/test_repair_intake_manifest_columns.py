import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.repair_intake_manifest_columns import repair_manifest


class ManifestColumnRepairTests(unittest.TestCase):
    def write_snapshot(self, root: Path, content: str = "year,country_iso3,value\n2020,PAK,12\n"):
        folder = root / "source"
        folder.mkdir()
        data = folder / "snapshot.csv"
        data.write_text(content, encoding="utf-8", newline="")
        manifest = {
            "file": "snapshot.csv",
            "sha256": hashlib.sha256(data.read_bytes()).hexdigest(),
            "rows": 1,
            "status": "local_snapshot_pending_human_review",
        }
        path = folder / "snapshot.manifest.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        return data, path

    def test_dry_run_does_not_modify_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, path = self.write_snapshot(root)
            before = path.read_bytes()
            ok, message = repair_manifest(path, root, apply=False)
            self.assertTrue(ok)
            self.assertIn("would add 3", message)
            self.assertEqual(path.read_bytes(), before)

    def test_apply_adds_only_columns_and_preserves_existing_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data, path = self.write_snapshot(root)
            before_hash = hashlib.sha256(data.read_bytes()).hexdigest()
            ok, message = repair_manifest(path, root, apply=True)
            item = json.loads(path.read_text(encoding="utf-8"))
            self.assertTrue(ok)
            self.assertEqual(item["columns"], ["year", "country_iso3", "value"])
            self.assertEqual(item["sha256"], before_hash)
            self.assertEqual(item["status"], "local_snapshot_pending_human_review")
            self.assertEqual(hashlib.sha256(data.read_bytes()).hexdigest(), before_hash)


    def test_refuses_approved_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, path = self.write_snapshot(root)
            item = json.loads(path.read_text(encoding="utf-8"))
            item["status"] = "approved_for_aggregate_publication"
            path.write_text(json.dumps(item), encoding="utf-8")
            before = path.read_bytes()
            ok, message = repair_manifest(path, root, apply=True)
            self.assertFalse(ok)
            self.assertIn("only pending-review", message)
            self.assertEqual(path.read_bytes(), before)
            self.assertNotIn("columns", json.loads(path.read_text(encoding="utf-8")))

    def test_refuses_empty_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data, path = self.write_snapshot(root, "year,country_iso3,value\\n")
            item = json.loads(path.read_text(encoding="utf-8"))
            item["rows"] = 0
            item["sha256"] = hashlib.sha256(data.read_bytes()).hexdigest()
            path.write_text(json.dumps(item), encoding="utf-8")
            ok, message = repair_manifest(path, root, apply=True)
            self.assertFalse(ok)
            self.assertIn("positive integer", message)
            self.assertNotIn("columns", json.loads(path.read_text(encoding="utf-8")))

    def test_refuses_checksum_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data, path = self.write_snapshot(root)
            data.write_text("year,country_iso3,value\n2020,PAK,99\n", encoding="utf-8")
            ok, message = repair_manifest(path, root, apply=True)
            self.assertFalse(ok)
            self.assertIn("SHA-256 mismatch", message)
            self.assertNotIn("columns", json.loads(path.read_text(encoding="utf-8")))

    def test_refuses_path_escape(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, path = self.write_snapshot(root)
            item = json.loads(path.read_text(encoding="utf-8"))
            item["file"] = "../../outside.csv"
            path.write_text(json.dumps(item), encoding="utf-8")
            ok, message = repair_manifest(path, root, apply=True)
            self.assertFalse(ok)
            self.assertIn("escapes the audit root", message)

    def test_refuses_row_count_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, path = self.write_snapshot(root)
            item = json.loads(path.read_text(encoding="utf-8"))
            item["rows"] = 2
            path.write_text(json.dumps(item), encoding="utf-8")
            ok, message = repair_manifest(path, root, apply=True)
            self.assertFalse(ok)
            self.assertIn("row count mismatch", message)

    def test_refuses_malformed_csv_width(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data, path = self.write_snapshot(root, "year,country_iso3,value\n2020,PAK\n")
            item = json.loads(path.read_text(encoding="utf-8"))
            item["sha256"] = hashlib.sha256(data.read_bytes()).hexdigest()
            path.write_text(json.dumps(item), encoding="utf-8")
            ok, message = repair_manifest(path, root, apply=True)
            self.assertFalse(ok)
            self.assertIn("field count different", message)

    def test_refuses_duplicate_normalised_header(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data, path = self.write_snapshot(root, "year,Year,value\n2020,2020,12\n")
            item = json.loads(path.read_text(encoding="utf-8"))
            item["sha256"] = hashlib.sha256(data.read_bytes()).hexdigest()
            path.write_text(json.dumps(item), encoding="utf-8")
            ok, message = repair_manifest(path, root, apply=True)
            self.assertFalse(ok)
            self.assertIn("duplicate columns", message)

    def test_refuses_existing_columns_without_overwriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _, path = self.write_snapshot(root)
            item = json.loads(path.read_text(encoding="utf-8"))
            item["columns"] = ["wrong"]
            path.write_text(json.dumps(item), encoding="utf-8")
            before = path.read_bytes()
            ok, message = repair_manifest(path, root, apply=True)
            self.assertFalse(ok)
            self.assertIn("refusing to overwrite", message)
            self.assertEqual(path.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
