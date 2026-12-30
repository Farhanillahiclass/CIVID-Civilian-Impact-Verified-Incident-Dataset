import unittest

from scripts.country_codes import is_valid_country_iso3


class CountryCodeTests(unittest.TestCase):
    def test_accepts_assigned_iso_alpha3_country_codes(self):
        for code in ("PAK", "IRN", "SDN", "PSE", "USA"):
            with self.subTest(code=code):
                self.assertTrue(is_valid_country_iso3(code))

    def test_accepts_explicit_kosovo_compatibility_code(self):
        self.assertTrue(is_valid_country_iso3("XKX"))

    def test_normalizes_case_and_surrounding_whitespace(self):
        self.assertTrue(is_valid_country_iso3(" pak "))

    def test_rejects_region_and_income_group_codes(self):
        for code in ("HIC", "WLD", "ARB", "EAS", "LIC"):
            with self.subTest(code=code):
                self.assertFalse(is_valid_country_iso3(code))

    def test_rejects_invalid_or_non_string_values(self):
        for value in ("PA", "PAK1", "", None, 123):
            with self.subTest(value=value):
                self.assertFalse(is_valid_country_iso3(value))


if __name__ == "__main__":
    unittest.main()
