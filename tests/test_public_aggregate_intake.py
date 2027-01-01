import json
import tempfile
import unittest
from pathlib import Path
from urllib.error import HTTPError, URLError
from unittest.mock import patch

from scripts.acquire_public_aggregates import validate_aggregate_columns


class AggregateSchemaTests(unittest.TestCase):

    def test_source_download_retries_transient_network_errors(self):
        from scripts import acquire_public_aggregates as intake

        class FakeResponse:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, size=-1):
                payload = b"country_iso3,year,value\\nPAK,2020,1\\n"
                return payload if size < 0 else payload[:size]

        with patch.object(intake, "urlopen", side_effect=[URLError("temporary"), FakeResponse()]):
            with patch.object(intake.time, "sleep") as sleep:
                payload = intake.fetch_source_bytes("https://example.org/data")
        self.assertIn(b"PAK", payload)
        sleep.assert_called_once_with(0.5)


    def test_source_download_rejects_oversized_response_before_full_read(self):
        from scripts import acquire_public_aggregates as intake

        class OversizedResponse:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def read(self, size=-1):
                self.requested_size = size
                return b"x" * size

        response = OversizedResponse()
        with patch.object(intake, "MAX_SOURCE_RESPONSE_BYTES", 8):
            with patch.object(intake, "urlopen", return_value=response):
                with self.assertRaisesRegex(ValueError, "512 MiB safety limit"):
                    intake.fetch_source_bytes("https://example.org/data")
        self.assertEqual(response.requested_size, 9)

    def test_source_download_does_not_retry_permanent_http_errors(self):
        from scripts import acquire_public_aggregates as intake

        error = HTTPError("https://example.org/data", 404, "not found", {}, None)
        with patch.object(intake, "urlopen", side_effect=error):
            with patch.object(intake.time, "sleep") as sleep:
                with self.assertRaises(HTTPError):
                    intake.fetch_source_bytes("https://example.org/data")
        sleep.assert_not_called()

    def test_source_download_rejects_non_https_redirect(self):
        from scripts import acquire_public_aggregates as intake

        class InsecureRedirectResponse:
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def geturl(self):
                return "http://example.org/final.csv"
            def read(self, size=-1):
                raise AssertionError("response body must not be read after an insecure redirect")

        with patch.object(intake, "urlopen", return_value=InsecureRedirectResponse()):
            with self.assertRaisesRegex(ValueError, "non-HTTPS URL"):
                intake.fetch_source_bytes("https://example.org/start.csv")

    def test_source_download_rejects_non_https_urls(self):
        from scripts import acquire_public_aggregates as intake

        with self.assertRaisesRegex(ValueError, "HTTPS"):
            intake.fetch_source_bytes("http://example.org/data")

    def test_source_download_rejects_malformed_or_credential_bearing_urls(self):
        from scripts import acquire_public_aggregates as intake

        for url in (
            "https://",
            "https://user:password@example.org/data",
            "https://example.org:99999/data",
            "https://example.org/data ",
            "https://example.org/" + chr(10) + "data",
        ):
            with self.subTest(url=url):
                with self.assertRaisesRegex(ValueError, "absolute HTTPS URL"):
                    intake.fetch_source_bytes(url)

    def test_source_download_rejects_redirects_with_credentials_or_invalid_authority(self):
        from scripts import acquire_public_aggregates as intake

        class UnsafeRedirectResponse:
            def __init__(self, final_url):
                self.final_url = final_url
            def __enter__(self):
                return self
            def __exit__(self, *args):
                return False
            def geturl(self):
                return self.final_url
            def read(self, size=-1):
                raise AssertionError("response body must not be read after an unsafe redirect")

        for final_url in (
            "https://user:password@example.org/data",
            "https://example.org:99999/data",
            "https://",
        ):
            with self.subTest(final_url=final_url):
                with patch.object(intake, "urlopen", return_value=UnsafeRedirectResponse(final_url)):
                    with self.assertRaisesRegex(ValueError, "invalid or non-HTTPS URL"):
                        intake.fetch_source_bytes("https://example.org/start.csv")

    def test_source_download_bounds_retry_count_and_validates_timeout(self):
        from scripts import acquire_public_aggregates as intake

        with self.assertRaisesRegex(ValueError, "between 1 and 5"):
            intake.fetch_source_bytes("https://example.org/data", attempts=6)
        with self.assertRaisesRegex(ValueError, "positive number"):
            intake.fetch_source_bytes("https://example.org/data", timeout=0)

    def test_accepts_country_year_aggregate(self):
        columns = validate_aggregate_columns(
            ["year", "country_iso3", "refugees", "asylum_seekers"]
        )
        self.assertIn("country_iso3", columns)

    def test_rejects_country_pair_year_aggregate(self):
        with self.assertRaisesRegex(ValueError, "country-pair"):
            validate_aggregate_columns(
                ["Year", "Country of origin", "Country of asylum", "Population"]
            )

    def test_accepts_national_country_indicator_year(self):
        columns = validate_aggregate_columns(
            ["country_iso3", "indicator_code", "year", "value"]
        )
        self.assertIn("indicator_code", columns)


    def test_accepts_country_date_aggregate(self):
        columns = validate_aggregate_columns(
            ["iso_code", "location", "date", "total_cases"]
        )
        self.assertIn("iso_code", columns)

    def test_accepts_hdata_historical_country_year_schema(self):
        from scripts.acquire_public_aggregates import validate_aggregate_columns

        columns = validate_aggregate_columns([
            "isd_code", "isd_country", "cow_code", "cow_country",
            "v_dem_code", "v_dem_country", "gw_code", "year",
            "inter_war", "intra_war", "extra_war",
        ])
        self.assertIn("isd_country", columns)
        self.assertIn("cow_code", columns)

    def test_accepts_asia_disaster_country_year(self):
        columns = validate_aggregate_columns(
            ["country_name", "country_iso3", "year", "Small", "Medium", "Large", "Unknown"]
        )
        self.assertIn("country_iso3", columns)


    def test_rejects_unstructured_free_text_columns(self):
        for column in (
            "description", "event_details", "narrative", "review_notes",
            "comment", "message_text", "content", "summary",
        ):
            with self.subTest(column=column):
                with self.assertRaisesRegex(ValueError, "unstructured free-text"):
                    validate_aggregate_columns(["year", "country_iso3", column])

    def test_rejects_event_level_identifiers(self):
        for column in ("event_id", "incident_id", "record_id", "case_id"):
            with self.subTest(column=column):
                with self.assertRaisesRegex(ValueError, "event-level"):
                    validate_aggregate_columns(["year", "country_iso3", column])

    def test_rejects_event_level_dates(self):
        for column in ("event_date", "incident_date", "event_timestamp"):
            with self.subTest(column=column):
                with self.assertRaisesRegex(ValueError, "event-level"):
                    validate_aggregate_columns(["year", "country_iso3", column])

    def test_rejects_event_descriptive_and_subannual_fields(self):
        for column in (
            "event_name", "event_type", "event_description",
            "incident_type", "incident_description",
            "attack_id", "battle_id", "event_year", "event_month", "event_day",
        ):
            with self.subTest(column=column):
                with self.assertRaisesRegex(ValueError, "event-level"):
                    validate_aggregate_columns(["year", "country_iso3", column])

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

    def test_rejects_duplicate_columns_after_normalisation(self):
        with self.assertRaisesRegex(ValueError, "duplicate column names"):
            validate_aggregate_columns(["year", "Year", "country_iso3", "value"])

    def test_rejects_missing_country_key(self):
        with self.assertRaises(ValueError):
            validate_aggregate_columns(["year", "indicator", "value"])

    def test_historical_and_health_sources_are_registered(self):
        from scripts.acquire_public_aggregates import SOURCES
        self.assertIn("hcd-country-year", SOURCES)
        self.assertIn("owid-covid", SOURCES)


    def test_only_approved_national_aggregate_sources_are_exposed(self):
        from scripts.acquire_public_aggregates import SOURCES
        self.assertEqual(
            set(SOURCES),
            {
                "hf-pak-health",
                "hf-asia-disasters",
                "hf-asia-disaster-deaths",
                "hcd-country-year",
                "owid-covid",
                "kaggle-life-expectancy",
            },
        )



    def test_intake_manifest_schema_matches_pending_writer_status(self):
        root = Path(__file__).resolve().parents[1]
        schema = json.loads(
            (root / "schema" / "aggregate_intake_manifest.schema.json").read_text(encoding="utf-8")
        )
        self.assertEqual(
            schema["properties"]["status"]["const"],
            "local_snapshot_pending_human_review",
        )
        self.assertIn("sha256", schema["required"])
        self.assertIn("retrieved_at_utc", schema["required"])

    def test_local_snapshot_writer_refuses_overwrite_and_keeps_manifest_pending(self):
        import pandas as pd
        from scripts import acquire_public_aggregates as intake

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            frame = pd.DataFrame([
                {"country_iso3": "PAK", "year": 2020, "indicator_code": "TEST.1", "value": 1}
            ])
            metadata = intake.SOURCES["hf-pak-health"]
            with patch.object(intake, "OUTPUT_ROOT", root):
                intake.save_frame(frame, "hf-pak-health", metadata)
                csv_path = root / metadata["folder"] / "hf-pak-health.csv"
                manifest_path = root / metadata["folder"] / "hf-pak-health.manifest.json"
                original = csv_path.read_bytes()
                manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
                self.assertEqual(manifest["status"], "local_snapshot_pending_human_review")
                with self.assertRaisesRegex(FileExistsError, "refusing to overwrite"):
                    intake.save_frame(frame, "hf-pak-health", metadata)
                self.assertEqual(csv_path.read_bytes(), original)
                self.assertEqual(json.loads(manifest_path.read_text(encoding="utf-8")), manifest)

    def test_snapshot_fsync_uses_writable_file_handle_on_windows(self):
        import inspect
        from scripts import acquire_public_aggregates as intake

        source = inspect.getsource(intake.save_frame)
        self.assertIn('temporary.open("rb+")', source)
        self.assertNotIn('temporary.open("rb")', source)

    def test_dataset_caches_are_project_local(self):
        from scripts.acquire_public_aggregates import CACHE_ROOT, ROOT
        self.assertEqual(CACHE_ROOT, ROOT / ".cache")
        self.assertTrue(str(CACHE_ROOT).startswith(str(ROOT)))

    def test_public_aggregate_cli_defaults_to_network_free_dry_run(self):
        import sys
        from scripts import acquire_public_aggregates as intake

        with tempfile.TemporaryDirectory() as directory:
            output_root = Path(directory) / "external"
            with patch.object(intake, "OUTPUT_ROOT", output_root):
                with patch.object(sys, "argv", ["acquire_public_aggregates.py", "--source", "owid-covid"]):
                    with patch.object(intake, "acquire_owid_covid") as acquire:
                        self.assertEqual(intake.main(), 0)
                acquire.assert_not_called()
            self.assertFalse(output_root.exists())

    def test_public_aggregate_cli_rejects_bulk_all_selector(self):
        import sys
        from scripts import acquire_public_aggregates as intake

        with patch.object(sys, "argv", ["acquire_public_aggregates.py", "--source", "all"]):
            with self.assertRaises(SystemExit) as raised:
                intake.main()
        self.assertEqual(raised.exception.code, 2)

    def test_owid_covid_source_is_stable_historical_csv(self):
        from scripts.acquire_public_aggregates import SOURCES
        self.assertEqual(
            SOURCES["owid-covid"]["url"],
            "https://covid.ourworldindata.org/data/owid-covid-data.csv",
        )


if __name__ == "__main__":
    unittest.main()

class HistoricalEncodingTests(unittest.TestCase):
    def test_hdata_cp1252_csv_decodes_legacy_accented_text(self):
        from scripts.acquire_public_aggregates import decode_hcd_csv

        payload = "country_name,year\nCaf\xe9,1938\n".encode("cp1252")
        frame = decode_hcd_csv(payload)
        self.assertEqual(frame.loc[0, "country_name"], "Café")
        self.assertEqual(int(frame.loc[0, "year"]), 1938)

