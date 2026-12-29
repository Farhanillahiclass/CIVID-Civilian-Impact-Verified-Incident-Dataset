"""Synthetic tests for CIVID CSV header contracts; no source records are loaded."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validate_dataset  # noqa: E402


class EventHeaderContractTests(unittest.TestCase):
    def test_event_required_header_matches_dedicated_schema(self):
        schema_path = ROOT / "schema" / "events_csv_row.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        self.assertEqual(set(validate_dataset.EVENTS_HEADER), set(schema["required"]))
        self.assertEqual(len(validate_dataset.EVENTS_HEADER), 18)

    def test_header_only_csv_is_read(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "events.csv"
            path.write_text(",".join(validate_dataset.EVENTS_HEADER) + "\n", encoding="utf-8")
            self.assertEqual(validate_dataset.read_header(str(path)), validate_dataset.EVENTS_HEADER)

    def test_header_is_checked_when_table_has_no_data_rows(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "events.csv"
            path.write_text("record_id,event_id\n", encoding="utf-8")
            header = validate_dataset.read_header(str(path))
            self.assertEqual(
                validate_dataset.missing_headers(header, validate_dataset.EVENTS_HEADER),
                set(validate_dataset.EVENTS_HEADER) - {"record_id", "event_id"},
            )

    def test_empty_file_has_no_header(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "events.csv"
            path.write_text("", encoding="utf-8")
            self.assertEqual(validate_dataset.read_header(str(path)), [])

    def test_missing_file_is_distinct_from_empty_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "missing.csv"
            self.assertIsNone(validate_dataset.read_header(str(path)))


if __name__ == "__main__":
    unittest.main()
