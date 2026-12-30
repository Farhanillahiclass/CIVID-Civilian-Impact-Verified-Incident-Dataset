#!/usr/bin/env python3
"""Build a safe, source-only coverage dashboard from the CIVID registry.

This dashboard describes source catalogue metadata. It does not display incident,
victim, personal, geospatial or event-level records and does not imply acquisition.
"""
from __future__ import annotations

import html
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "data" / "reference" / "global_dataset_registry.json"
OUTPUT = ROOT / "output" / "source_coverage.html"


def load_registry(path: Path = REGISTRY) -> dict:
    with path.open(encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data.get("datasets"), list):
        raise ValueError("Registry must contain a datasets list.")
    return data


def summarize_registry(registry: dict) -> dict:
    datasets = registry["datasets"]
    return {
        "total": len(datasets),
        "statuses": dict(sorted(Counter(x.get("status", "unspecified") for x in datasets).items())),
        "domains": dict(sorted(Counter(x.get("domain", "unspecified") for x in datasets).items())),
    }


def render_dashboard(registry: dict) -> str:
    datasets = registry["datasets"]
    summary = summarize_registry(registry)
    rows = []
    for item in sorted(datasets, key=lambda x: (x.get("domain", ""), x.get("title", ""))):
        title = html.escape(str(item.get("title", item.get("id", "Untitled"))))
        publisher = html.escape(str(item.get("publisher", "Not specified")))
        domain = html.escape(str(item.get("domain", "unspecified")).replace("_", " "))
        status = html.escape(str(item.get("status", "unspecified")).replace("_", " "))
        coverage = html.escape(str(item.get("coverage", "Not specified")))
        unit = html.escape(str(item.get("unit", "Not specified")))
        url = html.escape(str(item.get("url", "")), quote=True)
        link = f'<a href="{url}" rel="noopener noreferrer" target="_blank">Publisher source</a>' if url.startswith(("https://", "http://")) else "No public URL"
        rows.append(f"<tr><td><strong>{title}</strong><small>{publisher}</small></td><td>{domain}</td><td>{coverage}</td><td>{unit}</td><td><span class='status'>{status}</span></td><td>{link}</td></tr>")
    status_cards = "".join(f"<div class='card'><b>{html.escape(k.replace('_',' '))}</b><span>{v}</span></div>" for k, v in summary["statuses"].items())
    domain_cards = "".join(f"<li>{html.escape(k.replace('_',' '))}<b>{v}</b></li>" for k, v in summary["domains"].items())
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CIVID | Public Source Coverage</title>
<style>
:root{{--bg:#101827;--panel:#19263a;--ink:#edf4ff;--muted:#aab9ce;--line:#34445c;--accent:#65c7d8}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,Segoe UI,sans-serif}}
header,main{{max-width:1400px;margin:auto;padding:24px}}header{{padding-top:34px}}h1{{margin:0;font-size:clamp(26px,4vw,40px)}}.sub{{color:var(--muted);max-width:850px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:22px 0}}.card,.panel{{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px}}.card span{{display:block;font-size:30px;font-weight:700;color:var(--accent)}}
.grid{{display:grid;grid-template-columns:minmax(220px,1fr) 3fr;gap:16px}}ul{{padding-left:18px}}li{{padding:5px 0}}li b{{float:right;color:var(--accent)}}
input{{width:100%;padding:12px;border-radius:9px;border:1px solid var(--line);background:#0d1522;color:var(--ink);margin:8px 0 14px}}
.table-wrap{{overflow:auto}}table{{width:100%;border-collapse:collapse;min-width:900px}}th,td{{padding:11px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}}th{{color:var(--muted);font-size:12px;text-transform:uppercase}}small{{display:block;color:var(--muted)}}a{{color:var(--accent)}}.status{{font-size:12px;color:#f4d79b}}footer{{padding:24px;color:var(--muted);text-align:center}}
@media(max-width:800px){{.grid{{grid-template-columns:1fr}}header,main{{padding:16px}}}}
</style></head><body>
<header><h1>CIVID — Public Source Coverage</h1>
<p class="sub">Catalogue overview of {summary["total"]} source entries. These are source leads and metadata records, not {summary["total"]} downloaded or verified datasets. Every source requires its own licence, schema, coverage and provenance review.</p></header>
<main><section class="cards"><div class="card"><b>Catalogue entries</b><span>{summary["total"]}</span></div>{status_cards}</section>
<div class="grid"><aside class="panel"><h2>Domains</h2><ul>{domain_cards}</ul>
<h3>Governance</h3><p>Country-level aggregates only. Missing is not zero. Do not combine overlapping measures without documented reconciliation. Third-party files remain local and Git-ignored.</p></aside>
<section class="panel"><h2>Source register</h2><label for="filter">Filter sources</label><input id="filter" type="search" placeholder="Search publisher, country coverage, domain or status">
<div class="table-wrap"><table><thead><tr><th>Source / publisher</th><th>Domain</th><th>Coverage</th><th>Unit</th><th>Status</th><th>Link</th></tr></thead><tbody id="rows">{''.join(rows)}</tbody></table></div></section></div>
</main><footer>Generated from data/reference/global_dataset_registry.json · Catalogue status only · Human review required</footer>
<script>const filter=document.getElementById('filter');filter.addEventListener('input',()=>{{const q=filter.value.toLowerCase();document.querySelectorAll('#rows tr').forEach(r=>r.hidden=!r.innerText.toLowerCase().includes(q));}});</script>
</body></html>"""


def main() -> int:
    registry = load_registry()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(render_dashboard(registry), encoding="utf-8")
    summary = summarize_registry(registry)
    print(f"Generated {OUTPUT} with {summary['total']} catalogue entries.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
