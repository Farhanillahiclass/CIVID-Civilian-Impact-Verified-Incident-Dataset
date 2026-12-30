#!/usr/bin/env python3
"""Audit source-catalogue metadata without downloading or approving datasets."""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from urllib.parse import urlparse

REQUIRED_FIELDS = (
    "id", "domain", "publisher", "platform", "intake_scope", "title",
    "coverage", "unit", "licence", "url", "status",
)
LICENCE_REVIEW_MARKERS = ("review", "verify", "check", "terms", "unknown", "unspecified")
SDG_GROUP = "UN Global SDG Indicator Database"


def audit_registry(registry: dict) -> dict:
    """Return a deterministic catalogue-readiness summary and validation errors."""
    if not isinstance(registry, dict) or not isinstance(registry.get("datasets"), list):
        raise ValueError("Registry must be an object containing a datasets list.")
    datasets = registry["datasets"]
    if not datasets:
        raise ValueError("Registry datasets list must not be empty.")

    errors: list[str] = []
    ids: list[str] = []
    domains: Counter[str] = Counter()
    statuses: Counter[str] = Counter()
    platforms: Counter[str] = Counter()
    url_ids: dict[str, list[str]] = defaultdict(list)
    sdg_records = 0
    licence_review_required = 0
    adapter_status_records = 0
    positive_claims = 0
    licence_review_records: list[dict[str, str]] = []
    licence_no_marker_records: list[dict[str, str]] = []

    for index, item in enumerate(datasets):
        if not isinstance(item, dict):
            errors.append(f"datasets[{index}] must be an object")
            continue
        record_id = item.get("id")
        label = record_id if isinstance(record_id, str) and record_id else f"datasets[{index}]"
        missing = [
            field for field in REQUIRED_FIELDS
            if not isinstance(item.get(field), str) or not item[field].strip()
        ]
        if missing:
            errors.append(f"{label}: missing required fields: {', '.join(missing)}")
        if isinstance(record_id, str) and record_id:
            ids.append(record_id)
        domain = str(item.get("domain", "unspecified"))
        status = str(item.get("status", "unspecified"))
        platform = str(item.get("platform", "unspecified"))
        domains[domain] += 1
        statuses[status] += 1
        platforms[platform] += 1

        url = item.get("url")
        if isinstance(url, str):
            try:
                parsed = urlparse(url)
                if parsed.scheme not in {"http", "https"} or not parsed.hostname:
                    errors.append(f"{label}: URL must be absolute HTTP(S)")
                else:
                    url_ids[url].append(label)
            except ValueError:
                errors.append(f"{label}: URL must be absolute HTTP(S)")

        licence_text = str(item.get("licence", ""))
        licence = licence_text.lower()
        licence_detail = {
            "dataset_id": label,
            "title": str(item.get("title", "")),
            "publisher": str(item.get("publisher", "")),
            "url": str(item.get("url", "")),
            "licence": licence_text,
        }
        if any(marker in licence for marker in LICENCE_REVIEW_MARKERS):
            licence_review_required += 1
            licence_review_records.append(licence_detail)
        else:
            licence_no_marker_records.append(licence_detail)
        if "adapter_available" in status or "intake_script_added" in status:
            adapter_status_records += 1
        if any(token in status.lower() for token in ("approved_for", "verified", "downloaded", "published")):
            positive_claims += 1
        if item.get("catalogue_group") == SDG_GROUP:
            sdg_records += 1

    duplicate_ids = sorted(record_id for record_id, count in Counter(ids).items() if count > 1)
    for duplicate in duplicate_ids:
        errors.append(f"duplicate catalogue ID: {duplicate}")

    aliases: list[str] = []
    for item in datasets:
        if not isinstance(item, dict):
            continue
        raw_aliases = item.get("alias_ids", [])
        if not isinstance(raw_aliases, list):
            errors.append(f"{item.get('id', 'unknown')}: alias_ids must be a list")
            continue
        for alias in raw_aliases:
            if not isinstance(alias, str) or not alias.strip():
                errors.append(f"{item.get('id', 'unknown')}: alias_ids must contain non-empty strings")
            else:
                aliases.append(alias)
    alias_collisions = sorted(
        alias for alias, count in Counter(aliases).items()
        if count > 1 or alias in set(ids)
    )
    for alias in alias_collisions:
        errors.append(f"alias ID collides or repeats: {alias}")

    duplicate_url_groups = [
        {"url": url, "record_ids": sorted(record_ids), "count": len(record_ids)}
        for url, record_ids in sorted(url_ids.items())
        if len(record_ids) > 1
    ]

    return {
        "registry_version": registry.get("registry_version", "unspecified"),
        "catalogue_records": len(datasets),
        "research_domains": len(domains),
        "sdg_indicator_family_leads": sdg_records,
        "other_source_records": len(datasets) - sdg_records,
        "licence_descriptions_flagged_for_review": licence_review_required,
        "licence_descriptions_without_review_markers": len(datasets) - licence_review_required,
        "licence_review_records": sorted(licence_review_records, key=lambda item: item["dataset_id"]),
        "licence_no_marker_records_still_requiring_human_check": sorted(
            licence_no_marker_records, key=lambda item: item["dataset_id"]
        ),
        "records_with_adapter_or_intake_script_status": adapter_status_records,
        "records_claiming_download_verification_or_approval_in_status": positive_claims,
        "unique_source_urls": len(url_ids),
        "duplicate_url_groups": duplicate_url_groups,
        "domain_counts": dict(sorted(domains.items())),
        "status_counts": dict(sorted(statuses.items())),
        "platform_counts": dict(sorted(platforms.items())),
        "duplicate_ids": duplicate_ids,
        "alias_collisions": alias_collisions,
        "validation_errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--registry",
        default="data/reference/global_dataset_registry.json",
        help="Path to the canonical JSON source registry.",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="Return a non-zero exit code when structural validation errors are found.",
    )
    args = parser.parse_args()
    try:
        with open(args.registry, encoding="utf-8") as stream:
            registry = json.load(stream)
        report = audit_registry(registry)
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        print(f"[ERROR] Registry audit failed: {exc}", file=sys.stderr)
        return 2

    print(json.dumps(report, indent=2, ensure_ascii=False))
    if args.strict and report["validation_errors"]:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
