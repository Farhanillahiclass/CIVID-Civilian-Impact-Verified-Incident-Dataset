import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.inventory_local_datasets import build_inventory, inspect_manifest


class LocalDatasetInventoryTests(unittest.TestCase):
    def write_snapshot(self, root: Path, folder: str, content: bytes, *, source_id: str):
        directory = root / folder
        directory.mkdir(parents=True)
        data_path = directory / "sample.csv"
        data_path.write_bytes(content)
        manifest = {
            "source_id": source_id,
            "publisher": "Synthetic test publisher",
            "file": "sample.csv",
            "sha256": hashlib.sha256(content).hexdigest(),
            "rows": 1,
            "columns": ["country_iso3", "year", "value"],
            "status": "local_snapshot_pending_human_review",
        }
        manifest_path = directory / "sample.manifest.json"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        return manifest_path

    def test_inventory_counts_valid_local_pending_snapshot_without_approval(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_snapshot(root, "source-a", b"country_iso3,year,value\nPAK,2020,1\n", source_id="source-a")
            inventory = build_inventory(root)
        self.assertEqual(inventory["manifest_count"], 1)
        self.assertEqual(inventory["valid_snapshot_count"], 1)
        self.assertEqual(inventory["invalid_snapshot_count"], 0)
        self.assertEqual(inventory["status_counts"], {"local_snapshot_pending_human_review": 1})
        self.assertEqual(inventory["datasets"][0]["state"], "integrity_valid_pending_review")

    def test_inventory_detects_duplicate_file_content(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            payload = b"country_iso3,year,value\nPAK,2020,1\n"
            self.write_snapshot(root, "source-a", payload, source_id="source-a")
            self.write_snapshot(root, "source-b", payload, source_id="source-b")
            inventory = build_inventory(root)
        self.assertEqual(len(inventory["duplicate_content_groups"]), 1)
        self.assertEqual(inventory["valid_snapshot_count"], 2)

    def test_inventory_reports_checksum_mismatch(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            manifest = self.write_snapshot(
                root, "source-a", b"country_iso3,year,value\nPAK,2020,1\n", source_id="source-a"
            )
            data_path = manifest.parent / "sample.csv"
            data_path.write_bytes(b"country_iso3,year,value\nPAK,2020,2\n")
            inventory = build_inventory(root)
        self.assertEqual(inventory["invalid_snapshot_count"], 1)
        self.assertIn("SHA-256 mismatch", inventory["datasets"][0]["errors"][0])

    def test_inventory_rejects_manifest_path_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "root"
            root.mkdir()
            outside = Path(directory) / "outside.manifest.json"
            outside.write_text("{}", encoding="utf-8")
            result = inspect_manifest(outside, root)
        self.assertEqual(result["state"], "invalid")

    def test_inventory_requires_existing_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(FileNotFoundError):
                build_inventory(Path(directory) / "missing")


    def test_inventory_reports_file_race_during_checksum(self):
        from unittest.mock import patch
        from scripts import inventory_local_datasets as inventory_module

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_snapshot(
                root, "source-a", b"country_iso3,year,value\\nPAK,2020,1\\n", source_id="source-a"
            )
            with patch.object(inventory_module, "sha256_file", side_effect=OSError("file disappeared")):
                inventory = build_inventory(root)
        self.assertEqual(inventory["invalid_snapshot_count"], 1)
        self.assertIn("cannot hash referenced file", inventory["datasets"][0]["errors"][0])
\n    def test_empty_inventory_is_explicit_not_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            inventory = build_inventory(Path(directory))
        self.assertEqual(inventory["manifest_count"], 0)
        self.assertEqual(inventory["valid_snapshot_count"], 0)
        self.assertEqual(inventory["invalid_snapshot_count"], 0)


if __name__ == "__main__":
    unittest.main()
