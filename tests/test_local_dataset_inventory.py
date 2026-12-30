import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from scripts.inventory_local_datasets import build_inventory, inspect_manifest


class LocalDatasetInventoryTests(unittest.TestCase):
    def write_snapshot(self, root: Path, folder: str, content: bytes, *, source_id: str, columns=None):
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
            "columns": columns or ["country_iso3", "year", "value"],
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

    def test_inventory_flags_person_identifier_columns_without_reading_or_deleting_data(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_snapshot(
                root, "source-a",
                b"country_iso3,year,person_id\nPAK,2020,synthetic-id\n",
                source_id="source-a", columns=["country_iso3", "year", "person_id"],
            )
            inventory = build_inventory(root)
        entry = inventory["datasets"][0]
        self.assertEqual(entry["state"], "integrity_valid_pending_review")
        self.assertEqual(entry["schema_review_state"], "flagged_for_manual_schema_review")
        self.assertIn("personal_or_precise_location_field: person_id", entry["schema_warnings"])
        self.assertEqual(inventory["schema_flagged_count"], 1)

    def test_inventory_screens_actual_csv_header_not_only_manifest_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_snapshot(
                root, "source-a",
                b"country_iso3,year,person_id\nPAK,2020,synthetic-id\n",
                source_id="source-a",
                columns=["country_iso3", "year", "value"],
            )
            entry = build_inventory(root)["datasets"][0]
        self.assertEqual(entry["state"], "invalid")
        self.assertIn(
            "personal_or_precise_location_field: person_id",
            entry["schema_warnings"],
        )
        self.assertIn("declared_columns_do_not_match_csv_header", entry["schema_warnings"])
        self.assertEqual(entry["schema_review_state"], "flagged_for_manual_schema_review")

    def test_inventory_accepts_header_labels_with_equivalent_normalised_names(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_snapshot(
                root, "source-a",
                b"Country ISO3,Year,Value\\nPAK,2020,1\\n",
                source_id="source-a",
                columns=["country_iso3", "year", "value"],
            )
            entry = build_inventory(root)["datasets"][0]
        self.assertEqual(entry["state"], "integrity_valid_pending_review")
        self.assertEqual(entry["schema_warnings"], [])
        self.assertEqual(
            entry["schema_review_state"],
            "no_name_flags_detected_manual_review_still_required",
        )

    def test_inventory_flags_unreadable_or_missing_csv_header(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_snapshot(root, "source-a", b"", source_id="source-a")
            entry = build_inventory(root)["datasets"][0]
        self.assertIn("csv_header_missing_or_empty", entry["schema_warnings"])
        self.assertEqual(entry["state"], "invalid")

    def test_no_column_name_flags_do_not_mean_schema_approval(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.write_snapshot(
                root, "source-a", b"country_iso3,year,value\nPAK,2020,1\n",
                source_id="source-a",
            )
            entry = build_inventory(root)["datasets"][0]
        self.assertEqual(entry["schema_warnings"], [])
        self.assertEqual(
            entry["schema_review_state"],
            "no_name_flags_detected_manual_review_still_required",
        )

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

    def test_inventory_handles_manifest_symlink_escape_without_crashing(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            root = base / "root"
            root.mkdir()
            outside = base / "outside.manifest.json"
            outside.write_text("{}", encoding="utf-8")
            link = root / "linked.manifest.json"
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("Symlink creation is unavailable in this environment.")
            inventory = build_inventory(root)
        self.assertEqual(inventory["manifest_count"], 1)
        self.assertEqual(inventory["invalid_snapshot_count"], 1)
        self.assertEqual(inventory["datasets"][0]["status"], "unknown")
        self.assertEqual(
            inventory["datasets"][0]["schema_warnings"],
            ["manifest_path_outside_inventory_root"],
        )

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
                root, "source-a", b"country_iso3,year,value\nPAK,2020,1\n", source_id="source-a"
            )
            with patch.object(inventory_module, "sha256_file", side_effect=OSError("file disappeared")):
                inventory = build_inventory(root)
        self.assertEqual(inventory["invalid_snapshot_count"], 1)
        self.assertIn("cannot hash referenced file", inventory["datasets"][0]["errors"][0])

    def test_empty_inventory_is_explicit_not_an_error(self):
        with tempfile.TemporaryDirectory() as directory:
            inventory = build_inventory(Path(directory))
        self.assertEqual(inventory["manifest_count"], 0)
        self.assertEqual(inventory["valid_snapshot_count"], 0)
        self.assertEqual(inventory["invalid_snapshot_count"], 0)


if __name__ == "__main__":
    unittest.main()
