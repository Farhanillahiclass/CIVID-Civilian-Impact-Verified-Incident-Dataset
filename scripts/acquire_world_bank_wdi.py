#!/usr/bin/env python3
"""Acquire selected World Bank national country-year indicators locally.

Third-party snapshots and manifests are written under data/external/ (Git-ignored).
Only ISO3 country/territory rows are retained; World Bank regional and income aggregates
are excluded. This script does not verify the meaning or quality of source values.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import os
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

try:
    from .country_codes import is_valid_country_iso3
except ImportError:  # Direct execution: python scripts/<module>.py
    from country_codes import is_valid_country_iso3

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "external" / "world_bank_wdi"
API = "https://api.worldbank.org/v2/country/all/indicator/{indicator}"
INDICATORS = {
    "SP.POP.TOTL": ("total_population", "persons", "Population, total"),
    "SP.DYN.LE00.IN": ("life_expectancy_at_birth", "years", "Life expectancy at birth, total"),
    "SH.DYN.MORT": ("under_five_mortality", "deaths_per_1000_live_births", "Mortality rate, under-5"),
    "SM.POP.FDIP": ("forcibly_displaced_people", "persons", "Forcibly displaced people"),
}
LOGGER = logging.getLogger("civid.world_bank")
MAX_FETCH_ATTEMPTS = 3
MAX_RESPONSE_BYTES = 16 * 1024 * 1024
# 20 pages at 20,000 rows/page is a generous ceiling for country-year series.
MAX_API_PAGES = 20
MAX_API_ROWS = 400_000
RETRYABLE_HTTP_STATUSES = {408, 425, 429, 500, 502, 503, 504}


def fetch_url_bytes(url: str, *, timeout: int = 60, attempts: int = MAX_FETCH_ATTEMPTS) -> bytes:
    """Fetch an HTTPS API response with bounded retries for transient failures."""
    if not isinstance(url, str) or not url.startswith("https://"):
        raise ValueError("World Bank API requests require an absolute HTTPS URL.")
    if isinstance(attempts, bool) or not isinstance(attempts, int) or attempts < 1:
        raise ValueError("attempts must be a positive integer.")
    request = Request(url, headers={"User-Agent": "CIVID-research/1.0"})
    last_error: Exception | None = None
    for attempt in range(attempts):
        try:
            with urlopen(request, timeout=timeout) as response:
                final_url = response.geturl() if hasattr(response, "geturl") else url
                if not isinstance(final_url, str) or not final_url.startswith("https://"):
                    raise ValueError("World Bank API redirected to a non-HTTPS URL; refusing the response.")
                payload = response.read(MAX_RESPONSE_BYTES + 1)
            if not payload:
                raise ValueError("World Bank API returned an empty response.")
            if len(payload) > MAX_RESPONSE_BYTES:
                raise ValueError("World Bank API response exceeds the configured 16 MiB safety limit.")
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
                "Transient World Bank API failure; retry %s/%s in %.1f seconds.",
                attempt + 1, attempts, delay,
            )
            time.sleep(delay)
    raise RuntimeError(f"World Bank API request failed after {attempts} attempts: {url}") from last_error


def fetch_page(url: str) -> list:
    payload = json.loads(fetch_url_bytes(url).decode("utf-8"))
    if isinstance(payload, list) and len(payload) == 1 and isinstance(payload[0], dict):
        messages = payload[0].get("message")
        if messages:
            details = "; ".join(
                str(item.get("value") or item.get("key") or item)
                if isinstance(item, dict) else str(item)
                for item in messages
            )
            raise ValueError(f"World Bank API error: {details}")
    if not isinstance(payload, list) or len(payload) < 2:
        raise ValueError(
            f"Unexpected World Bank API response shape: {type(payload).__name__}"
        )
    if not isinstance(payload[0], dict):
        raise ValueError("Unexpected World Bank API response: pagination metadata is not an object.")
    if payload[1] is None:
        # The API can return a valid empty result set as [metadata, null].
        return [payload[0], []]
    if not isinstance(payload[1], list):
        raise ValueError("Unexpected World Bank API response: data page is not a list.")
    for row_index, row in enumerate(payload[1], start=1):
        if not isinstance(row, dict):
            raise ValueError(f"Unexpected World Bank API response: data row {row_index} is not an object.")
    return payload


def fetch_indicator(indicator: str, start_year: int, end_year: int) -> list[dict]:
    if indicator not in INDICATORS:
        raise ValueError(f"Unsupported indicator: {indicator}")
    params = urlencode({"format": "json", "date": f"{start_year}:{end_year}", "per_page": 20000, "page": 1})
    first = fetch_page(f"{API.format(indicator=indicator)}?{params}")
    metadata = first[0]
    rows = list(first[1])
    pages = metadata.get("pages", 1)
    if isinstance(pages, bool) or not isinstance(pages, int) or pages < 1:
        raise ValueError("Unexpected World Bank API response: page count must be a positive integer.")
    if pages > MAX_API_PAGES:
        raise ValueError(
            f"World Bank API page count {pages} exceeds the configured {MAX_API_PAGES}-page safety limit."
        )
    if len(rows) > MAX_API_ROWS:
        raise ValueError("World Bank API result exceeds the configured row safety limit.")
    for page in range(2, pages + 1):
        page_params = urlencode({"format": "json", "date": f"{start_year}:{end_year}", "per_page": 20000, "page": page})
        result = fetch_page(f"{API.format(indicator=indicator)}?{page_params}")
        rows.extend(result[1])
        if len(rows) > MAX_API_ROWS:
            raise ValueError("World Bank API result exceeds the configured row safety limit.")

    output = []
    for row_index, row in enumerate(rows, start=1):
        country = row.get("country") or {}
        if not isinstance(country, dict):
            raise ValueError(f"Unexpected World Bank API response: country metadata in row {row_index} is not an object.")
        region = country.get("region") or {}
        if not isinstance(region, dict):
            raise ValueError(f"Unexpected World Bank API response: region metadata in row {row_index} is not an object.")
        indicator_info = row.get("indicator") or {}
        if not isinstance(indicator_info, dict):
            raise ValueError(f"Unexpected World Bank API response: indicator metadata in row {row_index} is not an object.")
        code = str(row.get("countryiso3code") or "").upper()
        year = row.get("date")
        # World Bank uses region.id == "NA" for aggregate groups such as income bands.
        if region.get("id") == "NA":
            continue
        if not is_valid_country_iso3(code):
            raise ValueError(
                f"Unexpected non-ISO-3166 alpha-3 country code in World Bank row {row_index}: {code!r}"
            )
        if not str(year).isdigit() or not (start_year <= int(year) <= end_year):
            continue
        output.append({
            "country_name": country.get("value") or "",
            "country_iso3": code,
            "year": int(year),
            "indicator_code": indicator,
            "indicator_name": indicator_info.get("value") or INDICATORS[indicator][2],
            "value": row.get("value"),
            "unit": INDICATORS[indicator][1],
        })
    output.sort(key=lambda item: (item["country_iso3"], item["year"]))
    return output


def write_snapshot(indicator: str, rows: list[dict], start_year: int, end_year: int) -> Path:
    import csv

    if indicator not in INDICATORS:
        raise ValueError(f"Unsupported indicator: {indicator}")
    if not rows:
        raise ValueError("No country-year observations were returned; no snapshot was written.")
    slug, unit, title = INDICATORS[indicator]
    fields = ["country_name", "country_iso3", "year", "indicator_code", "indicator_name", "value", "unit"]
    seen = set()
    for line, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ValueError(f"Snapshot row {line} must be an object.")
        country = str(row.get("country_name") or "").strip()
        code = str(row.get("country_iso3") or "").strip()
        year = row.get("year")
        if not country or not is_valid_country_iso3(code):
            raise ValueError(f"Snapshot row {line} has invalid ISO 3166 country metadata.")
        if isinstance(year, bool) or not isinstance(year, int) or not start_year <= year <= end_year:
            raise ValueError(f"Snapshot row {line} has an invalid year.")
        if row.get("indicator_code") != indicator:
            raise ValueError(f"Snapshot row {line} has a mismatched indicator code.")
        if not str(row.get("indicator_name") or "").strip() or row.get("unit") != unit:
            raise ValueError(f"Snapshot row {line} has invalid indicator metadata or unit.")
        value = row.get("value")
        if value not in (None, ""):
            try:
                number = float(value)
            except (TypeError, ValueError) as exc:
                raise ValueError(f"Snapshot row {line} has a non-numeric value.") from exc
            if not math.isfinite(number) or number < 0:
                raise ValueError(f"Snapshot row {line} has an invalid numeric value.")
        key = (code, year, indicator)
        if key in seen:
            raise ValueError("Duplicate country/year/indicator observations are not allowed.")
        seen.add(key)

    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / f"{slug}.csv"
    manifest_path = path.with_suffix(".manifest.json")
    if path.exists() or manifest_path.exists():
        raise FileExistsError(f"Refusing to overwrite existing World Bank snapshot: {slug}.")

    csv_fd, csv_name = tempfile.mkstemp(prefix=f".{slug}-", suffix=".csv.tmp", dir=OUTPUT)
    manifest_fd, manifest_name = tempfile.mkstemp(prefix=f".{slug}-", suffix=".json.tmp", dir=OUTPUT)
    csv_temp, manifest_temp = Path(csv_name), Path(manifest_name)
    csv_created = False
    sidecar_created = False
    try:
        with os.fdopen(csv_fd, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)
            handle.flush()
            os.fsync(handle.fileno())
        digest = hashlib.sha256(csv_temp.read_bytes()).hexdigest()
        manifest = {
            "source_id": f"world_bank_{slug}",
            "publisher": "World Bank",
            "dataset": "World Development Indicators",
            "indicator_code": indicator,
            "indicator_name": title,
            "unit": unit,
            "source_url": API.format(indicator=indicator),
            "requested_year_range": f"{start_year}-{end_year}",
            "observed_year_range": [
                min(r["year"] for r in rows),
                max(r["year"] for r in rows),
            ],
            "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
            "rows": len(rows),
            "columns": fields,
            "file": path.name,
            "sha256": digest,
            "status": "local_snapshot_pending_human_review",
            "limitations": [
                "World Bank country/territory coverage varies by indicator and year.",
                "Regional and income-group aggregate rows are excluded; country and territory definitions still require review.",
                "Missing values are preserved as blank values and are not zero.",
                "This snapshot is not independently verified and must not be combined with overlapping source estimates.",
            ],
        }
        with os.fdopen(manifest_fd, "w", encoding="utf-8", newline="") as handle:
            handle.write(json.dumps(manifest, indent=2) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.link(csv_temp, path)
        csv_created = True
        os.link(manifest_temp, manifest_path)
        sidecar_created = True
    except Exception:
        if sidecar_created:
            manifest_path.unlink(missing_ok=True)
        if csv_created:
            path.unlink(missing_ok=True)
        raise
    finally:
        csv_temp.unlink(missing_ok=True)
        manifest_temp.unlink(missing_ok=True)
    return path

def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-year", type=int, default=1900)
    parser.add_argument("--end-year", type=int, default=2026)
    parser.add_argument("--indicator", choices=list(INDICATORS), required=True)
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Perform the network download. Without this flag, show a dry-run only.",
    )
    args = parser.parse_args()
    if args.start_year > args.end_year:
        parser.error("--start-year must not be later than --end-year")
    if not args.execute:
        slug, unit, title = INDICATORS[args.indicator]
        print("DRY RUN — no network request or local file write was performed.")
        print(f"Indicator: {args.indicator} — {title}")
        print(f"Unit: {unit}")
        print(f"Requested period: {args.start_year}-{args.end_year}")
        print(f"Source: {API.format(indicator=args.indicator)}")
        print("Review source metadata and terms, then repeat with --execute to download.")
        return 0
    selected = [args.indicator]
    failures = []
    for indicator in selected:
        try:
            rows = fetch_indicator(indicator, args.start_year, args.end_year)
            path = write_snapshot(indicator, rows, args.start_year, args.end_year)
            LOGGER.info("Saved %s: %s country-year rows -> %s", indicator, len(rows), path)
        except Exception as exc:
            failures.append((indicator, str(exc)))
            LOGGER.exception("World Bank intake failed for %s: %s", indicator, exc)
    LOGGER.info("All snapshots remain pending human review; no files are committed.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
