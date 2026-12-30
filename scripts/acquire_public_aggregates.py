#!/usr/bin/env python3
"""Acquire a small, reviewed set of public aggregate datasets locally.

Third-party files are written only under data/external/ (Git-ignored).
No conflict event-level data, personal records, social posts or precise
coordinates are acquired by this script.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable

ROOT = Path(__file__).resolve().parents[1]
OUTPUT_ROOT = ROOT / "data" / "external"

SOURCES = {
    "hf-unhcr": {
        "platform": "huggingface",
        "dataset": "yuiseki/unhcr-refugee-stats",
        "config": "2026-10-04.population",
        "url": "https://huggingface.co/datasets/yuiseki/unhcr-refugee-stats",
        "licence": "CC BY 4.0 declared by dataset card; subject to UNHCR dataset terms",
        "folder": "hf_unhcr_population",
    },
    "hf-pak-health": {
        "platform": "huggingface",
        "dataset": "junaid008/pak_health_indicators",
        "config": None,
        "url": "https://huggingface.co/datasets/junaid008/pak_health_indicators",
        "licence": "CC BY 4.0 declared by dataset card; WHO terms and attribution apply",
        "folder": "hf_pak_health_indicators",
    },
    "kaggle-unhcr": {
        "platform": "kaggle",
        "dataset": "unitednations/refugee-data",
        "url": "https://www.kaggle.com/unitednations/refugee-data",
        "licence": "CC BY-SA 4.0 declared by Kaggle card; verify current UNHCR terms",
        "folder": "kaggle_unhcr_refugee_data",
    },
}

# Reject fields that could expose personal records or fine-grained locations.
FORBIDDEN_COLUMN_PARTS = (
    "email", "phone", "telephone", "person_name", "full_name",
    "patient_id", "victim_id", "social_media", "username", "user_handle",
    "street_address", "exact_location", "latitude", "longitude",
    "coordinate", "gps", "geopoint",
)


def normalise_column(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


def validate_aggregate_columns(columns: Iterable[object]) -> list[str]:
    names = [normalise_column(column) for column in columns]
    if not names or any(not name for name in names):
        raise ValueError("Dataset has an empty or missing column name.")

    blocked = [
        name for name in names
        if any(part in name for part in FORBIDDEN_COLUMN_PARTS)
    ]
    if blocked:
        raise ValueError(
            "Rejected schema: personal/contact or precise-location fields "
            f"were found: {', '.join(blocked)}"
        )

    has_year = any(name in {"year", "year_display", "start_year"} for name in names)
    has_country = any(
        name in {
            "country", "country_name", "country_code", "country_iso",
            "country_iso3", "country_of_origin", "country_of_asylum",
            "country_of_residence", "country_of_origin_iso",
            "country_of_asylum_iso",
        }
        or name.startswith("country_")
        for name in names
    )
    if not has_year:
        raise ValueError("Rejected schema: no annual time key was found.")
    if not has_country:
        raise ValueError("Rejected schema: no country-level key was found.")
    return names


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def save_frame(frame, source_id: str, metadata: dict) -> None:
    import pandas as pd

    if frame.empty:
        raise ValueError(f"{source_id}: dataset returned no rows.")

    # This Hugging Face table is explicitly Pakistan-only and has no country
    # column, so add its documented national scope before schema validation.
    if source_id == "hf-pak-health" and "country_iso3" not in frame.columns:
        frame = frame.copy()
        frame["country_iso3"] = "PAK"

    # Exclude one non-essential series from the health snapshot.
    if source_id == "hf-pak-health":
        frame = frame.drop(
            columns=[c for c in frame.columns if normalise_column(c) == "suicide_rate_per_100k"],
            errors="ignore",
        )

    columns = validate_aggregate_columns(frame.columns)

    destination = OUTPUT_ROOT / metadata["folder"]
    destination.mkdir(parents=True, exist_ok=True)
    output_file = destination / f"{source_id}.csv"
    frame.to_csv(output_file, index=False)

    manifest = {
        "source_id": source_id,
        "platform": metadata["platform"],
        "dataset_id": metadata["dataset"],
        "source_url": metadata["url"],
        "licence_review": metadata["licence"],
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "rows": int(len(frame)),
        "columns": columns,
        "file": output_file.name,
        "sha256": sha256_file(output_file),
        "status": "local_snapshot_pending_human_review",
        "limitations": [
            "Community repackaging is not independent corroboration.",
            "Verify current upstream terms and source definitions before publication.",
            "Do not combine with other domains or treat missing values as zero.",
        ],
    }
    (destination / "intake_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Saved {source_id}: {len(frame):,} rows -> {output_file}")


def acquire_huggingface(source_id: str) -> None:
    from datasets import load_dataset

    metadata = SOURCES[source_id]
    kwargs = {"split": "train"}
    if metadata.get("config"):
        kwargs["name"] = metadata["config"]
    dataset = load_dataset(metadata["dataset"], **kwargs)
    frame = dataset.to_pandas()
    save_frame(frame, source_id, metadata)


def acquire_kaggle_unhcr() -> None:
    import pandas as pd
    import kagglehub

    metadata = SOURCES["kaggle-unhcr"]
    source_dir = Path(kagglehub.dataset_download(metadata["dataset"]))
    destination = OUTPUT_ROOT / metadata["folder"]
    destination.mkdir(parents=True, exist_ok=True)

    # Only annual aggregate files are considered. Monthly application tables
    # and any unrecognised files are deliberately excluded.
    allowed_names = {"time_series.csv", "persons_of_concern.csv"}
    found = 0
    for path in sorted(source_dir.rglob("*.csv")):
        if path.name.lower() not in allowed_names:
            continue
        frame = pd.read_csv(path)
        columns = validate_aggregate_columns(frame.columns)
        output_file = destination / path.name
        shutil.copy2(path, output_file)
        manifest = {
            "source_id": "kaggle-unhcr",
            "platform": "kaggle",
            "dataset_id": metadata["dataset"],
            "source_url": metadata["url"],
            "licence_review": metadata["licence"],
            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
            "rows": int(len(frame)),
            "columns": columns,
            "file": output_file.name,
            "sha256": sha256_file(output_file),
            "status": "local_snapshot_pending_human_review",
            "limitations": [
                "This is a repackaging of UNHCR statistics, not independent evidence.",
                "Verify upstream terms, snapshot date and definitions before publication.",
            ],
        }
        (destination / f"{path.stem}.manifest.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        found += 1
        print(f"Saved Kaggle aggregate: {path.name} ({len(frame):,} rows)")

    if not found:
        raise FileNotFoundError(
            "No approved annual aggregate CSV was found in the Kaggle download."
        )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--source",
        required=True,
        choices=["hf-unhcr", "hf-pak-health", "kaggle-unhcr", "all"],
    )
    args = parser.parse_args()

    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    selected = (
        ["hf-unhcr", "hf-pak-health", "kaggle-unhcr"]
        if args.source == "all"
        else [args.source]
    )

    failures = []
    for source_id in selected:
        try:
            if source_id.startswith("hf-"):
                acquire_huggingface(source_id)
            else:
                acquire_kaggle_unhcr()
        except Exception as exc:  # Report each source independently.
            failures.append((source_id, str(exc)))
            print(f"FAILED {source_id}: {exc}", file=sys.stderr)

    if failures:
        print("\nSome sources were not acquired:", file=sys.stderr)
        for source_id, message in failures:
            print(f"- {source_id}: {message}", file=sys.stderr)
        return 1

    print("\nAcquisition finished. Review every manifest before using any data.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
