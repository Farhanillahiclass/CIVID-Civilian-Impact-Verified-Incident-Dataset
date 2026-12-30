#!/usr/bin/env python3
"""Build a safe, source-only coverage dashboard from the CIVID registry."""
from __future__ import annotations
import html
import json
from collections import Counter
from pathlib import Path

LICENCE_REVIEW_MARKERS = ("review", "verify", "check", "terms", "unknown", "unspecified")

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "data" / "reference" / "global_dataset_registry.json"
OUTPUT = ROOT / "output" / "source_coverage.html"

def load_registry(path: Path = REGISTRY) -> dict:
    with path.open(encoding="utf-8") as stream:
        data = json.load(stream)
    if not isinstance(data, dict) or not isinstance(data.get("datasets"), list):
        raise ValueError("Registry must contain a datasets list.")
    if not all(isinstance(item, dict) for item in data["datasets"]):
        raise ValueError("Every registry dataset entry must be a JSON object.")
    validate_registry_scope(data)
    return data


def validate_registry_scope(registry: dict) -> None:
    """Fail closed if the public source catalogue contains non-national aggregates."""
    forbidden = ("event", "incident", "social_media", "pair", "origin_asylum",
                 "economy_indicator", "remote_sensing", "earthquake", "person")
    time_tokens = ("year", "period", "date", "day")
    for item in registry["datasets"]:
        unit = str(item.get("unit", "")).lower()
        if "country" not in unit or not any(token in unit for token in time_tokens):
            raise ValueError("Registry contains a non-national or non-period aggregate unit.")
        if any(token in unit for token in forbidden):
            raise ValueError("Registry contains a unit outside the public aggregate scope.")

def summarize_registry(registry: dict) -> dict:
    datasets = registry["datasets"]
    domains = Counter(str(x.get("domain", "unspecified")) for x in datasets)
    statuses = Counter(str(x.get("status", "unspecified")) for x in datasets)
    platforms = Counter(str(x.get("platform", "unspecified")).replace("_", " ") for x in datasets)
    aggregate_units = sum(
        "country" in str(x.get("unit", "")).lower()
        and not any(t in str(x.get("unit", "")).lower()
                    for t in ("event", "person", "social", "site", "route"))
        for x in datasets
    )
    official = sum("official" in str(x.get("platform", "")).lower() for x in datasets)
    licence_review_flagged = sum(
        any(marker in str(x.get("licence", "Not specified")).lower() for marker in LICENCE_REVIEW_MARKERS)
        for x in datasets
    )
    return {"total": len(datasets), "domains": dict(sorted(domains.items())),
            "statuses": dict(sorted(statuses.items())),
            "platforms": dict(sorted(platforms.items())),
            "aggregate_unit_candidates": aggregate_units,
            "official_platform_entries": official,
            "licence_review_flagged": licence_review_flagged}

def render_dashboard(registry: dict) -> str:
    datasets = registry["datasets"]
    summary = summarize_registry(registry)
    rows = []
    for item in sorted(datasets, key=lambda x: (
        str(x.get("domain", "")), str(x.get("title", x.get("id", ""))))):
        title_raw = str(item.get("title", item.get("id", "Untitled")))
        publisher_raw = str(item.get("publisher", "Not specified"))
        domain_raw = str(item.get("domain", "unspecified"))
        status_raw = str(item.get("status", "unspecified"))
        platform_raw = str(item.get("platform", "unspecified"))
        licence_raw = str(item.get("licence", "Not specified"))
        licence_review = ("review" if any(
            marker in licence_raw.lower() for marker in LICENCE_REVIEW_MARKERS
        ) else "no-marker")
        title = html.escape(title_raw)
        publisher = html.escape(publisher_raw)
        domain = html.escape(domain_raw.replace("_", " "))
        status = html.escape(status_raw.replace("_", " "))
        platform = html.escape(platform_raw.replace("_", " "))
        licence = html.escape(licence_raw)
        coverage = html.escape(str(item.get("coverage", "Not specified")))
        unit = html.escape(str(item.get("unit", "Not specified")))
        url_raw = str(item.get("url", ""))
        link = (f'<a href="{html.escape(url_raw, quote=True)}" rel="noopener noreferrer" target="_blank">Publisher source</a>'
                if url_raw.startswith(("https://", "http://")) else "No public URL")
        rows.append(
            f'<tr data-domain="{html.escape(domain_raw, quote=True)}" data-status="{html.escape(status_raw, quote=True)}" data-platform="{html.escape(platform_raw.replace("_", " "), quote=True)}" data-licence-review="{licence_review}">'
            f'<td><strong>{title}</strong><small>{publisher}</small></td><td>{domain}</td>'
            f'<td>{platform}</td><td>{coverage}</td><td>{unit}</td>'
            f'<td><span class="status">{status}</span></td><td><span class="licence-note">{licence}</span></td><td>{link}</td></tr>')
    domain_options = "".join(
        f'<option value="{html.escape(k, quote=True)}">{html.escape(k.replace("_", " "))} ({v})</option>'
        for k, v in summary["domains"].items())
    status_options = "".join(
        f'<option value="{html.escape(k, quote=True)}">{html.escape(k.replace("_", " "))} ({v})</option>'
        for k, v in summary["statuses"].items())
    platform_options = "".join(
        f'<option value="{html.escape(k, quote=True)}">{html.escape(k)} ({v})</option>'
        for k, v in summary["platforms"].items())
    domain_items = "".join(
        f'<li>{html.escape(k.replace("_", " "))}<b>{v}</b></li>'
        for k, v in summary["domains"].items())
    status_items = "".join(
        f'<li>{html.escape(k.replace("_", " "))}<b>{v}</b></li>'
        for k, v in summary["statuses"].items())
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="CIVID source catalogue coverage and review status dashboard.">
<title>CIVID | Source Coverage Dashboard</title>
<style>
:root{{--bg:#101827;--panel:#19263a;--ink:#edf4ff;--muted:#aab9ce;--line:#34445c;--accent:#65c7d8;--warn:#f4d79b}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,Segoe UI,sans-serif}}
header,main{{max-width:1480px;margin:auto;padding:24px}}header{{padding-top:34px}}h1{{margin:0;font-size:clamp(26px,4vw,40px)}}
.sub{{color:var(--muted);max-width:950px}}.workflow-figure{{margin:20px 0 4px;background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:10px}}.workflow-figure img{{display:block;width:100%;height:auto}}.workflow-figure figcaption{{color:var(--muted);font-size:13px;text-align:center;padding:6px}}.notice{{border-left:4px solid var(--warn);padding:12px 16px;background:#2b2a25;border-radius:8px;max-width:1100px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px;margin:22px 0}}
.card,.panel{{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px}}
.card span{{display:block;font-size:30px;font-weight:700;color:var(--accent)}}.card small{{color:var(--muted)}}
.grid{{display:grid;grid-template-columns:minmax(230px,1fr) 3fr;gap:16px}}
ul{{padding-left:18px}}li{{padding:5px 0}}li b{{float:right;color:var(--accent)}}
.controls{{display:grid;grid-template-columns:2fr 1fr 1fr 1fr auto;gap:10px;align-items:end;margin:12px 0}}
label{{display:block;color:var(--muted);font-size:13px}}input,select,button{{width:100%;padding:11px;border-radius:9px;border:1px solid var(--line);background:#0d1522;color:var(--ink);margin-top:5px}}
button{{cursor:pointer;background:#243b53}}button:hover{{border-color:var(--accent)}}
.table-wrap{{overflow:auto}}table{{width:100%;border-collapse:collapse;min-width:1080px}}
th,td{{padding:11px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}}
th{{color:var(--muted);font-size:12px;text-transform:uppercase}}small{{display:block;color:var(--muted)}}
a{{color:var(--accent)}}.status{{font-size:12px;color:var(--warn)}}.result{{color:var(--muted);margin:8px 0}}.licence-note{{display:block;max-width:360px;color:var(--muted);font-size:12px}}.table-actions{{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:10px 0}}.table-actions label{{min-width:130px}}.table-actions select{{width:auto;min-width:110px}}.table-actions button{{width:auto;min-width:150px}}.pagination{{display:flex;align-items:center;justify-content:flex-end;gap:10px;margin-top:12px}}.pagination button{{width:auto;min-width:100px}}.pagination button:disabled{{opacity:.45;cursor:not-allowed}}th[data-sort]{{cursor:pointer;user-select:none}}th[data-sort]:focus{{outline:2px solid var(--accent);outline-offset:2px}}
footer{{padding:24px;color:var(--muted);text-align:center}}
tr[hidden]{{display:none}}
@media(max-width:900px){{.grid{{grid-template-columns:1fr}}.controls{{grid-template-columns:1fr 1fr}}header,main{{padding:16px}}}}
@media(max-width:520px){{.controls{{grid-template-columns:1fr}}}}
</style></head><body>
<header><h1>CIVID — Public Source Coverage</h1>
<p class="sub">A transparent overview of the CIVID source catalogue, its research domains and review statuses.</p>
<p class="notice"><strong>Read this correctly:</strong> {summary["total"]} means catalogue entries, not {summary["total"]} downloaded, verified or approved datasets. A source entry is a research lead until its licence, schema, definitions, coverage, provenance and overlap have been reviewed.</p><figure class="workflow-figure"><img src="../assets/illustrations/civid-aggregate-data-workflow.svg" alt="CIVID workflow: public sources, human review, aggregate analysis and public dashboard"><figcaption>Evidence-first workflow: source discovery → human review → aggregate analysis → transparent reporting.</figcaption></figure></header>
<main><section class="cards" aria-label="Catalogue summary">
<div class="card"><b>Catalogue entries</b><span>{summary["total"]}</span><small>Metadata records only</small></div>
<div class="card"><b>Research domains</b><span>{len(summary["domains"])}</span><small>Distinct registry domains</small></div>
<div class="card"><b>Official-platform entries</b><span>{summary["official_platform_entries"]}</span><small>Platform label only; not verified</small></div>
<div class="card"><b>Country-aggregate unit candidates</b><span>{summary["aggregate_unit_candidates"]}</span><small>Unit-name heuristic; not approval</small></div>
<div class="card"><b>Licence notes flagged</b><span>{summary["licence_review_flagged"]}</span><small>Text heuristic; all sources need review</small></div></section>
<div class="grid"><aside class="panel"><h2>Domain coverage</h2><ul>{domain_items}</ul>
<h2>Review status</h2><ul>{status_items}</ul>
<h2>Data governance</h2><p>Country-level and other approved aggregate context only. Missing is not zero. Do not add overlapping measures without documented reconciliation. Third-party snapshots remain local and Git-ignored.</p></aside>
<section class="panel"><h2>Source register</h2><div class="controls">
<div><label for="search">Search sources</label><input id="search" type="search" placeholder="Publisher, title, coverage, unit..."></div>
<div><label for="domain">Domain</label><select id="domain"><option value="">All domains</option>{domain_options}</select></div>
<div><label for="platform">Platform</label><select id="platform"><option value="">All platforms</option>{platform_options}</select></div>
<div><label for="status">Review status</label><select id="status"><option value="">All statuses</option>{status_options}</select></div>
<div><label for="licence-review">Licence note</label><select id="licence-review"><option value="">All licence notes</option><option value="review">Review caveat present</option><option value="no-marker">No caveat marker (still verify)</option></select></div>
<div><label>&nbsp;</label><button id="reset" type="button">Reset filters</button></div></div>
<p id="result" class="result" aria-live="polite"></p><div class="table-actions"><label for="page-size">Rows per page<select id="page-size"><option value="10">10</option><option value="25" selected>25</option><option value="50">50</option><option value="100">100</option></select></label><button id="export-csv" type="button">Export filtered CSV</button></div><p id="export-status" class="result" role="status" aria-live="polite"></p><div class="table-wrap"><table><thead><tr>
<th data-sort tabindex="0" aria-sort="none">Source / publisher</th><th data-sort tabindex="0" aria-sort="none">Domain</th><th data-sort tabindex="0" aria-sort="none">Platform</th><th data-sort tabindex="0" aria-sort="none">Coverage</th><th data-sort tabindex="0" aria-sort="none">Unit</th><th data-sort tabindex="0" aria-sort="none">Status</th><th data-sort tabindex="0" aria-sort="none">Licence note</th><th>Link</th>
</tr></thead><tbody id="rows">{''.join(rows)}<tr id="empty-state" hidden><td colspan="8">No matching entries. Change your search or filters, or use Reset filters.</td></tr></tbody></table></div><nav class="pagination" aria-label="Source results pages"><button id="previous-page" type="button">Previous</button><span id="page-label" aria-live="polite"></span><button id="next-page" type="button">Next</button></nav></section></div></main>
<footer>Generated from data/reference/global_dataset_registry.json · Catalogue metadata only · Human review required</footer>
<script>
const search=document.getElementById('search'),domain=document.getElementById('domain'),platform=document.getElementById('platform'),status=document.getElementById('status'),licenceReview=document.getElementById('licence-review'),result=document.getElementById('result');
const body=document.getElementById('rows'),rows=[...body.querySelectorAll('tr[data-domain]')];
const emptyState=document.getElementById('empty-state'),exportStatus=document.getElementById('export-status');
const pageSize=document.getElementById('page-size'),pageLabel=document.getElementById('page-label');
const previous=document.getElementById('previous-page'),next=document.getElementById('next-page');
let filteredRows=[...rows],page=0,sortColumn=-1,sortAscending=true;
function applyFilters(){{
 const q=search.value.trim().toLowerCase();
 filteredRows=rows.filter(row=>row.innerText.toLowerCase().includes(q)
  &&(!domain.value||row.dataset.domain===domain.value)
  &&(!platform.value||row.dataset.platform===platform.value)
  &&(!status.value||row.dataset.status===status.value)\n  &&(!licenceReview.value||row.dataset.licenceReview===licenceReview.value));
 page=0;renderPage();
}}
function renderPage(){{
 const size=Number(pageSize.value),pages=Math.max(1,Math.ceil(filteredRows.length/size));
 page=Math.min(page,pages-1);
 const start=page*size,end=Math.min(start+size,filteredRows.length);
 const visible=new Set(filteredRows.slice(start,end));
 rows.forEach(row=>{{row.hidden=!visible.has(row);}});
 emptyState.hidden=filteredRows.length!==0;
 result.textContent='Showing '+(filteredRows.length?start+1:0)+'–'+end+' of '+filteredRows.length+' matching entries ('+rows.length+' total).';
 pageLabel.textContent='Page '+(page+1)+' of '+pages;
 previous.disabled=page===0;next.disabled=page>=pages-1;
}}
function sortBy(column){{
 if(sortColumn===column)sortAscending=!sortAscending;else{{sortColumn=column;sortAscending=true;}}
 filteredRows.sort((a,b)=>{{
  const left=a.cells[column].innerText.trim().toLowerCase(),right=b.cells[column].innerText.trim().toLowerCase();
  return left.localeCompare(right,undefined,{{numeric:true,sensitivity:'base'}})*(sortAscending?1:-1);
 }});
 filteredRows.forEach(row=>body.appendChild(row));page=0;
 document.querySelectorAll('thead th[data-sort]').forEach((header,index)=>{{
  header.setAttribute('aria-sort',index===column?(sortAscending?'ascending':'descending'):'none');
 }});
 renderPage();
}}
document.querySelectorAll('thead th[data-sort]').forEach((header,index)=>{{
 header.addEventListener('click',()=>sortBy(index));
 header.addEventListener('keydown',event=>{{if(event.key==='Enter'||event.key===' '){{event.preventDefault();sortBy(index);}}}});
}});
[search,domain,platform,status,licenceReview].forEach(control=>{{
 control.addEventListener('input',applyFilters);
 control.addEventListener('change',applyFilters);
}});
pageSize.addEventListener('change',()=>{{page=0;renderPage();}});
previous.addEventListener('click',()=>{{page--;renderPage();}});
next.addEventListener('click',()=>{{page++;renderPage();}});
document.getElementById('reset').addEventListener('click',()=>{{search.value='';domain.value='';platform.value='';status.value='';licenceReview.value='';applyFilters();}});
document.getElementById('export-csv').addEventListener('click',()=>{{
 if(!filteredRows.length){{exportStatus.textContent='No matching rows to export.';return;}}
 const headers=['Source / publisher','Domain','Platform','Coverage','Unit','Status','Licence note','URL'];
 const lines=[headers,...filteredRows.map(row=>[row.cells[0].innerText.replace(/\\n/g,' — '),row.cells[1].innerText,row.cells[2].innerText,row.cells[3].innerText,row.cells[4].innerText,row.cells[5].innerText,row.cells[6].innerText,row.cells[7].querySelector('a')?.href||''])];
 const csvCell=value=>{{
  let text=String(value??'');
  if(/^[\\s]*[=+\\-@]/.test(text))text="'"+text;
  return '"'+text.replace(/"/g,'""')+'"';
 }};
 const csv=lines.map(line=>line.map(csvCell).join(',')).join('\\r\\n');
 const blob=new Blob(['\\uFEFF'+csv],{{type:'text/csv;charset=utf-8;'}});
 const url=URL.createObjectURL(blob),link=document.createElement('a');
 link.href=url;link.download='civid-filtered-source-catalogue.csv';document.body.appendChild(link);link.click();link.remove();URL.revokeObjectURL(url);
 exportStatus.textContent='Exported '+filteredRows.length+' catalogue rows as CSV.';
}});
applyFilters();
</script></body></html>"""

def main() -> int:
    registry = load_registry()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(render_dashboard(registry), encoding="utf-8")
    summary = summarize_registry(registry)
    print(f"Generated {OUTPUT} with {summary['total']} catalogue entries.")
    print(f"Domains: {len(summary['domains'])}; official-platform labels: {summary['official_platform_entries']}; aggregate-unit candidates: {summary['aggregate_unit_candidates']}.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
