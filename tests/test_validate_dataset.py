"""Unit tests for CSV header handling in the CIVID validator."""

import json
import os
import re
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

from scripts import validate_dataset
from scripts.validate_dataset import EVENTS_HEADER, SOURCES_HEADER, load_headers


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

        self.assertEqual(schema["required"], EVENTS_HEADER)
        self.assertEqual(list(schema["properties"]), EVENTS_HEADER)
        self.assertEqual(len(schema["required"]), 18)
        self.assertTrue(schema["additionalProperties"] is False)

    def test_event_date_pattern_and_calendar_date(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads(
            (root / "schema" / "events_csv_row.schema.json").read_text(encoding="utf-8")
        )
        pattern = re.compile(schema["properties"]["event_date"]["pattern"])
        for value in ("", "2026-12-29"):
            self.assertRegex(value, pattern)
        for value in ("2026/12/29", "29-12-2026", "not-a-date"):
            self.assertNotRegex(value, pattern)

        # The regex checks date shape only; calendar validity is a separate validator check.
        for value in ("2026-02-30", "2026-13-01", "2026-00-10"):
            self.assertRegex(value, pattern)
            with self.assertRaises(ValueError):
                datetime.strptime(value, "%Y-%m-%d")

    def test_numeric_patterns_accept_blank_and_non_negative_integers_only(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads(
            (root / "schema" / "events_csv_row.schema.json").read_text(encoding="utf-8")
        )
        for field in ("fatalities", "injuries", "missing", "arrests", "detention"):
            pattern = re.compile(schema["properties"][field]["pattern"])
            for value in ("", "0", "1", "25"):
                self.assertRegex(value, pattern)
            for value in ("-1", "1.5", "01", "unknown"):
                self.assertNotRegex(value, pattern)

    def test_unknown_numeric_values_allow_blank_but_not_zero_substitution(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads(
            (root / "schema" / "events_csv_row.schema.json").read_text(encoding="utf-8")
        )
        for field in ("fatalities", "injuries", "missing", "arrests", "detention"):
            self.assertEqual(schema["properties"][field]["pattern"], "^$|^(0|[1-9][0-9]*)$")
            self.assertIn("blank is not zero", schema["properties"][field]["description"])


class DuplicateIdentifierTests(unittest.TestCase):
    def test_duplicate_identifier_is_reported_with_synthetic_rows(self):
        rows = [
            {"record_id": "SYN-001"},
            {"record_id": "SYN-002"},
            {"record_id": "SYN-001"},
            {"record_id": ""},
        ]
        with patch.object(validate_dataset, "errors", []):
            validate_dataset.check_dupes(rows, "record_id", "synthetic/events")
            self.assertEqual(len(validate_dataset.errors), 1)
            self.assertIn("duplicate record_id='SYN-001'", validate_dataset.errors[0])

    def test_duplicate_source_identifier_across_tables_is_reported(self):
        shared_seen = {}
        first_rows = [{"source_id": "SYN-SRC-001"}]
        second_rows = [{"source_id": "SYN-SRC-001"}]
        with patch.object(validate_dataset, "errors", []):
            validate_dataset.check_dupes(first_rows, "source_id", "synthetic/phase-a", shared_seen)
            validate_dataset.check_dupes(second_rows, "source_id", "synthetic/phase-b", shared_seen)
            self.assertEqual(len(validate_dataset.errors), 1)
            self.assertIn("GLOBAL: duplicate source_id='SYN-SRC-001'", validate_dataset.errors[0])

    def test_blank_identifiers_are_not_treated_as_duplicates(self):
        rows = [{"record_id": ""}, {"record_id": "  "}, {"record_id": ""}]
        with patch.object(validate_dataset, "errors", []):
            validate_dataset.check_dupes(rows, "record_id", "synthetic/events")
            self.assertEqual(validate_dataset.errors, [])


class ForeignKeyReferenceTests(unittest.TestCase):
    def test_blank_optional_reference_is_not_reported_missing(self):
        valid_ids = {"SYN-EVT-001"}
        self.assertFalse(validate_dataset.reference_is_missing("", valid_ids))
        self.assertFalse(validate_dataset.reference_is_missing("   ", valid_ids))
        self.assertFalse(validate_dataset.reference_is_missing(None, valid_ids))

    def test_existing_reference_is_accepted(self):
        valid_ids = {"SYN-EVT-001", "SYN-EVT-002"}
        self.assertFalse(validate_dataset.reference_is_missing("SYN-EVT-001", valid_ids))

    def test_unknown_reference_is_reported_missing(self):
        valid_ids = {"SYN-EVT-001"}
        self.assertTrue(validate_dataset.reference_is_missing("SYN-EVT-404", valid_ids))

    def test_reference_whitespace_is_normalized(self):
        valid_ids = {"SYN-EVT-001"}
        self.assertFalse(validate_dataset.reference_is_missing(" SYN-EVT-001 ", valid_ids))
        self.assertTrue(validate_dataset.reference_is_missing(" SYN-EVT-404 ", valid_ids))



class SourceSchemaContractTests(unittest.TestCase):
    def test_source_schema_matches_canonical_csv_header(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads(
            (root / "schema" / "sources_csv_row.schema.json").read_text(encoding="utf-8")
        )
        self.assertEqual(schema["required"], SOURCES_HEADER)
        self.assertEqual(list(schema["properties"]), SOURCES_HEADER)
        self.assertEqual(len(schema["required"]), 7)
        self.assertFalse(schema["additionalProperties"])


if __name__ == "__main__":
    unittest.main()
