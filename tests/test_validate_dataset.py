"""Unit tests for CSV header handling in the CIVID validator."""

import json
import os
import tempfile
import unittest
from pathlib import Path

from scripts.validate_dataset import EVENTS_HEADER, load_headers


class LoadHeadersTests(unittest.TestCase):
    def test_reads_header_from_header_only_csv(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "empty_rows.csv")
            with open(path, "w", encoding="utf-8", newline="") as handle:
                handle.write("record_id,event_id,source_id\n")

            self.assertEqual(load_headers(path), {"record_id", "event_id", "source_id"})

    def test_empty_file_has_no_headers(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "empty.csv")
            open(path, "w", encoding="utf-8").close()

            self.assertEqual(load_headers(path), set())

    def test_missing_file_has_no_headers(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "missing.csv")

            self.assertEqual(load_headers(path), set())


class EventSchemaContractTests(unittest.TestCase):
    def test_event_schema_required_fields_match_validator_header(self):
        root = Path(__file__).resolve().parents[1]
        schema_path = root / "schema" / "events_csv_row.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))

        self.assertEqual(set(schema["required"]), set(EVENTS_HEADER))
        self.assertEqual(len(schema["required"]), 18)
        self.assertTrue(schema["additionalProperties"] is False)

    def test_unknown_numeric_values_allow_blank_but_not_zero_substitution(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads(
            (root / "schema" / "events_csv_row.schema.json").read_text(encoding="utf-8")
        )
        for field in ("fatalities", "injuries", "missing", "arrests", "detention"):
            self.assertEqual(schema["properties"][field]["pattern"], "^$|^(0|[1-9][0-9]*)$")
            self.assertIn("blank is not zero", schema["properties"][field]["description"])


if __name__ == "__main__":
    unittest.main()
