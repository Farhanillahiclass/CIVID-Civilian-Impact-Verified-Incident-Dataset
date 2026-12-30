#!/usr/bin/env python3
"""Safely reconstruct missing CSV column metadata in local intake manifests.

Dry-run is the default. --apply writes only the missing "columns" key after
validating the referenced file, path boundary, checksum, row count and CSV shape.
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


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalise_column(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")


def inspect_manifest(manifest_path: Path, root: Path) -> tuple[list[str] | None, str | None]:
    if manifest_path.is_symlink():
        return None, "manifest symlinks are not eligible for repair"
    root = root.resolve()
    manifest_path = manifest_path.resolve()
    try:
        manifest_path.relative_to(root)
    except ValueError:
        return None, "manifest is outside the audit root"

    try:
        item = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return None, f"cannot read valid JSON ({exc})"
    if not isinstance(item, dict):
        return None, "manifest root must be a JSON object"
    if item.get("status") != "local_snapshot_pending_human_review":
        return None, "only pending-review snapshots can be repaired"
    if "columns" in item:
        return None, "columns already exist; refusing to overwrite"
    for key in ("file", "sha256", "rows"):
        if key not in item:
            return None, f"missing required field: {key}"

    if not isinstance(item["file"], str) or not item["file"].strip():
        return None, "file must be a non-empty relative path"
    relative_file = Path(item["file"])
    if relative_file.is_absolute():
        return None, "manifest file path must be relative"
    data_path = (manifest_path.parent / relative_file).resolve()
    try:
        data_path.relative_to(root)
    except ValueError:
        return None, "referenced file escapes the audit root"
    if not data_path.is_file():
        return None, f"referenced file does not exist: {relative_file}"

    expected_hash = item["sha256"]
    if not isinstance(expected_hash, str) or not re.fullmatch(r"[0-9a-fA-F]{64}", expected_hash):
        return None, "sha256 must contain 64 hexadecimal characters"
    if sha256_file(data_path) != expected_hash.lower():
        return None, "SHA-256 mismatch"
    rows = item["rows"]
    if isinstance(rows, bool) or not isinstance(rows, int) or rows < 1:
        return None, "rows must be a positive integer for a local snapshot"

    if data_path.suffix.lower() != ".csv":
        return None, "only CSV snapshots can be repaired"
    try:
        with data_path.open("r", encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            header = next(reader, None)
            if not header or any(not str(column).strip() for column in header):
                return None, "CSV header is empty or contains blank column names"
            normalised = [normalise_column(column) for column in header]
            if len(normalised) != len(set(normalised)):
                return None, "CSV header contains duplicate columns after normalisation"
            actual_rows = 0
            for row in reader:
                actual_rows += 1
                if len(row) != len(header):
                    return None, "CSV contains rows with a field count different from its header"
    except (OSError, UnicodeError, csv.Error) as exc:
        return None, f"CSV structure cannot be read ({exc})"
    if actual_rows != rows:
        return None, f"row count mismatch (manifest={rows}, file={actual_rows})"
    return [str(column) for column in header], None


def repair_manifest(manifest_path: Path, root: Path, apply: bool = False) -> tuple[bool, str]:
    columns, error = inspect_manifest(manifest_path, root)
    if error:
        return False, error
    assert columns is not None
    if not apply:
        return True, f"would add {len(columns)} column name(s)"
    item = json.loads(manifest_path.read_text(encoding="utf-8"))
    item["columns"] = columns
    payload = json.dumps(item, indent=2, ensure_ascii=False) + "\n"
    fd, temporary_name = tempfile.mkstemp(prefix=f".{manifest_path.name}.", suffix=".tmp", dir=manifest_path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary_name, manifest_path)
    except Exception:
        try:
            os.unlink(temporary_name)
        except FileNotFoundError:
            pass
        raise
    return True, f"added {len(columns)} column name(s)"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/external"),
                        help="Local external-data directory (default: data/external)")
    parser.add_argument("--apply", action="store_true",
                        help="Write validated missing columns; default is dry-run")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        print(f"[ERROR] Audit root is not a directory: {root}")
        return 1
    manifests = sorted(root.rglob("*.manifest.json"))
    if not manifests:
        print("No intake manifests found.")
        return 1
    repaired = 0
    failures = 0
    mode = "APPLY" if args.apply else "DRY-RUN"
    print(f"Manifest column repair ({mode}); found {len(manifests)} manifest(s).")
    for path in manifests:
        ok, message = repair_manifest(path, root, apply=args.apply)
        if ok:
            repaired += 1
            print(f"[{'UPDATED' if args.apply else 'READY'}] {path}: {message}")
        elif message == "columns already exist; refusing to overwrite":
            print(f"[SKIP] {path}: {message}")
        else:
            failures += 1
            print(f"[ERROR] {path}: {message}")
    print(f"Summary: {repaired} eligible manifest(s), {failures} error(s).")
    if not args.apply:
        print("Dry-run made no changes. Re-run with --apply to write validated metadata.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
