import contextlib
import io
import unittest
from unittest.mock import patch

from scripts import build_exports


class LegacyExportGuardTests(unittest.TestCase):
    def test_builder_fails_closed_without_reading_or_writing_data(self):
        stderr = io.StringIO()
        with patch.object(build_exports, "open", create=True) as open_mock, contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as raised:
                build_exports.main()
        self.assertEqual(raised.exception.code, 2)
        self.assertIn("Legacy detailed exports are disabled", stderr.getvalue())
        open_mock.assert_not_called()

    def test_guard_does_not_claim_to_remove_historical_files(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit):
                build_exports.main()
        self.assertIn("Existing historical export files are not modified", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
