#!/usr/bin/env python3
"""Audit local intake manifests without publishing or interpreting dataset values."""
from __future__ import annotations
import argparse, csv, hashlib, json, re, sys
from pathlib import Path

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def normalise_column(value: object) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")

def audit_manifest(manifest_path: Path, root: Path) -> list[str]:
    errors: list[str] = []
    root = root.resolve()
    manifest_path = manifest_path.resolve()
    try:
        manifest_path.relative_to(root)
    except ValueError:
        return [f"{manifest_path}: manifest is outside the audit root"]
    try:
        item = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        return [f"{manifest_path}: cannot read valid JSON ({exc})"]
    if not isinstance(item, dict):
        return [f"{manifest_path}: manifest root must be a JSON object"]
    required = ("file", "sha256", "rows", "columns", "status")
    missing = [key for key in required if key not in item]
    if missing:
        return [f"{manifest_path}: missing required fields: {', '.join(missing)}"]
    relative_file = Path(str(item["file"]))
    if relative_file.is_absolute():
        return [f"{manifest_path}: manifest file path must be relative"]
    data_path = (manifest_path.parent / relative_file).resolve()
    try:
        data_path.relative_to(root)
    except ValueError:
        return [f"{manifest_path}: referenced file escapes the audit root"]
    if not data_path.is_file():
        return [f"{manifest_path}: referenced file does not exist: {relative_file}"]
    expected_hash = str(item["sha256"]).lower()
    if not re.fullmatch(r"[0-9a-f]{64}", expected_hash):
        errors.append(f"{manifest_path}: sha256 must contain 64 hexadecimal characters")
    elif sha256_file(data_path) != expected_hash:
        errors.append(f"{manifest_path}: SHA-256 mismatch for {relative_file}")
    if not isinstance(item["rows"], int) or isinstance(item["rows"], bool) or item["rows"] < 0:
        errors.append(f"{manifest_path}: rows must be a non-negative integer")
    if not isinstance(item["columns"], list) or not all(isinstance(c, str) for c in item["columns"]):
        errors.append(f"{manifest_path}: columns must be a list of strings")
    if data_path.suffix.lower() == ".csv" and isinstance(item["columns"], list):
        try:
            with data_path.open("r", encoding="utf-8-sig", newline="") as stream:
                reader = csv.reader(stream)
                header = next(reader, None)
                actual_rows = sum(1 for _ in reader)
            actual_columns = [normalise_column(value) for value in (header or [])]
            expected_columns = [normalise_column(value) for value in item["columns"]]
            if actual_columns != expected_columns:
                errors.append(f"{manifest_path}: CSV header does not match manifest columns")
            if isinstance(item["rows"], int) and not isinstance(item["rows"], bool):
                if actual_rows != item["rows"]:
                    errors.append(f"{manifest_path}: row count mismatch (manifest={item['rows']}, file={actual_rows})")
        except (OSError, UnicodeError, csv.Error) as exc:
            errors.append(f"{manifest_path}: CSV structure cannot be read ({exc})")
    return errors

def audit_root(root: Path) -> tuple[int, list[str]]:
    root = root.resolve()
    if not root.exists():
        return 0, [f"Audit root does not exist: {root}"]
    if not root.is_dir():
        return 0, [f"Audit root is not a directory: {root}"]
    manifests = sorted(root.rglob("*.manifest.json"))
    if not manifests:
        return 0, ["No intake manifests found; no local snapshots were audited."]
    errors: list[str] = []
    for manifest in manifests:
        errors.extend(audit_manifest(manifest, root))
    return len(manifests), errors

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("data/external"),
                        help="Local external-data directory (default: data/external)")
    args = parser.parse_args()
    count, errors = audit_root(args.root)
    print(f"Audited {count} intake manifest(s).")
    if errors:
        for error in errors:
            print(f"[ERROR] {error}")
        return 1
    print("[OK] Manifest files, checksums and available CSV structure match.")
    print("Reminder: integrity checks do not verify source accuracy, licence, definitions or suitability.")
    print("A pending human-review status remains pending; this tool never approves a dataset.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
