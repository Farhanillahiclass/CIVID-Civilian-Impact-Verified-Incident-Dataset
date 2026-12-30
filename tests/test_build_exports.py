import contextlib
import io
import unittest

from scripts.build_exports import main


class LegacyExportSafetyTests(unittest.TestCase):
    def test_legacy_export_builder_fails_closed(self):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            result = main()

        self.assertEqual(result, 2)
        self.assertIn("[BLOCKED]", output.getvalue())
        self.assertIn("No source data was read", output.getvalue())
        self.assertIn("no files were changed", output.getvalue())


if __name__ == "__main__":
    unittest.main()
