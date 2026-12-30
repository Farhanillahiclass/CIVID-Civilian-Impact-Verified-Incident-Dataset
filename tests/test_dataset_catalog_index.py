import json
import unittest

from scripts.generate_dataset_catalog_index import (
    OUTPUT_PATH,
    REGISTRY_PATH,
    render_catalog_index,
    slugify_domain,
)


class DatasetCatalogIndexTests(unittest.TestCase):
    def test_committed_index_matches_canonical_registry(self):
        registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        expected = render_catalog_index(registry)
        actual = OUTPUT_PATH.read_text(encoding="utf-8")
        self.assertEqual(actual, expected)

    def test_domain_slugs_are_unique_and_non_empty(self):
        registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
        domains = {item["domain"] for item in registry["datasets"]}
        slugs = [slugify_domain(domain) for domain in domains]
        self.assertEqual(len(slugs), len(set(slugs)))
        self.assertTrue(all(slugs))


if __name__ == "__main__":
    unittest.main()
