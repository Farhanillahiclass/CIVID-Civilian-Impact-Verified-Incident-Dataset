import unittest

from scripts.audit_aggregate_schema import audit_aggregate_column_names


class AggregateSchemaSafetyTests(unittest.TestCase):
    def test_flags_person_contact_and_precise_location_fields(self):
        warnings = audit_aggregate_column_names([
            "country_iso3", "year", "person_id", "email", "latitude",
        ])
        self.assertIn("personal_or_precise_location_field: person_id", warnings)
        self.assertIn("personal_or_precise_location_field: email", warnings)
        self.assertIn("personal_or_precise_location_field: latitude", warnings)

    def test_flags_event_level_and_unstructured_text_fields(self):
        warnings = audit_aggregate_column_names([
            "country_iso3", "year", "incident_id", "description",
        ])
        self.assertIn("event_level_field: incident_id", warnings)
        self.assertIn("unstructured_text_field: description", warnings)

    def test_flags_country_pair_and_subnational_fields(self):
        warnings = audit_aggregate_column_names([
            "country_of_origin", "country_of_asylum", "district",
        ])
        self.assertIn("country_pair_field: country_of_origin", warnings)
        self.assertIn("country_pair_field: country_of_asylum", warnings)
        self.assertIn("subnational_field: district", warnings)

    def test_single_origin_or_asylum_country_dimension_is_not_misclassified_as_a_pair(self):
        self.assertEqual(
            audit_aggregate_column_names(["country_of_origin", "year", "value"]),
            [],
        )
        self.assertEqual(
            audit_aggregate_column_names(["country_of_asylum", "year", "value"]),
            [],
        )

    def test_national_aggregate_field_names_have_no_obvious_flags(self):
        self.assertEqual(
            audit_aggregate_column_names(["country_iso3", "year", "indicator", "value"]),
            [],
        )

    def test_partial_word_matches_do_not_create_false_positives(self):
        self.assertEqual(
            audit_aggregate_column_names(["context", "campaign", "country_iso3", "year"]),
            [],
        )

    def test_embedded_complete_terms_are_still_detected(self):
        warnings = audit_aggregate_column_names([
            "respondent_id_source", "free_text_notes", "camp_population",
        ])
        self.assertIn("personal_or_precise_location_field: respondent_id_source", warnings)
        self.assertIn("unstructured_text_field: free_text_notes", warnings)
        self.assertIn("subnational_field: camp_population", warnings)

    def test_missing_or_invalid_column_metadata_is_flagged(self):
        self.assertTrue(audit_aggregate_column_names([]))
        self.assertTrue(audit_aggregate_column_names("country_iso3"))
        self.assertTrue(audit_aggregate_column_names(["country_iso3", None]))


if __name__ == "__main__":
    unittest.main()
