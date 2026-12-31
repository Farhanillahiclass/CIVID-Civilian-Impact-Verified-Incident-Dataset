import json
import unittest
from pathlib import Path

from scripts.audit_registry_readiness import audit_registry


class RegistryReadinessAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        registry_path = Path(__file__).resolve().parents[1] / "data" / "reference" / "global_dataset_registry.json"
        with registry_path.open(encoding="utf-8") as stream:
            cls.registry = json.load(stream)
        cls.report = audit_registry(cls.registry)

    def test_real_registry_counts_are_reported_without_claiming_downloads(self):
        self.assertEqual(self.report["catalogue_records"], 153)
        self.assertEqual(self.report["research_domains"], 67)
        self.assertEqual(self.report["sdg_indicator_family_leads"], 119)
        self.assertEqual(self.report["other_source_records"], 34)
        self.assertEqual(self.report["records_claiming_download_verification_or_approval_in_status"], 0)

    def test_licence_review_is_reported_separately_from_non_empty_metadata(self):
        self.assertEqual(self.report["licence_descriptions_flagged_for_review"], 147)
        self.assertEqual(self.report["licence_descriptions_without_review_markers"], 6)
        self.assertEqual(len(self.report["licence_review_records"]), 147)
        self.assertEqual(len(self.report["licence_no_marker_records_still_requiring_human_check"]), 6)
        self.assertTrue(all(record["dataset_id"] for record in self.report["licence_review_records"]))
        self.assertTrue(all(record["url"].startswith("https://") for record in self.report["licence_no_marker_records_still_requiring_human_check"]))

    def test_no_marker_records_are_not_labelled_as_approved(self):
        records = self.report["licence_no_marker_records_still_requiring_human_check"]
        self.assertEqual(len(records), 6)
        self.assertTrue(all(record["licence"] for record in records))
        self.assertNotIn("approved", json.dumps(records).lower())

    def test_duplicate_sdg_landing_page_is_visible_not_silently_deduplicated(self):
        groups = self.report["duplicate_url_groups"]
        sdg_group = next(group for group in groups if group["count"] == 119)
        self.assertEqual(sdg_group["url"], "https://unstats.un.org/sdgs/indicators/database/")

    def test_audit_rejects_invalid_registry_roots(self):
        with self.assertRaises(ValueError):
            audit_registry([])
        with self.assertRaises(ValueError):
            audit_registry({"datasets": []})

    def test_audit_reports_missing_fields_duplicate_ids_and_invalid_urls(self):
        registry = {"datasets": [
            {"id": "same", "domain": "health", "publisher": "A", "platform": "official",
             "intake_scope": "aggregate", "title": "A", "coverage": "Global",
             "unit": "country_year", "licence": "review terms", "url": "javascript:alert(1)",
             "status": "discovery_only"},
            {"id": "same"},
        ]}
        report = audit_registry(registry)
        self.assertTrue(any("duplicate catalogue ID" in error for error in report["validation_errors"]))
        self.assertTrue(any("URL must be an absolute HTTP(S) URL" in error for error in report["validation_errors"]))
        self.assertTrue(any("missing required fields" in error for error in report["validation_errors"]))

    def test_malformed_alias_ids_are_reported(self):
        report = audit_registry({"datasets": [{"id": "one", "alias_ids": "not-a-list"}]})
        self.assertTrue(any("alias_ids must be a list" in error for error in report["validation_errors"]))

    def test_alias_collisions_are_reported(self):
        registry = {"datasets": [
            {"id": "one", "domain": "health", "publisher": "A", "platform": "official",
             "intake_scope": "aggregate", "title": "A", "coverage": "Global",
             "unit": "country_year", "licence": "review terms", "url": "https://a.example",
             "status": "discovery_only", "alias_ids": ["two"]},
            {"id": "two", "domain": "health", "publisher": "B", "platform": "official",
             "intake_scope": "aggregate", "title": "B", "coverage": "Global",
             "unit": "country_year", "licence": "review terms", "url": "https://b.example",
             "status": "discovery_only"},
        ]}
        report = audit_registry(registry)
        self.assertIn("two", report["alias_collisions"])

    def test_identifiers_must_be_normalized_and_aliases_must_match_contract(self):
        registry = {"datasets": [{
            "id": "Not Normalized!", "domain": "health", "publisher": "A",
            "platform": "official", "intake_scope": "aggregate", "title": "A",
            "coverage": "Global", "unit": "country_year", "licence": "review terms",
            "url": "https://example.org/data", "status": "discovery_only",
            "alias_ids": ["bad alias"],
        }]}
        report = audit_registry(registry)
        self.assertTrue(any("id must use" in error for error in report["validation_errors"]))
        self.assertTrue(any("alias ID has invalid format" in error for error in report["validation_errors"]))

    def test_source_urls_reject_credentials_whitespace_and_invalid_ports(self):
        invalid_urls = (
            "https://user:secret@example.org/data",
            "https://example.org/data ",
            "https://example.org:99999/data",
        )
        for url in invalid_urls:
            with self.subTest(url=url):
                registry = {"datasets": [{
                    "id": "sample_source", "domain": "health", "publisher": "A",
                    "platform": "official", "intake_scope": "aggregate", "title": "A",
                    "coverage": "Global", "unit": "country_year", "licence": "review terms",
                    "url": url, "status": "discovery_only",
                }]}
                report = audit_registry(registry)
                self.assertTrue(any("URL must be an absolute HTTP(S) URL" in error for error in report["validation_errors"]))


if __name__ == "__main__":
    unittest.main()
