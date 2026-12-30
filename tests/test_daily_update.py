"""Synthetic tests for safe, repeatable candidate staging."""

import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import daily_update


class DeterministicIdTests(unittest.TestCase):
    def test_same_source_url_has_same_id_across_calls(self):
        first = daily_update.make_staging_id(
            "phase1_palestine", "HDX", "https://data.example/dataset/abc"
        )
        second = daily_update.make_staging_id(
            "phase1_palestine", "HDX", "https://data.example/dataset/abc"
        )
        self.assertEqual(first, second)

    def test_phase_source_and_url_change_identity(self):
        base = daily_update.make_staging_id("phase1_palestine", "HDX", "https://example/a")
        self.assertNotEqual(
            base, daily_update.make_staging_id("phase2_sudan", "HDX", "https://example/a")
        )
        self.assertNotEqual(
            base, daily_update.make_staging_id("phase1_palestine", "ReliefWeb", "https://example/a")
        )
        self.assertNotEqual(
            base, daily_update.make_staging_id("phase1_palestine", "HDX", "https://example/b")
        )


class StagingSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.staging_file = self.root / "pending_review.csv"

    def tearDown(self):
        self.temp.cleanup()

    def test_append_writes_header_once_and_preserves_existing_rows(self):
        row = {field: "" for field in daily_update.STAGING_FIELDS}
        row.update(staging_id="candidate-1", title="Synthetic report")
        with patch.object(daily_update, "STAGING_DIR", self.root), patch.object(
            daily_update, "STAGING_FILE", self.staging_file
        ):
            daily_update.append_to_staging([row])
            second = dict(row, staging_id="candidate-2")
            daily_update.append_to_staging([second])

        with self.staging_file.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertEqual([item["staging_id"] for item in rows], ["candidate-1", "candidate-2"])

    def test_mismatched_header_is_not_renamed_or_overwritten(self):
        original = "legacy_id,title\nold-1,Keep this row\n"
        self.staging_file.write_text(original, encoding="utf-8")
        row = {field: "" for field in daily_update.STAGING_FIELDS}
        row["staging_id"] = "candidate-3"

        with patch.object(daily_update, "STAGING_DIR", self.root), patch.object(
            daily_update, "STAGING_FILE", self.staging_file
        ):
            with self.assertRaises(ValueError):
                daily_update.append_to_staging([row])

        self.assertEqual(self.staging_file.read_text(encoding="utf-8"), original)
        self.assertEqual(list(self.root.glob("pending_review_old_*.csv")), [])


if __name__ == "__main__":
    unittest.main()
