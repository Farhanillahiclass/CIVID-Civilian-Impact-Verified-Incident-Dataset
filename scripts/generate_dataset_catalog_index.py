#!/usr/bin/env python3
"""Generate the domain-organized catalogue index from the canonical registry."""

from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY_PATH = ROOT / "data" / "reference" / "global_dataset_registry.json"
OUTPUT_PATH = ROOT / "docs" / "DATASET_CATALOG_INDEX.md"


def slugify_domain(domain: str) -> str:
    """Create a stable GitHub Markdown anchor for a registry domain."""
    slug = re.sub(r"[^a-z0-9]+", "-", domain.lower().replace("_", "-")).strip("-")
    if not slug:
        raise ValueError(f"Domain cannot produce a Markdown anchor: {domain!r}")
    return slug


def _cell(value: object) -> str:
    """Escape a registry value for a Markdown table cell."""
    return str(value if value is not None else "Not specified").replace("|", "\\|").replace("\n", " ")


def render_catalog_index(registry: dict) -> str:
    """Render every registry record once, grouped by research domain."""
    datasets = registry.get("datasets")
    if not isinstance(datasets, list) or not datasets:
        raise ValueError("Registry must contain a non-empty datasets list.")

    groups: dict[str, list[dict]] = defaultdict(list)
    for item in datasets:
        if not isinstance(item, dict):
            raise ValueError("Every registry dataset entry must be an object.")
        domain = item.get("domain")
        if not isinstance(domain, str) or not domain.strip():
            raise ValueError(f"Dataset {item.get('id')!r} has no valid domain.")
        groups[domain].append(item)

    sdg_count = sum(
        1 for item in datasets
        if item.get("catalogue_group") == "UN Global SDG Indicator Database"
    )
    other_count = len(datasets) - sdg_count
    ordered_domains = sorted(groups, key=lambda value: (value.casefold(), value))
    slugs = [slugify_domain(domain) for domain in ordered_domains]
    if len(slugs) != len(set(slugs)):
        raise ValueError("Two research domains produce the same Markdown anchor.")

    lines = [
        "# CIVID dataset and source catalogue index",
        "",
        f"**Registry version:** {registry.get('registry_version', 'unspecified')}  ",
        f"**Registry review date:** {registry.get('reviewed_on', 'unspecified')}  ",
        f"**Catalogue records:** {len(datasets)}  ",
        f"**Research domains:** {len(groups)}  ",
        f"**UN SDG indicator-family leads:** {sdg_count}  ",
        f"**Other source records:** {other_count}",
        "",
        "> **Important:** These are catalogue records and discovery leads, not downloaded datasets. The UN SDG entries are indicator-family leads pointing to one official database; they are not independent publishers or downloaded files. Every entry requires series-level coverage, definition, licence, provenance and overlap review before intake. No entry is automatically verified or approved for publication.",
        "",
        "This index is generated from [the canonical registry](../data/reference/global_dataset_registry.json). The registry remains the source of truth; edit registry metadata there, then regenerate this index and the [source-coverage dashboard](../output/source_coverage.html).",
        "",
        "## Browse by research domain",
        "",
    ]
    for domain in ordered_domains:
        display = domain.replace("_", " ")
        lines.append(f"- [{_cell(display)}](#{slugify_domain(domain)}) — {len(groups[domain])} records")

    for domain in ordered_domains:
        display = domain.replace("_", " ").title()
        lines.extend([
            "",
            f"## {display}",
            "",
            "| Catalogue record | Publisher | Unit | Discovery status |",
            "|---|---|---|---|",
        ])
        items = sorted(
            groups[domain],
            key=lambda item: (
                str(item.get("title", item.get("id", ""))).casefold(),
                str(item.get("id", "")),
            ),
        )
        for item in items:
            title = _cell(item.get("title", item.get("id", "Untitled")))
            publisher = _cell(item.get("publisher", "Not specified"))
            unit = _cell(str(item.get("unit", "Not specified")).replace("_", " "))
            status = _cell(str(item.get("status", "unspecified")).replace("_", " "))
            lines.append(f"| {title} | {publisher} | {unit} | {status} |")

    return "\n".join(lines) + "\n"


def main() -> int:
    registry = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    rendered = render_catalog_index(registry)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(rendered, encoding="utf-8", newline="\n")
    print(
        f"Generated {len(registry['datasets'])} catalogue records across "
        f"{len({item['domain'] for item in registry['datasets']})} domains: {OUTPUT_PATH}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
