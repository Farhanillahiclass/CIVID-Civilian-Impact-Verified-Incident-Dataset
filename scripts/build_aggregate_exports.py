#!/usr/bin/env python3
"""Validate and atomically write one explicitly reviewed country-year aggregate snapshot.

This fail-closed publication gate never reads legacy phase/event tables and never
combines sources. Approval metadata is a workflow control, not source verification.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import math
import os
import re
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

try:
    from .country_codes import is_valid_country_iso3
except ImportError:  # Direct execution: python scripts/<module>.py
    from country_codes import is_valid_country_iso3

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = ROOT / "data" / "external"
DEFAULT_OUTPUT = ROOT / "exports" / "aggregate"
REQUIRED_METADATA = (
    "publisher", "source_url", "licence", "definitions", "coverage",
    "reporting_period", "estimation_flags", "overlap_review",
)
OUTPUT_COLUMNS = (
    "country_iso3", "year", "indicator_code", "indicator_name", "value", "unit",
)
SOURCE_COLUMNS = ("country_name", *OUTPUT_COLUMNS)
APPROVED_STATUS = "approved_for_aggregate_publication"


class ExportError(ValueError):
    """Raised when a snapshot does not meet the publication gate."""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _valid_http_url(value: str) -> bool:
    """Accept public HTTP(S) source URLs without whitespace or embedded credentials."""
    if not value or value != value.strip() or any(ord(char) < 32 for char in value):
        return False
    try:
        parsed = urlsplit(value)
        # Accessing .port also rejects malformed and out-of-range port values.
        _ = parsed.port
        return (
            parsed.scheme.lower() in {"http", "https"}
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
        )
    except ValueError:
        return False


def _valid_review_date(value: str) -> bool:
    candidate = value.strip()
    try:
        if "T" in candidate:
            if not re.fullmatch(
                r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})",
                candidate,
            ):
                return False
            parsed = dt.datetime.fromisoformat(candidate.replace("Z", "+00:00"))
            return parsed.tzinfo is not None and parsed.utcoffset() is not None
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", candidate):
            return False
        dt.date.fromisoformat(candidate)
        return True
    except ValueError:
        return False


def load_reviewed_snapshot(manifest_path: Path, intake_root: Path) -> tuple[dict, list[dict]]:
    root = intake_root.resolve()
    manifest_path = manifest_path.resolve()
    try:
        manifest_path.relative_to(root)
    except ValueError as exc:
        raise ExportError("Manifest must be inside the configured intake root.") from exc

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ExportError(f"Cannot read manifest: {exc}") from exc
    if not isinstance(manifest, dict):
        raise ExportError("Manifest root must be an object.")
    if manifest.get("status") != APPROVED_STATUS:
        raise ExportError("Snapshot is not explicitly approved for aggregate publication.")
    missing = [
        key for key in REQUIRED_METADATA
        if not isinstance(manifest.get(key), str) or not manifest[key].strip()
    ]
    if missing:
        raise ExportError("Missing reviewed metadata: " + ", ".join(missing))
    if not _valid_http_url(manifest["source_url"]):
        raise ExportError("source_url must be an absolute HTTP or HTTPS URL with a host and no embedded credentials.")

    review = manifest.get("human_review")
    if not isinstance(review, dict) or not all(
        isinstance(review.get(key), str) and review[key].strip()
        for key in ("reviewer", "reviewed_at", "approval_reference")
    ):
        raise ExportError(
            "Human review metadata must include reviewer, reviewed_at and approval_reference."
        )
    if not _valid_review_date(review["reviewed_at"]):
        raise ExportError("human_review.reviewed_at must be an ISO date or datetime.")

    filename = manifest.get("file")
    if not isinstance(filename, str) or not filename.strip() or Path(filename).is_absolute():
        raise ExportError("Manifest file must be a relative path.")
    source = (manifest_path.parent / filename).resolve()
    try:
        source.relative_to(root)
    except ValueError as exc:
        raise ExportError("Snapshot path escapes the intake root.") from exc
    if not source.is_file():
        raise ExportError("Snapshot file does not exist.")
    expected_hash = manifest.get("sha256")
    if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected_hash):
        raise ExportError("Manifest SHA-256 is invalid.")
    if sha256_file(source) != expected_hash.lower():
        raise ExportError("Snapshot SHA-256 does not match its manifest.")

    declared = manifest.get("columns")
    if declared != list(SOURCE_COLUMNS):
        raise ExportError("Snapshot columns do not match the approved aggregate schema.")
    if isinstance(manifest.get("rows"), bool) or not isinstance(manifest.get("rows"), int) or manifest["rows"] < 1:
        raise ExportError("Manifest rows must be a positive integer for publication.")

    rows: list[dict] = []
    seen: set[tuple[str, str, str]] = set()
    try:
        with source.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            if reader.fieldnames != list(SOURCE_COLUMNS):
                raise ExportError("CSV header does not match the approved aggregate schema.")
            for line, row in enumerate(reader, start=2):
                if None in row or any(value is None for value in row.values()):
                    raise ExportError(f"CSV row width does not match the header at line {line}.")
                country_name = (row.get("country_name") or "").strip()
                code = (row.get("country_iso3") or "").strip()
                year_text = (row.get("year") or "").strip()
                indicator = (row.get("indicator_code") or "").strip()
                indicator_name = (row.get("indicator_name") or "").strip()
                unit = (row.get("unit") or "").strip()
                value_text = (row.get("value") or "").strip()
                if not country_name:
                    raise ExportError(f"Missing country name at CSV line {line}.")
                if not is_valid_country_iso3(code):
                    raise ExportError(
                        f"Invalid or unrecognized ISO 3166 alpha-3 country code at CSV line {line}."
                    )
                if not re.fullmatch(r"\d{4}", year_text) or not 1 <= int(year_text) <= 9999:
                    raise ExportError(f"Invalid year at CSV line {line}.")
                if not indicator or not indicator_name or not unit:
                    raise ExportError(f"Missing indicator metadata or unit at CSV line {line}.")
                if value_text:
                    try:
                        number = float(value_text)
                    except ValueError as exc:
                        raise ExportError(f"Non-numeric value at CSV line {line}.") from exc
                    if not math.isfinite(number) or number < 0:
                        raise ExportError(f"Invalid numeric value at CSV line {line}.")
                key = (code, year_text, indicator)
                if key in seen:
                    raise ExportError("Duplicate country/year/indicator observations are not allowed.")
                seen.add(key)
                rows.append({column: (row.get(column) or "").strip() for column in OUTPUT_COLUMNS})
    except (OSError, UnicodeError, csv.Error) as exc:
        raise ExportError(f"CSV cannot be read safely: {exc}") from exc
    if len(rows) != manifest["rows"]:
        raise ExportError("CSV row count does not match the manifest.")
    return manifest, rows


def _write_temp_file(directory: Path, prefix: str, content_writer) -> Path:
    fd, name = tempfile.mkstemp(prefix=prefix, suffix=".tmp", dir=directory)
    path = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            content_writer(stream)
            stream.flush()
            os.fsync(stream.fileno())
    except Exception:
        path.unlink(missing_ok=True)
        raise
    return path


def write_export(manifest_path: Path, intake_root: Path, output_root: Path) -> Path:
    """Validate a reviewed manifest and its source snapshot before writing exports."""
    manifest, rows = load_reviewed_snapshot(manifest_path, intake_root)
    return _write_export(manifest, rows, output_root)


def _write_export(manifest: dict, rows: list[dict], output_root: Path) -> Path:
    source_id = manifest.get("source_id")
    if not isinstance(source_id, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", source_id):
        raise ExportError("source_id must contain only letters, digits, underscores or hyphens.")
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / f"{source_id}.csv"
    sidecar = destination.with_suffix(".manifest.json")
    if destination.exists() or sidecar.exists():
        raise ExportError("Refusing to overwrite an existing aggregate export.")

    csv_temp: Path | None = None
    manifest_temp: Path | None = None
    csv_created = False
    sidecar_created = False
    try:
        def write_csv(stream):
            writer = csv.DictWriter(stream, fieldnames=OUTPUT_COLUMNS)
            writer.writeheader()
            writer.writerows(rows)

        csv_temp = _write_temp_file(output_root, ".aggregate-csv-", write_csv)
        output_manifest = {
            "source_id": source_id,
            "publisher": manifest["publisher"],
            "source_url": manifest["source_url"],
            "licence": manifest["licence"],
            "definitions": manifest["definitions"],
            "coverage": manifest["coverage"],
            "reporting_period": manifest["reporting_period"],
            "estimation_flags": manifest["estimation_flags"],
            "overlap_review": manifest["overlap_review"],
            "human_review": manifest["human_review"],
            "rows": len(rows),
            "columns": list(OUTPUT_COLUMNS),
            "sha256": sha256_file(csv_temp),
            "status": "aggregate_export_generated_review_before_release",
            "note": "Single-source aggregate pass-through; no sources were combined and missing values remain blank.",
        }
        manifest_text = json.dumps(output_manifest, indent=2) + "\n"
        manifest_temp = _write_temp_file(
            output_root, ".aggregate-manifest-",
            lambda stream: stream.write(manifest_text),
        )
        # Hard links publish complete, fsynced files atomically and refuse overwrites.
        os.link(csv_temp, destination)
        csv_created = True
        os.link(manifest_temp, sidecar)
        sidecar_created = True
    except Exception:
        if sidecar_created:
            sidecar.unlink(missing_ok=True)
        if csv_created:
            destination.unlink(missing_ok=True)
        raise
    finally:
        if csv_temp is not None:
            csv_temp.unlink(missing_ok=True)
        if manifest_temp is not None:
            manifest_temp.unlink(missing_ok=True)
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True, help="Reviewed snapshot manifest under data/external/")
    parser.add_argument("--intake-root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    try:
        path = write_export(args.manifest, args.intake_root, args.output_root)
    except (ExportError, OSError) as exc:
        print(f"[BLOCKED] {exc}", file=sys.stderr)
        return 2
    print(f"[OK] Aggregate export generated: {path}")
    print("[REVIEW] This output still requires publication review; metadata approval is not source verification.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
