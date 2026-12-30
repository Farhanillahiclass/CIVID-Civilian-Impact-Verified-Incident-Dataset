"""Contract tests for the public source discovery registry.

These tests validate catalogue metadata only. They do not verify source claims,
licences, availability, or downloaded datasets.
"""
import json
import unittest
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "data" / "reference" / "global_dataset_registry.json"
REQUIRED_FIELDS = (
    "id",
    "domain",
    "publisher",
    "title",
    "coverage",
    "unit",
    "licence",
    "url",
    "status",
)


def load_registry():
    with REGISTRY_PATH.open(encoding="utf-8") as stream:
        return json.load(stream)


class DatasetRegistryContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = load_registry()
        cls.datasets = cls.registry["datasets"]

    def test_registry_has_a_non_empty_dataset_list(self):
        self.assertIsInstance(self.datasets, list)
        self.assertTrue(self.datasets)

    def test_dataset_ids_are_present_and_unique(self):
        ids = [item.get("id") for item in self.datasets]
        self.assertTrue(all(isinstance(value, str) and value.strip() for value in ids))
        self.assertEqual(len(ids), len(set(ids)))

    def test_each_entry_has_required_non_empty_metadata(self):
        for item in self.datasets:
            with self.subTest(dataset_id=item.get("id")):
                for field in REQUIRED_FIELDS:
                    value = item.get(field)
                    self.assertIsInstance(value, str, f"{field} must be a string")
                    self.assertTrue(value.strip(), f"{field} must not be empty")

    def test_source_urls_use_http_or_https(self):
        for item in self.datasets:
            with self.subTest(dataset_id=item.get("id")):
                parsed = urlparse(item["url"])
                self.assertIn(parsed.scheme, {"http", "https"})
                self.assertTrue(parsed.netloc)


if __name__ == "__main__":
    unittest.main()
