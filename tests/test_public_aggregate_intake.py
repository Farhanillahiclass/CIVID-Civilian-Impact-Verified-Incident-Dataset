import unittest

from scripts.acquire_public_aggregates import validate_aggregate_columns


class AggregateSchemaTests(unittest.TestCase):
    def test_accepts_country_year_aggregate(self):
        columns = validate_aggregate_columns(
            ["year", "country_iso3", "refugees", "asylum_seekers"]
        )
        self.assertIn("country_iso3", columns)

    def test_accepts_country_pair_year_aggregate(self):
        columns = validate_aggregate_columns(
            ["Year", "Country of origin", "Country of asylum", "Population"]
        )
        self.assertIn("country_of_origin", columns)
        self.assertIn("country_of_asylum", columns)

    def test_accepts_world_bank_economy_year(self):
        columns = validate_aggregate_columns(
            ["country_code", "indicator_code", "year", "value"]
        )
        self.assertIn("indicator_code", columns)

    def test_accepts_asia_disaster_country_year(self):
        columns = validate_aggregate_columns(
            ["country_name", "country_iso3", "year", "Small", "Medium", "Large", "Unknown"]
        )
        self.assertIn("country_iso3", columns)

    def test_rejects_precise_coordinates(self):
        with self.assertRaises(ValueError):
            validate_aggregate_columns(
                ["year", "country", "latitude", "longitude", "value"]
            )

    def test_rejects_personal_contact_fields(self):
        with self.assertRaises(ValueError):
            validate_aggregate_columns(
                ["year", "country", "email", "value"]
            )

    def test_rejects_missing_country_key(self):
        with self.assertRaises(ValueError):
            validate_aggregate_columns(["year", "indicator", "value"])


if __name__ == "__main__":
    unittest.main()
