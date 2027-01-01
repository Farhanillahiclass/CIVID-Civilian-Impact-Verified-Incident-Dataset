#!/usr/bin/env python3
"""Acquire selected public national aggregate time series locally.

Downloaded third-party files stay under data/external/ (Git-ignored).
The script excludes person-level records, social posts and precise locations.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import logging
import os
import re
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
from typing import Iterable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
# Keep third-party caches on the CIVID drive, not the Windows C: profile.
CACHE_ROOT = ROOT / ".cache"
os.environ["XDG_CACHE_HOME"] = str(CACHE_ROOT)
os.environ["HF_HOME"] = str(CACHE_ROOT / "huggingface")
os.environ["HF_HUB_CACHE"] = str(CACHE_ROOT / "huggingface" / "hub")
os.environ["HF_DATASETS_CACHE"] = str(CACHE_ROOT / "huggingface" / "datasets")
os.environ["KAGGLEHUB_CACHE"] = str(CACHE_ROOT / "kagglehub")
OUTPUT_ROOT = ROOT / "data" / "external"
LOGGER = logging.getLogger(__name__)
RETRYABLE_HTTP_STATUSES = {408, 425, 429, 500, 502, 503, 504}
MAX_SOURCE_RESPONSE_BYTES = 512 * 1024 * 1024


def _valid_https_url(value: object) -> bool:
    """Accept absolute HTTPS URLs with a valid host and no embedded credentials."""
    if not isinstance(value, str) or not value or any(
        char.isspace() or ord(char) < 32 for char in value
    ):
        return False
    try:
        parsed = urlsplit(value)
        _ = parsed.port
        return (
            parsed.scheme.lower() == "https"
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
        )
    except ValueError:
        return False


def fetch_source_bytes(url: str, *, timeout: int = 60, attempts: int = 3) -> bytes:
    """Fetch a validated HTTPS source with bounded retries for transient failures."""
    if not _valid_https_url(url):
        raise ValueError(
            "Source downloads require an absolute HTTPS URL with a valid host and no embedded credentials."
        )
    if isinstance(attempts, bool) or not isinstance(attempts, int) or not 1 <= attempts <= 5:
        raise ValueError("attempts must be an integer between 1 and 5.")
    if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("timeout must be a positive number.")
    request = Request(url, headers={"User-Agent": "CIVID-research/1.0"})
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            with urlopen(request, timeout=timeout) as response:
                final_url = response.geturl() if hasattr(response, "geturl") else url
                if not _valid_https_url(final_url):
                    raise ValueError(
                        "Source redirected to an invalid or non-HTTPS URL; refusing the response."
                    )
                payload = response.read(MAX_SOURCE_RESPONSE_BYTES + 1)
            if not payload:
                raise ValueError("Source returned an empty response.")
            if len(payload) > MAX_SOURCE_RESPONSE_BYTES:
                raise ValueError("Source response exceeds the configured 512 MiB safety limit.")
            return payload
        except HTTPError as exc:
            if exc.code not in RETRYABLE_HTTP_STATUSES:
                raise
            last_error = exc
        except (URLError, TimeoutError, OSError) as exc:
            last_error = exc
        if attempt + 1 < attempts:
            delay = 0.5 * (2 ** attempt)
            LOGGER.warning(
                "Transient source download failure; retry %s/%s in %.1f seconds.",
                attempt + 1, attempts, delay,
            )
            time.sleep(delay)
    raise RuntimeError(f"Source download failed after {attempts} attempts: {url}") from last_error

SOURCES = {
    "hf-pak-health": {
        "platform": "huggingface",
        "dataset": "junaid008/pak_health_indicators",
        "config": None,
        "url": "https://huggingface.co/datasets/junaid008/pak_health_indicators",
        "licence": "CC BY 4.0 declared by card; WHO source attribution and terms apply",
        "folder": "hf_pak_health_indicators",
    },
    "hf-asia-disasters": {
        "platform": "huggingface",
        "dataset": "electricsheepasia/asia-owid-natural-disasters-by-yearly-impact",
        "config": None,
        "url": "https://huggingface.co/datasets/electricsheepasia/asia-owid-natural-disasters-by-yearly-impact",
        "licence": "CC BY 4.0 declared by card; cite Our World in Data and repackager",
        "folder": "hf_asia_owid_disaster_impact",
    },
    "hf-asia-disaster-deaths": {
        "platform": "huggingface",
        "dataset": "electricsheepasia/asia-owid-deaths-from-natural-disasters",
        "config": None,
        "url": "https://huggingface.co/datasets/electricsheepasia/asia-owid-deaths-from-natural-disasters",
        "licence": "CC BY 4.0 declared by card; cite Our World in Data and repackager",
        "folder": "hf_asia_owid_disaster_deaths",
    },
    "hcd-country-year": {
        "platform": "official_academic_dataset",
        "dataset": "H-DATA Historical Conflict Dataset country-year v1.1",
        "url": "https://www.su.se/download/18.7d392a0b19b2c02e51839b3/1767948924594/HCD_country_year_level_v1_1.csv",
        "licence": "Review H-DATA dataset terms and citation requirements before reuse",
        "folder": "historical_conflict_country_year",
    },
    "owid-covid": {
        "platform": "Our World in Data; country-level daily aggregate",
        "dataset": "OWID COVID-19 compact dataset",
        "url": "https://covid.ourworldindata.org/data/owid-covid-data.csv",
        "licence": "CC BY 4.0 for OWID-produced material; cite OWID and each variable-level upstream source; legacy archive last updated 2024-08-19",
        "folder": "owid_covid",
    },
    "kaggle-life-expectancy": {
        "platform": "kaggle",
        "dataset": "programmerrdai/global-life-expectancy-at-birth",
        "url": "https://www.kaggle.com/datasets/programmerrdai/global-life-expectancy-at-birth",
        "licence": "Kaggle card must be checked; underlying World Bank WDI data is CC BY 4.0",
        "folder": "kaggle_worldbank_life_expectancy",
    },
}

HEALTH_INDICATORS = {
    "SP.DYN.LE00.IN",       # Life expectancy at birth
    "SH.DYN.MORT",          # Under-five mortality
    "SH.IMM.MEAS",          # Measles immunization
    "SH.XPD.CHEX.GD.ZS",    # Current health expenditure
    "SH.MED.BEDS.ZS",       # Hospital beds
    "SH.TBS.INCD",          # TB incidence
    "SP.DYN.IMRT.IN",       # Infant mortality
}

FORBIDDEN_COLUMN_PARTS = (
    "email", "phone", "telephone", "person_name", "full_name",
    "patient_id", "victim_id", "social_media", "username", "user_handle",
    "street_address", "exact_location", "latitude", "longitude",
    "coordinate", "gps", "geopoint",
)

# These keys indicate row-level incident/event records, not country-year aggregates.
FORBIDDEN_EVENT_LEVEL_COLUMNS = {
    "event_id", "incident_id", "record_id", "case_id",
    "event_date", "incident_date", "event_timestamp", "incident_timestamp",
    "event_name", "event_type", "event_description",
    "incident_type", "incident_description",
    "attack_id", "battle_id",
    "event_year", "event_month", "event_day",
}

# Unstructured text cannot be safely screened as a national aggregate field.
# Definitions and methodological notes belong in reviewed manifests instead.
FORBIDDEN_UNSTRUCTURED_TEXT_PARTS = (
    "description", "details", "narrative", "notes", "comment",
    "message", "text", "content", "summary",
)


def normalise_column(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


def validate_aggregate_columns(columns: Iterable[object]) -> list[str]:
    names = [normalise_column(column) for column in columns]
    if not names or any(not name for name in names):
        raise ValueError("Dataset has an empty or missing column name.")
    if len(names) != len(set(names)):
        duplicates = sorted({name for name in names if names.count(name) > 1})
        raise ValueError(
            "Rejected schema: duplicate column names after normalisation: "
            + ", ".join(duplicates)
        )
    blocked = [
        name for name in names
        if any(part in name for part in FORBIDDEN_COLUMN_PARTS)
    ]
    if blocked:
        raise ValueError(
            "Rejected schema: personal/contact or precise-location fields "
            f"were found: {', '.join(blocked)}"
        )
    event_level = [name for name in names if name in FORBIDDEN_EVENT_LEVEL_COLUMNS]
    if event_level:
        raise ValueError(
            "Rejected schema: event-level identifiers or dates are not allowed "
            f"in national aggregate intake: {', '.join(event_level)}"
        )
    unstructured_text = [
        name for name in names
        if any(part in name for part in FORBIDDEN_UNSTRUCTURED_TEXT_PARTS)
    ]
    if unstructured_text:
        raise ValueError(
            "Rejected schema: unstructured free-text fields are not allowed "
            f"in national aggregate intake: {', '.join(unstructured_text)}"
        )
    country_pair_fields = [
        name for name in names
        if name in {
            "country_of_origin", "country_of_asylum", "country_of_origin_iso",
            "country_of_asylum_iso", "origin_country", "asylum_country",
            "origin_country_iso3", "asylum_country_iso3",
        }
    ]
    if country_pair_fields:
        raise ValueError(
            "Rejected schema: country-pair observations are outside national aggregate intake: "
            + ", ".join(country_pair_fields)
        )
    has_year = any(name in {"year", "year_display", "start_year", "date", "reporting_date", "period", "period_start", "week", "month"} for name in names)
    has_country = any(
        name in {
            "country", "country_name", "country_code", "country_iso",
            "country_iso3", "iso_code", "country_of_residence",
            # Historical H-DATA country identifiers; keep source systems distinct.
            "isd_country", "isd_code",
            "cow_country", "cow_code",
            "v_dem_country", "v_dem_code",
            "gw_code",
        } or name.startswith("country_")
        for name in names
    )
    if not has_year:
        raise ValueError("Rejected schema: no aggregate reporting-period key was found.")
    if not has_country:
        raise ValueError("Rejected schema: no country/economy-level key was found.")
    return names


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _atomic_write_text_no_overwrite(path: Path, content: str) -> None:
    """Publish a complete text file without replacing an existing path."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=path.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def write_manifest(source_id: str, metadata: dict, output_file: Path, rows: int, columns: list[str]) -> None:
    destination = output_file.parent
    manifest_path = destination / f"{output_file.stem}.manifest.json"
    manifest = {
        "source_id": source_id,
        "platform": metadata["platform"],
        "dataset_id": metadata["dataset"],
        "source_url": metadata["url"],
        "licence_review": metadata["licence"],
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "rows": rows,
        "columns": columns,
        "file": output_file.name,
        "sha256": sha256_file(output_file),
        "status": "local_snapshot_pending_human_review",
        "limitations": [
            "Community mirrors and repackagings are derivatives, not independent corroboration.",
            "Verify current upstream terms, snapshot date, definitions and attribution.",
            "Keep domains and measurement units separate; missing values are not zero.",
        ],
    }
    _atomic_write_text_no_overwrite(
        manifest_path,
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
    )

def save_frame(frame, source_id: str, metadata: dict) -> None:
    if frame.empty:
        raise ValueError(f"{source_id}: dataset returned no rows.")
    if source_id == "hf-pak-health" and "country_iso3" not in frame.columns:
        frame = frame.copy()
        frame["country_iso3"] = "PAK"
    columns = validate_aggregate_columns(frame.columns)
    destination = OUTPUT_ROOT / metadata["folder"]
    destination.mkdir(parents=True, exist_ok=True)
    output_file = destination / f"{source_id}.csv"
    manifest_path = destination / f"{source_id}.manifest.json"
    if output_file.exists() or manifest_path.exists():
        raise FileExistsError(
            f"{source_id}: refusing to overwrite an existing local snapshot or manifest."
        )

    fd, name = tempfile.mkstemp(prefix=f".{source_id}.", suffix=".tmp", dir=destination)
    os.close(fd)
    temporary = Path(name)
    try:
        frame.to_csv(temporary, index=False)
        with temporary.open("rb+") as stream:
            os.fsync(stream.fileno())
        os.link(temporary, output_file)
        try:
            write_manifest(source_id, metadata, output_file, int(len(frame)), columns)
        except Exception:
            output_file.unlink(missing_ok=True)
            raise
    finally:
        temporary.unlink(missing_ok=True)
    print(f"Saved {source_id}: {len(frame):,} rows -> {output_file}")



def acquire_huggingface(source_id: str) -> None:
    """Acquire one allowlisted country-level aggregate dataset from Hugging Face."""
    from datasets import load_dataset

    metadata = SOURCES[source_id]
    kwargs = {"split": "train"}
    if metadata.get("config"):
        kwargs["name"] = metadata["config"]
    dataset = load_dataset(metadata["dataset"], **kwargs)
    save_frame(dataset.to_pandas(), source_id, metadata)



def acquire_kaggle_life_expectancy() -> None:
    import pandas as pd
    import kagglehub

    metadata = SOURCES["kaggle-life-expectancy"]
    source_dir = Path(kagglehub.dataset_download(metadata["dataset"]))
    candidates = list(source_dir.rglob("*.xls")) + list(source_dir.rglob("*.xlsx"))
    if not candidates:
        raise FileNotFoundError("No World Bank Excel workbook found in Kaggle download.")
    workbook = pd.read_excel(candidates[0], skiprows=3)
    required = {"Country Name", "Country Code", "Indicator Code"}
    if not required.issubset(set(workbook.columns)):
        raise ValueError("Unexpected World Bank workbook layout; manual review required.")
    selected = workbook[workbook["Indicator Code"] == "SP.DYN.LE00.IN"].copy()
    year_columns = [c for c in selected.columns if re.fullmatch(r"\d{4}", str(c))]
    if not year_columns:
        raise ValueError("No year columns found in World Bank workbook.")
    frame = selected.melt(
        id_vars=["Country Name", "Country Code", "Indicator Code"],
        value_vars=year_columns,
        var_name="year",
        value_name="life_expectancy_at_birth_years",
    )
    frame = frame.rename(columns={
        "Country Name": "country_name",
        "Country Code": "country_iso3",
        "Indicator Code": "indicator_code",
    })
    frame["year"] = frame["year"].astype(int)
    frame = frame.dropna(subset=["life_expectancy_at_birth_years"])
    save_frame(frame, "kaggle-life-expectancy", metadata)


def configure_system_certificates() -> None:
    """Use the operating system trust store; never disable TLS verification."""
    try:
        import truststore
    except ImportError as exc:
        raise RuntimeError(
            "Secure system certificate support is unavailable. Install "
            "requirements-data-intake.txt, then retry; TLS verification stays enabled."
        ) from exc
    truststore.inject_into_ssl()


def decode_hcd_csv(payload: bytes):
    """Decode H-DATA CSV bytes with explicit legacy-encoding fallbacks."""
    import pandas as pd

    errors = []
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            frame = pd.read_csv(io.BytesIO(payload), encoding=encoding)
            print(f"H-DATA source text decoded with {encoding}.")
            return frame
        except UnicodeDecodeError as exc:
            errors.append(f"{encoding}: {exc}")
    raise UnicodeError(
        "H-DATA CSV could not be decoded with UTF-8, Windows-1252 or Latin-1: "
        + "; ".join(errors)
    )


def read_hcd_csv(url: str):
    """Download and decode the H-DATA country-year CSV."""
    return decode_hcd_csv(fetch_source_bytes(url))


def acquire_hcd_country_year() -> None:
    """Download historical country-year conflict participation indicators only."""
    configure_system_certificates()
    metadata = SOURCES["hcd-country-year"]
    frame = read_hcd_csv(metadata["url"])
    save_frame(frame, "hcd-country-year", metadata)


def acquire_owid_covid() -> None:
    """Download OWID historical country-day COVID aggregates; omit region/world rows."""
    import pandas as pd

    metadata = SOURCES["owid-covid"]
    payload = fetch_source_bytes(metadata["url"])
    frame = pd.read_csv(io.BytesIO(payload), low_memory=False)
    required = {"iso_code", "location", "date"}
    if not required.issubset(frame.columns):
        raise ValueError(
            "Unexpected OWID historical CSV schema; expected iso_code, location and date. "
            f"Received columns: {list(frame.columns)[:30]}"
        )
    frame = frame[frame["iso_code"].astype(str).str.fullmatch(r"[A-Z]{3}", na=False)].copy()
    if frame.empty:
        raise ValueError("No country-level rows found in OWID COVID dataset.")
    blocked = [name for name in frame.columns if any(part in normalise_column(name) for part in FORBIDDEN_COLUMN_PARTS)]
    if blocked:
        raise ValueError(f"Rejected COVID schema with personal/location fields: {blocked}")
    save_frame(frame, "owid-covid", metadata)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        required=True,
        choices=list(SOURCES),
        help="One explicitly selected, allowlisted source identifier.",
    )
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Perform the network download. Without this flag, show a dry-run only.",
    )
    args = parser.parse_args()
    selected = [args.source]
    if not args.execute:
        metadata = SOURCES[args.source]
        print("DRY RUN — no network request or local file write was performed.")
        print(f"Source: {args.source}")
        print(f"Platform: {metadata['platform']}")
        print(f"Dataset: {metadata['dataset']}")
        print(f"Source URL: {metadata['url']}")
        print(f"Declared licence note: {metadata['licence']}")
        print("Review the publisher terms and scope, then repeat with --execute to download.")
        return 0
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    failures = []
    for source_id in selected:
        try:
            if source_id.startswith("hf-"):
                acquire_huggingface(source_id)
            elif source_id == "kaggle-life-expectancy":
                acquire_kaggle_life_expectancy()
            elif source_id == "hcd-country-year":
                acquire_hcd_country_year()
            elif source_id == "owid-covid":
                acquire_owid_covid()
        except Exception as exc:
            failures.append((source_id, str(exc)))
            print(f"FAILED {source_id}: {exc}", file=sys.stderr)
    if failures:
        print("\nSome sources were not acquired:", file=sys.stderr)
        for source_id, message in failures:
            print(f"- {source_id}: {message}", file=sys.stderr)
        return 1
    print("\nAcquisition finished. Review each manifest before using any data.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
