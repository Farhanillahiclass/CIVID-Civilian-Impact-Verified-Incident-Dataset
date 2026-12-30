import unittest
from pathlib import Path

from scripts.generate_source_coverage_dashboard import load_registry, render_dashboard, summarize_registry, validate_registry_scope


class SourceCoverageDashboardTests(unittest.TestCase):
    def setUp(self):
        self.registry = {
            "datasets": [
                {
                    "id": "sample",
                    "title": "Sample Country Indicators",
                    "publisher": "Public Publisher",
                    "domain": "health_context",
                    "platform": "official_api",
                    "coverage": "Global country-year series",
                    "unit": "country_indicator_year",
                    "status": "discovery_only",
                    "licence": "Review exact source terms before reuse",
                    "url": "https://example.org/data",
                }
            ]
        }


    def test_committed_dashboard_matches_registry_renderer(self):
        root = Path(__file__).resolve().parents[1]
        committed = (root / "output" / "source_coverage.html").read_text(encoding="utf-8")
        self.assertEqual(committed, render_dashboard(load_registry()))

    def test_summary_counts_catalogue_entries_and_domains(self):
        result = summarize_registry(self.registry)
        self.assertEqual(result["total"], 1)
        self.assertEqual(result["statuses"]["discovery_only"], 1)
        self.assertEqual(result["platforms"]["official api"], 1)
        self.assertEqual(result["domains"]["health_context"], 1)
        self.assertEqual(result["official_platform_entries"], 1)
        self.assertEqual(result["aggregate_unit_candidates"], 1)
        self.assertEqual(result["licence_review_flagged"], 1)


    def test_registry_scope_rejects_event_and_country_pair_units(self):
        for unit in ("event", "country_pair_year", "country_indicator_year_event"):
            with self.subTest(unit=unit):
                with self.assertRaises(ValueError):
                    validate_registry_scope({"datasets": [{"unit": unit}]})

    def test_registry_scope_accepts_country_year_and_country_period_units(self):
        validate_registry_scope({"datasets": [
            {"unit": "country_indicator_year"},
            {"unit": "country_indicator_period_aggregate"},
            {"unit": "country_day_health_aggregate"},
        ]})

    def test_dashboard_displays_catalogue_only_warning_and_metrics(self):
        page = render_dashboard(self.registry)
        self.assertIn("1 means catalogue entries", page)
        self.assertIn("Catalogue entries", page)
        self.assertIn("Country-aggregate unit candidates", page)
        self.assertIn("Licence notes flagged", page)
        self.assertIn("Text heuristic; all sources need review", page)
        self.assertIn("Sample Country Indicators", page)
        self.assertIn("Human review required", page)
        self.assertIn("civid-aggregate-data-workflow.svg", page)
        self.assertIn("Evidence-first workflow", page)

    def test_dashboard_has_search_domain_status_and_reset_controls(self):
        page = render_dashboard(self.registry)
        self.assertIn('id="search"', page)
        self.assertIn('id="domain"', page)
        self.assertIn('id="platform"', page)
        self.assertIn("row.dataset.platform===platform.value", page)
        self.assertIn('id="status"', page)
        self.assertIn('id="licence-review"', page)
        self.assertIn("row.dataset.licenceReview===licenceReview.value", page)
        self.assertIn("'Licence note','URL'", page)
        self.assertIn('id="reset"', page)
        self.assertIn("Showing '+(filteredRows.length?start+1:0)+'–'+end", page)
        self.assertIn('id="page-size"', page)
        self.assertIn('id="export-csv"', page)
        self.assertIn('id="empty-state"', page)
        self.assertIn("No matching entries. Change your search or filters", page)
        self.assertIn("emptyState.hidden=filteredRows.length!==0", page)
        self.assertIn('id="export-status"', page)
        self.assertIn("No matching rows to export.", page)
        self.assertIn("Exported '+filteredRows.length+' catalogue rows as CSV.", page)
        self.assertIn("aria-sort", page)
        self.assertIn("header.setAttribute('aria-sort'", page)
        self.assertIn("control.addEventListener('change',applyFilters)", page)
        self.assertIn('id="previous-page"', page)
        self.assertIn('id="next-page"', page)
        self.assertIn("civid-filtered-source-catalogue.csv", page)
        self.assertIn("const csvCell=value=>", page)
        self.assertIn("if(/^[\\s]*[=+\\-@]/.test(text))", page)
        self.assertIn("line.map(csvCell)", page)
        self.assertIn("localeCompare", page)

    def test_dashboard_escapes_untrusted_source_text_and_rejects_unsafe_link(self):
        registry = {"datasets": [{
            "title": "<script>alert(1)</script>",
            "publisher": "<img src=x>",
            "url": "javascript:alert(1)",
            "domain": "test",
            "status": "discovery_only",
        }]}
        page = render_dashboard(registry)
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertNotIn("<img src=x>", page)
        self.assertNotIn('href="javascript:', page)
        self.assertIn("&lt;script&gt;", page)

    def test_aggregate_unit_heuristic_excludes_event_and_person_units(self):
        registry = {"datasets": [
            {"unit": "country_year_aggregate"},
            {"unit": "event_country"},
            {"unit": "person_country_year"},
            {"unit": "country_indicator_year"},
        ]}
        result = summarize_registry(registry)
        self.assertEqual(result["aggregate_unit_candidates"], 2)


if __name__ == "__main__":
    unittest.main()
