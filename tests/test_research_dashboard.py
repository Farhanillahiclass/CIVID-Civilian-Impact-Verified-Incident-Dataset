"""Synthetic tests for the read-only CIVID research dashboard."""

import unittest

from scripts.generate_research_dashboard import (
    approved_context_images,
    build_html,
    safe_http_url,
)


class ResearchDashboardTests(unittest.TestCase):
    def test_source_links_accept_only_http_schemes(self):
        self.assertEqual(safe_http_url("https://example.org/source"), "https://example.org/source")
        self.assertEqual(safe_http_url("javascript:alert(1)"), "")
        self.assertEqual(safe_http_url("file:///tmp/source"), "")

    def test_image_requires_all_review_and_licence_gates(self):
        base = {
            "media_type": "image",
            "subject_type": "infrastructure",
            "image_license": "CC BY 4.0",
            "ethics_review_status": "approved",
            "contains_identifiable_person": "false",
            "media_warning": "non-graphic",
            "image_url": "https://example.org/building.jpg",
            "image_caption": "Synthetic building image",
            "image_source": "Synthetic publisher",
        }
        self.assertEqual(len(approved_context_images([base])), 1)
        self.assertEqual(approved_context_images([{**base, "image_license": ""}]), [])
        self.assertEqual(approved_context_images([{**base, "ethics_review_status": "pending"}]), [])
        self.assertEqual(approved_context_images([{**base, "subject_type": "person"}]), [])
        self.assertEqual(approved_context_images([{**base, "contains_identifiable_person": "true"}]), [])
        self.assertEqual(approved_context_images([{**base, "media_warning": "graphic"}]), [])

    def test_dashboard_escapes_source_and_conflict_text(self):
        html = build_html([{
            "year": "2024",
            "country": "<script>alert(1)</script>",
            "conflict": "Synthetic <b>conflict</b>",
            "status": "unverified",
            "source_name": "Test source",
            "source_url": "https://example.org/source?a=1&b=2",
            "phase": "phase1_palestine",
        }], [])
        self.assertNotIn("<script>alert(1)", html)
        self.assertIn("\\\\u003cscript\\\\u003ealert(1)\\\\u003c/script\\\\u003e", html)
        self.assertIn("https://example.org/source?a=1\\\\u0026b=2", html)
        self.assertIn("No eligible infrastructure images", html)

    def test_dashboard_does_not_add_casualty_total_fields(self):
        html = build_html([], [])
        self.assertIn("Casualty figures are intentionally not summed", html)
        self.assertNotIn("total_killed", html)


if __name__ == "__main__":
    unittest.main()
