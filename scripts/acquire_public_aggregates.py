#!/usr/bin/env python3
"""Acquire selected public country/economy-year aggregates locally.

Downloaded third-party files stay under data/external/ (Git-ignored).
The script excludes person-level records, social posts and precise locations.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
# Keep third-party caches on the CIVID drive, not the Windows C: profile.
CACHE_ROOT = ROOT / ".cache"
os.environ["XDG_CACHE_HOME"] = str(CACHE_ROOT)
os.environ["HF_HOME"] = str(CACHE_ROOT / "huggingface")
os.environ["HF_HUB_CACHE"] = str(CACHE_ROOT / "huggingface" / "hub")
os.environ["HF_DATASETS_CACHE"] = str(CACHE_ROOT / "huggingface" / "datasets")
os.environ["KAGGLEHUB_CACHE"] = str(CACHE_ROOT / "kagglehub")
OUTPUT_ROOT = ROOT / "data" / "external"

SOURCES = {
    "hf-unhcr": {
        "platform": "huggingface",
        "dataset": "yuiseki/unhcr-refugee-stats",
        "config": "2026-10-04.population",
        "url": "https://huggingface.co/datasets/yuiseki/unhcr-refugee-stats",
        "licence": "CC BY 4.0 declared by card; subject to current UNHCR dataset terms",
        "folder": "hf_unhcr_population",
    },
    "hf-pak-health": {
        "platform": "huggingface",
        "dataset": "junaid008/pak_health_indicators",
        "config": None,
        "url": "https://huggingface.co/datasets/junaid008/pak_health_indicators",
        "licence": "CC BY 4.0 declared by card; WHO source attribution and terms apply",
        "folder": "hf_pak_health_indicators",
    },
    "hf-wdi-health": {
        "platform": "huggingface",
        "dataset": "yuiseki/worldbank-wdi",
        "config": "2026-10-01.data",
        "url": "https://huggingface.co/datasets/yuiseki/worldbank-wdi",
        "licence": "CC BY 4.0 declared by card; World Bank attribution and dispute terms apply",
        "folder": "hf_worldbank_health_indicators",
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
    "kaggle-unhcr": {
        "platform": "kaggle",
        "dataset": "unitednations/refugee-data",
        "url": "https://www.kaggle.com/datasets/unitednations/refugee-data",
        "licence": "CC BY-SA 4.0 declared by Kaggle card; verify current UNHCR terms",
        "folder": "kaggle_unhcr_refugee_data",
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
            f"in country-year intake: {', '.join(event_level)}"
        )
    has_year = any(name in {"year", "year_display", "start_year"} for name in names)
    has_country = any(
        name in {
            "country", "country_name", "country_code", "country_iso",
            "country_iso3", "country_of_origin", "country_of_asylum",
            "country_of_residence", "country_of_origin_iso",
            "country_of_asylum_iso",
            # Historical H-DATA country identifiers; keep source systems distinct.
            "isd_country", "isd_code",
            "cow_country", "cow_code",
            "v_dem_country", "v_dem_code",
            "gw_code",
        } or name.startswith("country_")
        for name in names
    )
    if not has_year:
        raise ValueError("Rejected schema: no annual time key was found.")
    if not has_country:
        raise ValueError("Rejected schema: no country/economy-level key was found.")
    return names


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_manifest(source_id: str, metadata: dict, output_file: Path, rows: int, columns: list[str]) -> None:
    destination = output_file.parent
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
    (destination / f"{output_file.stem}.manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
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
    frame.to_csv(output_file, index=False)
    write_manifest(source_id, metadata, output_file, int(len(frame)), columns)
    print(f"Saved {source_id}: {len(frame):,} rows -> {output_file}")


def acquire_hf_wdi_health(source_id: str, metadata: dict) -> None:
    """Stream WDI and retain only a small, preselected health-indicator set."""
    import pandas as pd
    from datasets import load_dataset

    stream = load_dataset(
        metadata["dataset"],
        name=metadata["config"],
        split="train",
        streaming=True,
    )
    rows = []
    for row in stream:
        if row.get("indicator_code") in HEALTH_INDICATORS:
            rows.append(row)
    frame = pd.DataFrame(rows)
    if frame.empty:
        raise ValueError("No selected health indicator rows were returned.")
    save_frame(frame, source_id, metadata)


def acquire_huggingface(source_id: str) -> None:
    from datasets import load_dataset

    metadata = SOURCES[source_id]
    if source_id == "hf-wdi-health":
        acquire_hf_wdi_health(source_id, metadata)
        return
    kwargs = {"split": "train"}
    if metadata.get("config"):
        kwargs["name"] = metadata["config"]
    dataset = load_dataset(metadata["dataset"], **kwargs)
    save_frame(dataset.to_pandas(), source_id, metadata)


def acquire_kaggle_unhcr() -> None:
    import pandas as pd
    import kagglehub

    metadata = SOURCES["kaggle-unhcr"]
    source_dir = Path(kagglehub.dataset_download(metadata["dataset"]))
    destination = OUTPUT_ROOT / metadata["folder"]
    destination.mkdir(parents=True, exist_ok=True)
    allowed_names = {"time_series.csv", "persons_of_concern.csv"}
    found = 0
    for path in sorted(source_dir.rglob("*.csv")):
        if path.name.lower() not in allowed_names:
            continue
        frame = pd.read_csv(path)
        columns = validate_aggregate_columns(frame.columns)
        output_file = destination / path.name
        shutil.copy2(path, output_file)
        write_manifest("kaggle-unhcr", metadata, output_file, int(len(frame)), columns)
        found += 1
        print(f"Saved Kaggle aggregate: {path.name} ({len(frame):,} rows)")
    if not found:
        raise FileNotFoundError("No approved annual aggregate CSV found in Kaggle download.")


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
    from urllib.request import urlopen

    with urlopen(url, timeout=60) as response:
        return decode_hcd_csv(response.read())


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
    frame = pd.read_csv(metadata["url"], low_memory=False)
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
    destination = OUTPUT_ROOT / metadata["folder"]
    destination.mkdir(parents=True, exist_ok=True)
    output_file = destination / "owid_covid_country_daily.csv"
    frame.to_csv(output_file, index=False)
    write_manifest("owid-covid", metadata, output_file, int(len(frame)), [normalise_column(c) for c in frame.columns])
    print(f"Saved OWID COVID country-day aggregates: {len(frame):,} rows -> {output_file}")

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        required=True,
        choices=[*SOURCES.keys(), "all"],
    )
    args = parser.parse_args()
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    selected = list(SOURCES) if args.source == "all" else [args.source]
    failures = []
    for source_id in selected:
        try:
            if source_id.startswith("hf-"):
                acquire_huggingface(source_id)
            elif source_id == "kaggle-unhcr":
                acquire_kaggle_unhcr()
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
