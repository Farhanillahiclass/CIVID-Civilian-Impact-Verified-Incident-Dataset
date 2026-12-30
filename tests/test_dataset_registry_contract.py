"""Contract tests for the public source discovery registry.

These tests validate catalogue metadata only. They do not verify source claims,
licences, availability, or downloaded datasets.
"""
import json
import re
import unittest
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "data" / "reference" / "global_dataset_registry.json"
REQUIRED_FIELDS = (
    "id",
    "domain",
    "publisher",
    "platform",
    "intake_scope",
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

    def test_registry_units_are_national_aggregate_time_series_only(self):
        forbidden = re.compile(
            r"event|incident|social_media|pair|origin_asylum|economy_indicator|"
            r"remote_sensing|earthquake",
            re.IGNORECASE,
        )
        for item in self.datasets:
            with self.subTest(dataset_id=item.get("id")):
                unit = item["unit"].lower()
                self.assertIn("country", unit)
                self.assertTrue(
                    any(token in unit for token in ("year", "period", "date", "day")),
                    f"unit is not a country/time aggregate: {unit}",
                )
                self.assertIsNone(forbidden.search(unit), f"out-of-scope unit: {unit}")

    def test_registry_declares_aggregate_only_status(self):
        self.assertEqual(self.registry["status"], "aggregate_discovery_only")

    def test_registry_has_more_than_100_catalogue_records(self):
        self.assertGreaterEqual(len(self.datasets), 100)

    def test_sdg_indicator_family_codes_are_present_and_unique(self):
        sdg_items = [
            item for item in self.datasets
            if item.get("catalogue_group") == "UN Global SDG Indicator Database"
        ]
        self.assertGreaterEqual(len(sdg_items), 100)
        codes = [item.get("sdg_indicator_code") for item in sdg_items]
        self.assertTrue(all(isinstance(code, str) and code.strip() for code in codes))
        self.assertEqual(len(codes), len(set(codes)))
        for item in sdg_items:
            self.assertRegex(item["sdg_indicator_code"], r"^\d+\.(?:\d+|[a-z])\.\d+$")
            self.assertEqual(item["id"], "unsd_sdg_" + item["sdg_indicator_code"].replace(".", "_"))
            self.assertEqual(item["unit"], "country_indicator_year")
            self.assertEqual(item["status"], "discovery_only_pending_series_metadata_and_terms_review")



    def test_domain_catalogue_index_covers_every_registry_record(self):
        index_path = ROOT / "docs" / "DATASET_CATALOG_INDEX.md"
        index = index_path.read_text(encoding="utf-8")
        self.assertIn(f"**Catalogue records:** {len(self.datasets)}", index)
        self.assertIn(f"**Research domains:** {len({item['domain'] for item in self.datasets})}", index)
        for item in self.datasets:
            with self.subTest(dataset_id=item["id"]):
                self.assertIn(item["title"], index)

    def test_no_catalogue_entry_claims_verification_or_publication_approval(self):
        forbidden_status_terms = ("approved", "verified", "downloaded", "published")
        for item in self.datasets:
            with self.subTest(dataset_id=item.get("id")):
                status = item["status"].lower()
                self.assertFalse(any(term in status for term in forbidden_status_terms))

    def test_alias_ids_do_not_collide_with_canonical_dataset_ids(self):
        canonical_ids = {item["id"] for item in self.datasets}
        alias_ids = [
            alias
            for item in self.datasets
            for alias in item.get("alias_ids", [])
        ]
        self.assertEqual(len(alias_ids), len(set(alias_ids)))
        self.assertFalse(canonical_ids.intersection(alias_ids))


if __name__ == "__main__":
    unittest.main()
