"""Synthetic contract test for the dedicated entities.csv row schema."""

import json
import unittest
from pathlib import Path

from scripts.validate_dataset import ENTITIES_HEADER


class EntitySchemaContractTests(unittest.TestCase):
    def test_entity_schema_matches_canonical_csv_header(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads(
            (root / "schema" / "entities_csv_row.schema.json").read_text(encoding="utf-8")
        )
        self.assertEqual(schema["required"], ENTITIES_HEADER)
        self.assertEqual(list(schema["properties"]), ENTITIES_HEADER)
        self.assertEqual(len(schema["required"]), 13)
        self.assertFalse(schema["additionalProperties"])


if __name__ == "__main__":
    unittest.main()
