#!/usr/bin/env python3
"""Inventory local CIVID aggregate snapshots without changing or approving data."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

try:
    from .audit_aggregate_schema import audit_aggregate_column_names, normalise_column
except ImportError:  # Direct execution: python scripts/<module>.py
    from audit_aggregate_schema import audit_aggregate_column_names, normalise_column

try:
    from .audit_intake_manifests import audit_manifest
except ImportError:  # Direct execution: python scripts/<module>.py
    from audit_intake_manifests import audit_manifest


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_csv_header(path: Path) -> tuple[list[str] | None, str | None]:
    """Read only the CSV header; never load or expose data rows."""
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as stream:
            header = next(csv.reader(stream), None)
    except (OSError, UnicodeError, csv.Error) as exc:
        return None, f"csv_header_unreadable: {type(exc).__name__}"
    if not header:
        return None, "csv_header_missing_or_empty"
    if any(not isinstance(value, str) or not value.strip() for value in header):
        return header, "csv_header_contains_blank_field_name"
    return header, None


def inspect_manifest(manifest_path: Path, root: Path) -> dict:
    """Return safe metadata for one manifest; never read or expose data rows."""
    resolved_root = root.resolve()
    resolved_manifest = manifest_path.resolve()
    try:
        resolved_manifest.relative_to(resolved_root)
    except ValueError:
        return {
            "manifest": str(manifest_path),
            "dataset_id": manifest_path.stem,
            "publisher": None,
            "status": "unknown",
            "file": None,
            "rows": None,
            "sha256": None,
            "state": "invalid",
            "schema_review_state": "flagged_for_manual_schema_review",
            "schema_warnings": ["manifest_path_outside_inventory_root"],
            "errors": ["Manifest escapes inventory root."],
        }

    errors = audit_manifest(resolved_manifest, resolved_root)
    try:
        metadata = json.loads(resolved_manifest.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        metadata = {}
    if not isinstance(metadata, dict):
        metadata = {}

    file_value = metadata.get("file")
    data_path = (resolved_manifest.parent / file_value).resolve() if isinstance(file_value, str) else None
    contained = False
    if data_path is not None:
        try:
            data_path.relative_to(resolved_root)
            contained = data_path.is_file()
        except ValueError:
            contained = False

    digest = None
    if contained and not errors:
        try:
            digest = sha256_file(data_path)
        except OSError as exc:
            errors.append(f"{resolved_manifest}: cannot hash referenced file ({exc})")

    actual_columns = None
    schema_warnings: list[str] = []
    if contained:
        actual_columns, header_warning = read_csv_header(data_path)
        if header_warning:
            schema_warnings.append(header_warning)
        if actual_columns is not None:
            schema_warnings.extend(audit_aggregate_column_names(actual_columns))
            declared_columns = metadata.get("columns")
            declared_normalised = (
                [normalise_column(value) for value in declared_columns]
                if isinstance(declared_columns, list)
                and all(isinstance(value, str) for value in declared_columns)
                else None
            )
            actual_normalised = [normalise_column(value) for value in actual_columns]
            if declared_normalised != actual_normalised:
                schema_warnings.append("declared_columns_do_not_match_csv_header")
    else:
        schema_warnings.extend(audit_aggregate_column_names(metadata.get("columns", [])))
    schema_warnings = sorted(set(schema_warnings))
    return {
        "manifest": resolved_manifest.relative_to(resolved_root).as_posix(),
        "dataset_id": str(metadata.get("source_id") or metadata.get("dataset_id") or resolved_manifest.stem),
        "publisher": metadata.get("publisher") if isinstance(metadata.get("publisher"), str) else None,
        "status": metadata.get("status") if isinstance(metadata.get("status"), str) else "unknown",
        "file": data_path.relative_to(resolved_root).as_posix() if contained else None,
        "rows": metadata.get("rows") if isinstance(metadata.get("rows"), int) and not isinstance(metadata.get("rows"), bool) else None,
        "sha256": digest,
        "state": "integrity_valid_pending_review" if not errors else "invalid",
        "schema_review_state": (
            "flagged_for_manual_schema_review" if schema_warnings
            else "no_name_flags_detected_manual_review_still_required"
        ),
        "schema_warnings": schema_warnings,
        "errors": errors,
    }


def build_inventory(root: Path) -> dict:
    root = root.resolve()
    if not root.exists():
        raise FileNotFoundError(f"Inventory root does not exist: {root}")
    if not root.is_dir():
        raise NotADirectoryError(f"Inventory root is not a directory: {root}")

    manifests = sorted(path for path in root.rglob("*.manifest.json") if path.is_file())
    entries = [inspect_manifest(path, root) for path in manifests]
    status_counts = Counter(entry["status"] for entry in entries)
    state_counts = Counter(entry["state"] for entry in entries)
    hashes: dict[str, list[str]] = defaultdict(list)
    for entry in entries:
        if entry["sha256"]:
            hashes[entry["sha256"]].append(entry["manifest"])
    duplicate_groups = [paths for paths in hashes.values() if len(paths) > 1]

    return {
        "inventory_root": str(root),
        "manifest_count": len(entries),
        "valid_snapshot_count": sum(entry["state"] == "integrity_valid_pending_review" for entry in entries),
        "invalid_snapshot_count": sum(entry["state"] == "invalid" for entry in entries),
        "schema_flagged_count": sum(bool(entry.get("schema_warnings")) for entry in entries),
        "schema_no_name_flags_count": sum(not entry.get("schema_warnings") for entry in entries),
        "status_counts": dict(sorted(status_counts.items())),
        "state_counts": dict(sorted(state_counts.items())),
        "duplicate_content_groups": duplicate_groups,
        "datasets": entries,
        "limitations": [
            "A manifest is an intake record, not proof of an independent dataset.",
            "Checksum and structural validity do not verify factual accuracy, licence, methodology or comparability.",
            "No dataset is approved or promoted by this inventory.",
            "Column-name screening can flag obvious risks but cannot prove that rows are safely aggregated.",
            "A schema with no name flags still requires human review of the actual dataset and methodology.",
            "No dataset values are printed, modified, uploaded or published.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/external"), help="Local snapshot root.")
    parser.add_argument("--json", action="store_true", help="Print the full machine-readable inventory.")
    args = parser.parse_args()
    try:
        inventory = build_inventory(args.root)
    except (OSError, ValueError) as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(inventory, indent=2, sort_keys=True))
        return 1 if inventory["invalid_snapshot_count"] else 0

    print(f"Local manifests: {inventory['manifest_count']}")
    print(f"Integrity-valid snapshots: {inventory['valid_snapshot_count']}")
    print(f"Invalid snapshots: {inventory['invalid_snapshot_count']}")
    print(f"Snapshots flagged for schema review: {inventory['schema_flagged_count']}")
    print(f"Snapshots with no column-name flags (not approval): {inventory['schema_no_name_flags_count']}")
    print(f"Duplicate content groups: {len(inventory['duplicate_content_groups'])}")
    for status, count in inventory["status_counts"].items():
        print(f"Status {status}: {count}")
    for item in inventory["datasets"]:
        print(f"[{item['state']}] {item['dataset_id']} — {item['manifest']}")
        print(f"  Schema: {item['schema_review_state']}")
        for warning in item["schema_warnings"]:
            print(f"  [SCHEMA REVIEW] {warning}")
        for error in item["errors"]:
            print(f"  [ERROR] {error}")
    print("No data values were read into the report, changed, approved or published.")
    return 1 if inventory["invalid_snapshot_count"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
