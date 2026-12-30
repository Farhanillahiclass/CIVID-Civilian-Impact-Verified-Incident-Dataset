"""Synthetic tests for the aggregate-only staging queue audit."""

import csv
import json
import tempfile
import unittest
from pathlib import Path

from scripts.audit_staging import FIELDS, audit_staging, valid_http_url, valid_timestamp


def candidate(**overrides):
    row = {field: "" for field in FIELDS}
    row.update({
        "staging_id": "SYN-CANDIDATE-001",
        "fetched_at": "2026-12-30T04:00:00+00:00",
        "phase": "1",
        "source_system": "HDX",
        "title": "Synthetic report title",
        "url": "https://example.org/report",
        "verification_status": "unverified",
        "confidence_level": "low",
    })
    row.update(overrides)
    return row


def write_rows(path: Path, rows, header=FIELDS):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=header)
        writer.writeheader()
        writer.writerows(rows)


class StagingAuditTests(unittest.TestCase):
    def test_missing_file_is_reported_without_exception(self):
        with tempfile.TemporaryDirectory() as directory:
            report = audit_staging(Path(directory) / "missing.csv")
        self.assertEqual(report["file_status"], "missing")
        self.assertEqual(report["rows"], 0)

    def test_valid_candidate_has_no_issues(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pending_review.csv"
            write_rows(path, [candidate()])
            report = audit_staging(path)
        self.assertEqual(report["file_status"], "populated")
        self.assertEqual(report["rows"], 1)
        self.assertEqual(report["issue_count"], 0)

    def test_duplicate_and_blank_ids_are_counted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pending_review.csv"
            write_rows(path, [candidate(), candidate(), candidate(staging_id="")])
            report = audit_staging(path)
        self.assertEqual(report["duplicate_id_rows"], 1)
        self.assertEqual(report["blank_id_rows"], 1)

    def test_invalid_metadata_is_counted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pending_review.csv"
            write_rows(path, [candidate(
                phase="9", fetched_at="not-a-date", url="file:///tmp/x",
                verification_status="verified", confidence_level="certain",
            )])
            report = audit_staging(path)
        self.assertEqual(report["invalid_phase_rows"], 1)
        self.assertEqual(report["invalid_timestamp_rows"], 1)
        self.assertEqual(report["invalid_url_rows"], 1)
        self.assertEqual(report["invalid_status_rows"], 1)
        self.assertEqual(report["invalid_confidence_rows"], 1)

    def test_header_mismatch_is_reported_and_file_is_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pending_review.csv"
            original = "legacy_id,title\nSYN-001,private synthetic text\n"
            path.write_text(original, encoding="utf-8")
            report = audit_staging(path)
            self.assertEqual(path.read_text(encoding="utf-8"), original)
        self.assertEqual(report["file_status"], "invalid_header")
        self.assertEqual(report["header_errors"], 1)

    def test_malformed_row_width_is_counted(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pending_review.csv"
            path.write_text(",".join(FIELDS) + "\\n" + "too,few,columns\\n", encoding="utf-8")
            report = audit_staging(path)
        self.assertEqual(report["malformed_row_width_rows"], 1)
        self.assertGreater(report["issue_count"], 0)

    def test_report_does_not_expose_candidate_values(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pending_review.csv"
            write_rows(path, [candidate(title="PRIVATE-SYNTHETIC-TITLE")])
            report = audit_staging(path)
        serialized = json.dumps(report)
        self.assertNotIn("PRIVATE-SYNTHETIC-TITLE", serialized)
        self.assertNotIn("example.org", serialized)

    def test_url_and_timestamp_helpers(self):
        self.assertTrue(valid_http_url("https://example.org/a"))
        self.assertFalse(valid_http_url("javascript:alert(1)"))
        self.assertTrue(valid_timestamp("2026-12-30T04:00:00Z"))
        self.assertFalse(valid_timestamp("yesterday"))


if __name__ == "__main__":
    unittest.main()
