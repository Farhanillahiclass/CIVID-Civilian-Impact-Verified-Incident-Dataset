#!/usr/bin/env python3
"""Acquire selected World Bank country/economy-year indicators locally.

Third-party snapshots and manifests are written under data/external/ (Git-ignored).
Only country/economy rows are retained; World Bank regional and income aggregates
are excluded. This script does not verify the meaning or quality of source values.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "external" / "world_bank_wdi"
API = "https://api.worldbank.org/v2/country/all/indicator/{indicator}"
INDICATORS = {
    "SP.POP.TOTL": ("total_population", "persons", "Population, total"),
    "SP.DYN.LE00.IN": ("life_expectancy_at_birth", "years", "Life expectancy at birth, total"),
    "SH.DYN.MORT": ("under_five_mortality", "deaths_per_1000_live_births", "Mortality rate, under-5"),
    "SM.POP.FDIP": ("forcibly_displaced_people", "persons", "Forcibly displaced people"),
}


def fetch_page(url: str) -> list:
    request = Request(url, headers={"User-Agent": "CIVID-research/1.0"})
    with urlopen(request, timeout=60) as response:
        payload = json.loads(response.read().decode("utf-8"))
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
    for index, row in enumerate(payload[1], start=1):
        if not isinstance(row, dict):
            raise ValueError(f"Unexpected World Bank API response: data row {index} is not an object.")
    return payload


def fetch_indicator(indicator: str, start_year: int, end_year: int) -> list[dict]:
    if indicator not in INDICATORS:
        raise ValueError(f"Unsupported indicator: {indicator}")
    params = urlencode({"format": "json", "date": f"{start_year}:{end_year}", "per_page": 20000, "page": 1})
    first = fetch_page(f"{API.format(indicator=indicator)}?{params}")
    metadata = first[0]
    if not isinstance(metadata, dict):
        raise ValueError("Unexpected World Bank API response: pagination metadata is not an object.")
    rows = list(first[1])
    pages = metadata.get("pages", 1)
    if isinstance(pages, bool) or not isinstance(pages, int) or pages < 1:
        raise ValueError("Unexpected World Bank API response: page count must be a positive integer.")
    for page in range(2, pages + 1):
        page_params = urlencode({"format": "json", "date": f"{start_year}:{end_year}", "per_page": 20000, "page": page})
        result = fetch_page(f"{API.format(indicator=indicator)}?{page_params}")
        rows.extend(result[1])

    output = []
    for index, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ValueError(f"Unexpected World Bank API response: data row {index} is not an object.")
        country = row.get("country") or {}
        if not isinstance(country, dict):
            raise ValueError(f"Unexpected World Bank API response: country metadata in row {index} is not an object.")
        region = country.get("region") or {}
        if not isinstance(region, dict):
            raise ValueError(f"Unexpected World Bank API response: region metadata in row {index} is not an object.")
        indicator_info = row.get("indicator") or {}
        if not isinstance(indicator_info, dict):
            raise ValueError(f"Unexpected World Bank API response: indicator metadata in row {index} is not an object.")
        code = str(row.get("countryiso3code") or "").upper()
        year = row.get("date")
        # World Bank uses region.id == "NA" for aggregate groups such as income bands.
        if region.get("id") == "NA" or not re.fullmatch(r"[A-Z]{3}", code):
            continue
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

    slug, unit, title = INDICATORS[indicator]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / f"{slug}.csv"
    fields = ["country_name", "country_iso3", "year", "indicator_code", "indicator_name", "value", "unit"]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = {
        "source_id": f"world_bank_{slug}",
        "publisher": "World Bank",
        "dataset": "World Development Indicators",
        "indicator_code": indicator,
        "indicator_name": title,
        "unit": unit,
        "source_url": API.format(indicator=indicator),
        "requested_year_range": f"{start_year}-{end_year}",
        "observed_year_range": [min((r["year"] for r in rows), default=None), max((r["year"] for r in rows), default=None)],
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "rows": len(rows),
        "columns": fields,
        "file": path.name,
        "sha256": digest,
        "status": "local_snapshot_pending_human_review",
        "limitations": [
            "World Bank country/economy coverage varies by indicator and year.",
            "Regional and income-group aggregate rows are excluded; country and economy definitions still require review.",
            "Missing values are preserved as blank values and are not zero.",
            "This snapshot is not independently verified and must not be combined with overlapping source estimates.",
        ],
    }
    path.with_suffix(".manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start-year", type=int, default=1900)
    parser.add_argument("--end-year", type=int, default=2026)
    parser.add_argument("--indicator", choices=["all", *INDICATORS], default="all")
    args = parser.parse_args()
    if args.start_year > args.end_year:
        parser.error("--start-year must not be later than --end-year")
    selected = list(INDICATORS) if args.indicator == "all" else [args.indicator]
    failures = []
    for indicator in selected:
        try:
            rows = fetch_indicator(indicator, args.start_year, args.end_year)
            path = write_snapshot(indicator, rows, args.start_year, args.end_year)
            print(f"Saved {indicator}: {len(rows):,} country/economy-year rows -> {path}")
        except Exception as exc:
            failures.append((indicator, str(exc)))
            print(f"FAILED {indicator}: {exc}")
    print("All snapshots remain pending human review; no files are committed.")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
