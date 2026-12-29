"""Unit tests for CSV header handling in the CIVID validator."""

import os
import tempfile
import unittest

from scripts.validate_dataset import load_headers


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


if __name__ == "__main__":
    unittest.main()
