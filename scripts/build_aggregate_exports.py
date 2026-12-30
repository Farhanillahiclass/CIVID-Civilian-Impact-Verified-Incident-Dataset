#!/usr/bin/env python3
"""Validate and copy one explicitly reviewed country-year aggregate snapshot.

This is a fail-closed publication gate, not a source-verification system.
It never reads legacy phase/event tables and never combines sources.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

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
    missing = [key for key in REQUIRED_METADATA if not isinstance(manifest.get(key), str) or not manifest[key].strip()]
    if missing:
        raise ExportError("Missing reviewed metadata: " + ", ".join(missing))
    review = manifest.get("human_review")
    if not isinstance(review, dict) or not all(
        isinstance(review.get(key), str) and review[key].strip()
        for key in ("reviewer", "reviewed_at", "approval_reference")
    ):
        raise ExportError("Human review metadata must include reviewer, reviewed_at and approval_reference.")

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
    if isinstance(manifest.get("rows"), bool) or not isinstance(manifest.get("rows"), int) or manifest["rows"] < 0:
        raise ExportError("Manifest rows must be a non-negative integer.")

    rows = []
    seen = set()
    try:
        with source.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream, strict=True)
            if reader.fieldnames != list(SOURCE_COLUMNS):
                raise ExportError("CSV header does not match the approved aggregate schema.")
            for line, row in enumerate(reader, start=2):
                code = (row.get("country_iso3") or "").strip().upper()
                year_text = (row.get("year") or "").strip()
                indicator = (row.get("indicator_code") or "").strip()
                value_text = (row.get("value") or "").strip()
                if not re.fullmatch(r"[A-Z]{3}", code):
                    raise ExportError(f"Invalid country code at CSV line {line}.")
                if not re.fullmatch(r"\d{4}", year_text):
                    raise ExportError(f"Invalid year at CSV line {line}.")
                if not indicator:
                    raise ExportError(f"Missing indicator code at CSV line {line}.")
                if value_text:
                    try:
                        number = float(value_text)
                    except ValueError as exc:
                        raise ExportError(f"Non-numeric value at CSV line {line}.") from exc
                    if not __import__("math").isfinite(number) or number < 0:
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


def write_export(manifest: dict, rows: list[dict], output_root: Path) -> Path:
    source_id = manifest.get("source_id")
    if not isinstance(source_id, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", source_id):
        raise ExportError("source_id must contain only letters, digits, underscores or hyphens.")
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / f"{source_id}.csv"
    if destination.exists() or destination.with_suffix(".manifest.json").exists():
        raise ExportError("Refusing to overwrite an existing aggregate export.")
    fd, temporary = tempfile.mkstemp(prefix=".aggregate-", suffix=".tmp", dir=output_root)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=OUTPUT_COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, destination)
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
            "sha256": sha256_file(destination),
            "status": "aggregate_export_generated_review_before_release",
            "note": "Single-source aggregate pass-through; no sources were combined and missing values remain blank.",
        }
        sidecar = destination.with_suffix(".manifest.json")
        sidecar.write_text(json.dumps(output_manifest, indent=2) + "\n", encoding="utf-8")
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    finally:
        Path(temporary).unlink(missing_ok=True)
    return destination


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, required=True, help="Reviewed snapshot manifest under data/external/")
    parser.add_argument("--intake-root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output-root", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    try:
        manifest, rows = load_reviewed_snapshot(args.manifest, args.intake_root)
        path = write_export(manifest, rows, args.output_root)
    except (ExportError, OSError) as exc:
        print(f"[BLOCKED] {exc}", file=sys.stderr)
        return 2
    print(f"[OK] Aggregate export generated: {path} ({len(rows)} rows)")
    print("[REVIEW] This output still requires publication review; metadata approval is not source verification.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
