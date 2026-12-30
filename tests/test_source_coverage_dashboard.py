import unittest

from scripts.generate_source_coverage_dashboard import render_dashboard, summarize_registry


class SourceCoverageDashboardTests(unittest.TestCase):
    def setUp(self):
        self.registry = {
            "datasets": [
                {
                    "id": "sample",
                    "title": "Sample Country Indicators",
                    "publisher": "Public Publisher",
                    "domain": "health_context",
                    "coverage": "Global country-year series",
                    "unit": "country_indicator_year",
                    "status": "discovery_only",
                    "url": "https://example.org/data",
                }
            ]
        }

    def test_summary_counts_catalogue_entries_by_status_and_domain(self):
        result = summarize_registry(self.registry)
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["statuses"]["discovery_only"], 1)
        self.assertEqual(result["domains"]["health_context"], 1)

    def test_dashboard_displays_source_status_and_not_download_claim(self):
        page = render_dashboard(self.registry)
        self.assertIn("1 source entries", page)
        self.assertIn("discovery only", page)
        self.assertIn("Catalogue status only", page)
        self.assertIn("Sample Country Indicators", page)

    def test_dashboard_escapes_untrusted_source_text(self):
        registry = {"datasets": [{"title": "<script>alert(1)</script>", "url": "javascript:alert(1)"}]}
        page = render_dashboard(registry)
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertNotIn('href="javascript:', page)


if __name__ == "__main__":
    unittest.main()
