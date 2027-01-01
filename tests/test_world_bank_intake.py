"""Synthetic tests for the local World Bank country-year intake."""
import json
import tempfile
import unittest
from urllib.error import HTTPError, URLError
from pathlib import Path
from unittest.mock import patch

from scripts import acquire_world_bank_wdi as intake


class WorldBankIntakeTests(unittest.TestCase):
    def response(self, payload):
        class FakeResponse:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, size=-1):
                encoded = json.dumps(payload).encode("utf-8")
                return encoded if size < 0 else encoded[:size]
        return FakeResponse()


    def test_world_bank_request_retries_transient_network_errors(self):
        payload = [{"pages": 1}, []]
        with patch.object(intake, "urlopen", side_effect=[URLError("temporary"), self.response(payload)]):
            with patch.object(intake.time, "sleep") as sleep:
                result = intake.fetch_page("https://api.worldbank.org/test")
        self.assertEqual(result, payload)
        sleep.assert_called_once_with(0.5)


    def test_world_bank_request_rejects_oversized_response(self):
        class OversizedResponse:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, size=-1):
                self.requested_size = size
                return b"x" * size

        response = OversizedResponse()
        with patch.object(intake, "MAX_RESPONSE_BYTES", 8):
            with patch.object(intake, "urlopen", return_value=response):
                with self.assertRaisesRegex(ValueError, "16 MiB safety limit"):
                    intake.fetch_url_bytes("https://api.worldbank.org/test")
        self.assertEqual(response.requested_size, 9)

    def test_world_bank_request_does_not_retry_permanent_http_errors(self):
        error = HTTPError("https://api.worldbank.org/test", 404, "not found", {}, None)
        with patch.object(intake, "urlopen", side_effect=error):
            with patch.object(intake.time, "sleep") as sleep:
                with self.assertRaises(HTTPError):
                    intake.fetch_page("https://api.worldbank.org/test")
        sleep.assert_not_called()

    def test_world_bank_request_rejects_non_https_redirect(self):
        class InsecureRedirectResponse:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def geturl(self):
                return "http://api.worldbank.org/final"
            def read(self, size=-1):
                raise AssertionError("response body must not be read after an insecure redirect")

        with patch.object(intake, "urlopen", return_value=InsecureRedirectResponse()):
            with self.assertRaisesRegex(ValueError, "non-HTTPS URL"):
                intake.fetch_url_bytes("https://api.worldbank.org/start")

    def test_world_bank_request_rejects_non_https_urls(self):
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            intake.fetch_url_bytes("http://api.worldbank.org/test")


    def test_retries_transient_http_503(self):
        payload = [{"pages": 1}, []]
        error = HTTPError("https://api.worldbank.org/test", 503, "unavailable", {}, None)
        with patch.object(intake, "urlopen", side_effect=[error, self.response(payload)]) as request:
            with patch.object(intake.time, "sleep") as sleep:
                result = intake.fetch_page("https://api.worldbank.org/test")
        self.assertEqual(result, payload)
        self.assertEqual(request.call_count, 2)
        sleep.assert_called_once_with(0.5)

    def test_permanent_http_400_fails_without_retry(self):
        error = HTTPError("https://api.worldbank.org/test", 400, "bad request", {}, None)
        with patch.object(intake, "urlopen", side_effect=error) as request:
            with patch.object(intake.time, "sleep") as sleep:
                with self.assertRaises(HTTPError):
                    intake.fetch_page("https://api.worldbank.org/test")
        self.assertEqual(request.call_count, 1)
        sleep.assert_not_called()

    def test_retry_exhaustion_stops_after_configured_attempts(self):
        with patch.object(intake, "urlopen", side_effect=URLError("offline")) as request:
            with patch.object(intake.time, "sleep") as sleep:
                with self.assertRaisesRegex(RuntimeError, "failed after 3 attempts"):
                    intake.fetch_url_bytes("https://api.worldbank.org/test")
        self.assertEqual(request.call_count, intake.MAX_FETCH_ATTEMPTS)
        self.assertEqual(sleep.call_count, intake.MAX_FETCH_ATTEMPTS - 1)

    def test_malformed_json_is_not_retried(self):
        class InvalidJsonResponse:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, size=-1):
                payload = b"not-json"
                return payload if size < 0 else payload[:size]

        with patch.object(intake, "urlopen", return_value=InvalidJsonResponse()) as request:
            with patch.object(intake.time, "sleep") as sleep:
                with self.assertRaises(json.JSONDecodeError):
                    intake.fetch_page("https://api.worldbank.org/test")
        self.assertEqual(request.call_count, 1)
        sleep.assert_not_called()

    def test_filters_world_bank_regional_aggregates(self):
        payload = [
            {"pages": 1},
            [
                {"country": {"value": "Pakistan", "id": "PAK"}, "countryiso3code": "PAK",
                 "date": "2020", "indicator": {"value": "Population"}, "value": 220000000},
                {"country": {"value": "High income", "id": "HIC", "region": {"id": "NA"}},
                 "countryiso3code": "HIC", "date": "2020", "indicator": {"value": "Population"}, "value": 1},
            ],
        ]
        with patch.object(intake, "urlopen", return_value=self.response(payload)):
            rows = intake.fetch_indicator("SP.POP.TOTL", 1900, 2026)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["country_iso3"], "PAK")
        self.assertEqual(rows[0]["year"], 2020)

    def test_rejects_non_object_data_rows(self):
        payload = [{"pages": 1}, ["unexpected-row"]]
        with patch.object(intake, "urlopen", return_value=self.response(payload)):
            with self.assertRaisesRegex(ValueError, "data row 1 is not an object"):
                intake.fetch_indicator("SP.POP.TOTL", 1900, 2026)

    def test_rejects_non_object_nested_metadata_with_row_context(self):
        cases = [
            ({"country": {"region": "not-an-object"}}, "region metadata in row 1 is not an object"),
            ({"country": "not-an-object"}, "country metadata in row 1 is not an object"),
            ({"indicator": "not-an-object"}, "indicator metadata in row 1 is not an object"),
        ]
        for row, message in cases:
            payload = [{"pages": 1}, [row]]
            with self.subTest(message=message):
                with patch.object(intake, "urlopen", return_value=self.response(payload)):
                    with self.assertRaisesRegex(ValueError, message.replace("(", r"\\(").replace(")", r"\\)")):
                        intake.fetch_indicator("SP.POP.TOTL", 1900, 2026)

    def test_accepts_valid_empty_api_response(self):
        with patch.object(intake, "urlopen", return_value=self.response([{"pages": 1}, None])):
            self.assertEqual(intake.fetch_indicator("SP.POP.TOTL", 1900, 2026), [])

    def test_rejects_non_object_pagination_metadata(self):
        with patch.object(intake, "urlopen", return_value=self.response([None, []])):
            with self.assertRaisesRegex(ValueError, "pagination metadata is not an object"):
                intake.fetch_page("https://example.invalid/test")

    def test_rejects_invalid_pagination_metadata(self):
        with patch.object(intake, "urlopen", return_value=self.response([{"pages": "many"}, []])):
            with self.assertRaisesRegex(ValueError, "page count must be a positive integer"):
                intake.fetch_indicator("SP.POP.TOTL", 1900, 2026)

    def test_fetches_all_declared_pages(self):
        first = [{"pages": 2}, [{"country": {"value": "Pakistan"}, "countryiso3code": "PAK", "date": "2020", "value": 1}]]
        second = [{"pages": 2}, [{"country": {"value": "Pakistan"}, "countryiso3code": "PAK", "date": "2021", "value": 2}]]
        with patch.object(intake, "urlopen", side_effect=[self.response(first), self.response(second)]) as request:
            rows = intake.fetch_indicator("SP.POP.TOTL", 2020, 2021)
        self.assertEqual([row["year"] for row in rows], [2020, 2021])
        self.assertEqual(request.call_count, 2)

    def test_rejects_excessive_world_bank_page_count_before_followup_requests(self):
        payload = [{"pages": intake.MAX_API_PAGES + 1}, []]
        with patch.object(intake, "urlopen", return_value=self.response(payload)) as request:
            with self.assertRaisesRegex(ValueError, "exceeds the configured .*page safety limit"):
                intake.fetch_indicator("SP.POP.TOTL", 2020, 2021)
        request.assert_called_once()

    def test_rejects_world_bank_result_that_exceeds_row_limit(self):
        payload = [{"pages": 1}, [
            {"country": {"value": "Pakistan"}, "countryiso3code": "PAK", "date": "2020", "value": 1},
            {"country": {"value": "India"}, "countryiso3code": "IND", "date": "2020", "value": 2},
        ]]
        with patch.object(intake, "MAX_API_ROWS", 1):
            with patch.object(intake, "urlopen", return_value=self.response(payload)):
                with self.assertRaisesRegex(ValueError, "exceeds the configured row safety limit"):
                    intake.fetch_indicator("SP.POP.TOTL", 2020, 2021)

    def test_reports_world_bank_api_error_payload(self):
        payload = [{"message": [{"key": "Invalid value", "value": "Indicator unavailable"}]}]
        with patch.object(intake, "urlopen", return_value=self.response(payload)):
            with self.assertRaisesRegex(ValueError, "Indicator unavailable"):
                intake.fetch_page("https://example.invalid/test")


    def test_rejects_unknown_three_letter_code_from_non_aggregate_region(self):
        payload = [
            {"pages": 1},
            [{
                "country": {"value": "High income", "id": "HIC", "region": {"id": "AFR"}},
                "countryiso3code": "HIC",
                "date": "2020",
                "indicator": {"value": "Population"},
                "value": 1,
            }],
        ]
        with patch.object(intake, "urlopen", return_value=self.response(payload)):
            with self.assertRaisesRegex(ValueError, "non-ISO-3166"):
                intake.fetch_indicator("SP.POP.TOTL", 1900, 2026)

    def test_snapshot_writer_rejects_unknown_three_letter_country_code(self):
        rows = self.sample_rows()
        rows[0]["country_iso3"] = "HIC"
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(intake, "OUTPUT", Path(directory)):
                with self.assertRaisesRegex(ValueError, "ISO 3166"):
                    intake.write_snapshot("SP.POP.TOTL", rows, 1900, 2026)
                self.assertEqual(list(Path(directory).iterdir()), [])

    def test_forcibly_displaced_indicator_is_supported(self):
        self.assertIn("SM.POP.FDIP", intake.INDICATORS)
        self.assertEqual(intake.INDICATORS["SM.POP.FDIP"][0], "forcibly_displaced_people")

    def test_rejects_retired_refugee_indicator_candidate(self):
        with self.assertRaises(ValueError):
            intake.fetch_indicator("SM.POP.REFG", 1900, 2026)

    def test_rejects_unknown_indicator(self):
        with self.assertRaises(ValueError):
            intake.fetch_indicator("UNKNOWN", 1900, 2026)


    def sample_rows(self):
        return [{
            "country_name": "Pakistan",
            "country_iso3": "PAK",
            "year": 2020,
            "indicator_code": "SP.POP.TOTL",
            "indicator_name": "Population",
            "value": 220000000,
            "unit": "persons",
        }]

    def test_world_bank_cli_defaults_to_network_free_dry_run(self):
        import sys
        from scripts import acquire_world_bank_wdi as intake

        with patch.object(sys, "argv", [
            "acquire_world_bank_wdi.py", "--indicator", "SM.POP.FDIP"
        ]):
            with patch.object(intake, "fetch_indicator") as fetch:
                self.assertEqual(intake.main(), 0)
        fetch.assert_not_called()

    def test_world_bank_cli_requires_one_explicit_indicator(self):
        import sys
        from scripts import acquire_world_bank_wdi as intake

        with patch.object(sys, "argv", ["acquire_world_bank_wdi.py"]):
            with self.assertRaises(SystemExit) as raised:
                intake.main()
        self.assertEqual(raised.exception.code, 2)

    def test_world_bank_cli_rejects_bulk_indicator_all(self):
        import sys
        from scripts import acquire_world_bank_wdi as intake

        with patch.object(sys, "argv", [
            "acquire_world_bank_wdi.py", "--indicator", "all"
        ]):
            with self.assertRaises(SystemExit) as raised:
                intake.main()
        self.assertEqual(raised.exception.code, 2)

    def test_snapshot_writer_refuses_overwrite_and_preserves_original(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(intake, "OUTPUT", Path(directory)):
                path = intake.write_snapshot("SP.POP.TOTL", self.sample_rows(), 1900, 2026)
                original_csv = path.read_bytes()
                manifest_path = path.with_suffix(".manifest.json")
                original_manifest = manifest_path.read_bytes()
                with self.assertRaisesRegex(FileExistsError, "Refusing to overwrite"):
                    intake.write_snapshot("SP.POP.TOTL", self.sample_rows(), 1900, 2026)
                self.assertEqual(path.read_bytes(), original_csv)
                self.assertEqual(manifest_path.read_bytes(), original_manifest)

    def test_snapshot_writer_rejects_duplicate_observations(self):
        rows = self.sample_rows() * 2
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(intake, "OUTPUT", Path(directory)):
                with self.assertRaisesRegex(ValueError, "Duplicate"):
                    intake.write_snapshot("SP.POP.TOTL", rows, 1900, 2026)
                self.assertEqual(list(Path(directory).iterdir()), [])

    def test_snapshot_writer_rejects_negative_values(self):
        rows = self.sample_rows()
        rows[0]["value"] = -1
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(intake, "OUTPUT", Path(directory)):
                with self.assertRaisesRegex(ValueError, "invalid numeric value"):
                    intake.write_snapshot("SP.POP.TOTL", rows, 1900, 2026)
                self.assertEqual(list(Path(directory).iterdir()), [])

    def test_snapshot_writer_rejects_empty_result(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(intake, "OUTPUT", Path(directory)):
                with self.assertRaisesRegex(ValueError, "No country-year observations"):
                    intake.write_snapshot("SP.POP.TOTL", [], 1900, 2026)
                self.assertEqual(list(Path(directory).iterdir()), [])

    def test_manifest_marks_snapshot_pending_review(self):
        rows = [{"country_name": "Pakistan", "country_iso3": "PAK", "year": 2020,
                 "indicator_code": "SP.POP.TOTL", "indicator_name": "Population",
                 "value": 220000000, "unit": "persons"}]
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(intake, "OUTPUT", Path(directory)):
                path = intake.write_snapshot("SP.POP.TOTL", rows, 1900, 2026)
                manifest = json.loads(path.with_suffix(".manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["status"], "local_snapshot_pending_human_review")
        self.assertEqual(manifest["rows"], 1)
        self.assertEqual(manifest["columns"], [
            "country_name", "country_iso3", "year", "indicator_code",
            "indicator_name", "value", "unit",
        ])
        self.assertEqual(manifest["indicator_code"], "SP.POP.TOTL")


if __name__ == "__main__":
    unittest.main()
