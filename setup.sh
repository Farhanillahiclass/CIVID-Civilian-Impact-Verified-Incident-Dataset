#!/usr/bin/env bash
set -euo pipefail

echo "== CIVID aggregate research setup =="

if ! command -v python >/dev/null 2>&1; then
  echo "[error] Python 3.12 or newer is required." >&2
  exit 1
fi

python - <<'PY'
import sys
if sys.version_info < (3, 12):
    raise SystemExit("[error] Python 3.12 or newer is required.")
print(f"[ok] Python {sys.version.split()[0]}")
PY

python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
mkdir -p data/external

echo "[ok] Core dependencies installed."
echo "[next] Run: python -m unittest discover -s tests -v"
echo "[info] Optional source adapters: python -m pip install -r requirements-data-intake.txt"
echo "[info] Third-party snapshots must remain local under data/external/."
