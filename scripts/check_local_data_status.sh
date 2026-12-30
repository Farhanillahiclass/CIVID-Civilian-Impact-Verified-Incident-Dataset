#!/usr/bin/env bash
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel 2>/dev/null)" || {
  echo "ERROR: Run this script from inside the CIVID Git repository."
  exit 1
}
cd "$ROOT"

echo "=== CIVID LOCAL REPOSITORY ==="
printf "Root: %s\n" "$ROOT"
printf "Branch: "
git branch --show-current
printf "Latest commit: "
git log -1 --oneline
echo
echo "=== GIT WORKTREE ==="
if [[ -z "$(git status --short)" ]]; then
  echo "Clean worktree"
else
  git status --short
fi

echo
echo "=== EXTERNAL DATA DIRECTORY ==="
if [[ ! -d data/external ]]; then
  echo "No data/external directory found."
  echo "The intake files may not be downloaded yet, or this checkout is older."
  exit 0
fi

mapfile -d '' data_files < <(
  find data/external -type f \
    \( -iname '*.csv' -o -iname '*.parquet' -o -iname '*.xlsx' -o -iname '*.xls' -o -iname '*.json' \) \
    -print0 | sort -z
)

if [[ ${#data_files[@]} -eq 0 ]]; then
  echo "No downloaded dataset or manifest files found."
else
  printf "Found %s data/manifest files:\n" "${#data_files[@]}"
  for file in "${data_files[@]}"; do
    du -h "$file"
    printf "  %s\n" "$file"
  done
fi

echo
echo "=== INTAKE MANIFEST SUMMARY ==="
python - <<'PY'
import json
from pathlib import Path

root = Path("data/external")
manifests = sorted(root.rglob("*.manifest.json")) if root.exists() else []
if not manifests:
    print("No intake manifests found. No source has a recorded local acquisition.")
else:
    for path in manifests:
        try:
            item = json.loads(path.read_text(encoding="utf-8"))
            print(
                f"- {item.get('source_id', 'unknown')}: "
                f"rows={item.get('rows', 'unknown')}, "
                f"status={item.get('status', 'unknown')}, "
                f"sha256={item.get('sha256', 'missing')}"
            )
            print(f"  file={path.parent / item.get('file', '')}")
        except Exception as exc:
            print(f"- INVALID MANIFEST {path}: {exc}")
PY

echo
echo "=== GIT IGNORE CHECK ==="
if git check-ignore -q data/external/__ignore_check__.tmp 2>/dev/null; then
  echo "External data directory ignore rule is active."
else
  echo "Review .gitignore: external data directory may not be ignored."
fi
