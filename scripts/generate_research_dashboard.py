#!/usr/bin/env python3
"""Build a read-only, source-linked CIVID research dashboard.

The dashboard shows only non-sensitive event metadata and aggregate record counts.
It never sums overlapping casualty reports or exposes person-level rows.
"""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUT = ROOT / "output" / "research_dashboard.html"
PHASES = (
    "phase1_palestine",
    "phase2_sudan",
    "phase3_iran",
    "phase4_additional",
)
IMAGE_SUBJECTS = {"building", "infrastructure", "site", "structure", "tower", "damaged_building", "damaged_infrastructure", "ruins"}
TRUE_VALUES = {"true", "1", "yes", "y"}


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def safe_http_url(value: str) -> str:
    value = (value or "").strip()
    return value if value.startswith(("https://", "http://")) else ""


def approved_context_images(rows: list[dict[str, str]]) -> list[dict[str, str]]:
    """Allow only licensed, reviewed, non-identifiable infrastructure images."""
    approved = []
    for row in rows:
        subject = (row.get("subject_type") or "").strip().lower()
        license_name = (row.get("image_license") or "").strip()
        reviewed = (row.get("ethics_review_status") or "").strip().lower()
        identifiable = (row.get("contains_identifiable_person") or "").strip().lower()
        warning = (row.get("media_warning") or "").strip().lower()
        url = (row.get("image_url") or "").strip()
        if (
            (row.get("media_type") or "").strip().lower() == "image"
            and subject in IMAGE_SUBJECTS
            and license_name
            and reviewed in {"approved", "approved_non_graphic"}
            and identifiable not in TRUE_VALUES
            and warning in {"none", "no", "non-graphic"}
            and url.startswith(("https://", "http://"))
        ):
            approved.append({
                "url": url,
                "caption": (row.get("image_caption") or "Documented infrastructure image").strip(),
                "source": (row.get("image_source") or "").strip(),
                "license": license_name,
            })
    return approved


def collect() -> tuple[list[dict[str, str]], list[dict[str, str]]]:
    events: list[dict[str, str]] = []
    images: list[dict[str, str]] = []
    for phase in PHASES:
        folder = DATA / phase
        source_rows = read_csv(folder / "sources.csv")
        sources = {
            (source.get("source_id") or "").strip(): source
            for source in source_rows
            if (source.get("source_id") or "").strip()
        }
        for row in read_csv(folder / "events.csv"):
            date = (row.get("event_date") or "").strip()
            year = date[:4] if len(date) >= 4 and date[:4].isdigit() else ""
            if not year:
                continue
            source = sources.get((row.get("source_id") or "").strip(), {})
            events.append({
                "year": year,
                "country": (row.get("country") or "Unknown").strip() or "Unknown",
                "conflict": (row.get("conflict_name") or "Unspecified").strip() or "Unspecified",
                "status": (row.get("verification_status") or "Unknown").strip() or "Unknown",
                "source_name": (source.get("source_name") or "Source not linked").strip(),
                "source_url": safe_http_url(source.get("source_url") or ""),
                "phase": phase,
            })
        images.extend(approved_context_images(read_csv(folder / "media.csv")))
    events.sort(key=lambda item: (item["year"], item["country"], item["conflict"]))
    # Exact duplicate rows can be present across reporting sources. Keep them visible
    # as source records; do not deduplicate or sum them without a reviewed rule.
    return events, images


def build_html(events: list[dict[str, str]], images: list[dict[str, str]]) -> str:
    payload = json.dumps({"events": events, "images": images}, ensure_ascii=False)
    payload = payload.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CIVID | Historical Conflict Research Dashboard</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.min.js"></script>
<style>
:root{color-scheme:dark;--bg:#0b1220;--panel:#131e30;--line:#26364d;--ink:#edf4ff;--muted:#a6b5c9;--cyan:#52c7df;--blue:#668cff}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 Inter,Segoe UI,Arial,sans-serif}
header{padding:28px clamp(16px,4vw,56px);border-bottom:1px solid var(--line);background:linear-gradient(120deg,#111d32,#0b1220)}
h1{font-size:clamp(25px,4vw,38px);margin:0 0 6px}h2{font-size:18px;margin:0 0 14px}.muted{color:var(--muted)}
.wrap{max-width:1440px;margin:auto;padding:22px clamp(14px,3vw,36px)}
.notice{border:1px solid #856b36;background:#2b2416;color:#ffe6ad;padding:14px 16px;border-radius:12px;margin-bottom:18px}
.filters,.cards,.grid{display:grid;gap:12px}.filters{grid-template-columns:repeat(auto-fit,minmax(160px,1fr));margin:16px 0}
label{display:block;color:var(--muted);font-size:12px;margin-bottom:5px}select{width:100%;padding:10px;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:9px}
.cards{grid-template-columns:repeat(auto-fit,minmax(170px,1fr));margin:16px 0}.card,.panel{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px}
.number{font-size:29px;font-weight:750;color:var(--cyan)}.small{font-size:12px;color:var(--muted)}
.grid{grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));margin:16px 0}.chart{height:290px}
table{width:100%;border-collapse:collapse;font-size:13px}th,td{text-align:left;padding:10px;border-bottom:1px solid var(--line)}th{color:var(--muted);font-size:11px;text-transform:uppercase}
.table-wrap{overflow:auto;max-height:520px}.pill{display:inline-block;border:1px solid var(--line);border-radius:30px;padding:2px 9px;color:var(--muted);font-size:11px}
.gallery{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px}.photo{background:#0c1524;border:1px solid var(--line);border-radius:12px;overflow:hidden}.photo img{width:100%;height:160px;object-fit:cover}.photo p{padding:10px;margin:0;font-size:12px}
a{color:#8edcf0}footer{padding:24px;color:var(--muted);text-align:center;border-top:1px solid var(--line);font-size:12px}
@media(max-width:600px){.chart{height:230px}}
</style></head><body>
<header><h1>CIVID Historical Conflict Research</h1><div class="muted">Source-linked research view · 1900–2026 target coverage · read-only</div></header>
<main class="wrap">
<div class="notice"><b>Coverage warning:</b> The 1900–2026 period is the research target, not current dataset coverage. This dashboard only displays records already present in CIVID. It does not claim a complete global conflict register or independently verified totals.</div>
<div class="filters">
<div><label for="year">Year</label><select id="year"><option value="">All available years</option></select></div>
<div><label for="country">Country</label><select id="country"><option value="">All countries</option></select></div>
<div><label for="status">Evidence status</label><select id="status"><option value="">All statuses</option></select></div>
<div><label for="phase">CIVID collection</label><select id="phase"><option value="">All collections</option></select></div>
</div>
<section class="cards">
<div class="card"><div class="number" id="recordCount">0</div><div class="small">Displayed event records</div></div>
<div class="card"><div class="number" id="yearSpan">—</div><div class="small">Available year range</div></div>
<div class="card"><div class="number" id="countryCount">0</div><div class="small">Countries represented</div></div>
<div class="card"><div class="number" id="imageCount">0</div><div class="small">Approved infrastructure images</div></div>
</section>
<div class="grid">
<section class="panel"><h2>Records by year</h2><div class="chart"><canvas id="yearChart"></canvas></div></section>
<section class="panel"><h2>Records by country</h2><div class="chart"><canvas id="countryChart"></canvas></div></section>
</div>
<section class="panel"><h2>Source-linked event index</h2><p class="small">Only year, country, conflict label, evidence status and source attribution are displayed. Person-level information and precise incident locations are excluded.</p><div class="table-wrap"><table><thead><tr><th>Year</th><th>Country</th><th>Conflict</th><th>Status</th><th>Source</th></tr></thead><tbody id="rows"></tbody></table></div></section>
<section class="panel" style="margin-top:16px"><h2>Historical context imagery</h2><p class="small">Only images with an explicit reuse licence, completed ethics review, and a non-identifiable infrastructure subject are eligible. No image is shown unless every gate is satisfied.</p><div id="gallery" class="gallery"></div><p id="noImages" class="muted">No eligible infrastructure images are currently registered. Images will appear after source, licence and ethics review.</p></section>
<section class="panel" style="margin-top:16px"><h2>Interpretation and limitations</h2><ul class="small"><li>Records from different sources may describe the same event or overlapping reporting periods.</li><li>Casualty figures are intentionally not summed in this view.</li><li>Missing values are not treated as zero.</li><li>Historical sources use different conflict definitions, thresholds and units of analysis.</li><li>A source-linked record is not automatically an independently verified fact.</li></ul></section>
</main><footer>CIVID is a research project under active development, not an official casualty register or source of truth. Consult original publishers and licence terms before reuse.</footer>
<script>
const DATA=__DATA__;
const $=id=>document.getElementById(id);
const years=[...new Set(DATA.events.map(x=>x.year))].sort();
const countries=[...new Set(DATA.events.map(x=>x.country))].sort();
const statuses=[...new Set(DATA.events.map(x=>x.status))].sort();
const phases=[...new Set(DATA.events.map(x=>x.phase))].sort();
function fill(id,values){for(const v of values){const o=document.createElement('option');o.value=v;o.textContent=v.replaceAll('_',' ');$(id).appendChild(o)}}
fill('year',years);fill('country',countries);fill('status',statuses);fill('phase',phases);
let yearChart,countryChart;
function filtered(){return DATA.events.filter(x=>(!$('year').value||x.year===$('year').value)&&(!$('country').value||x.country===$('country').value)&&(!$('status').value||x.status===$('status').value)&&(!$('phase').value||x.phase===$('phase').value))}
function chartOptions(){return {responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{x:{ticks:{color:'#a6b5c9'},grid:{color:'#26364d'}},y:{beginAtZero:true,ticks:{color:'#a6b5c9',precision:0},grid:{color:'#26364d'}}}}}
function render(){
 const rows=filtered();$('recordCount').textContent=rows.length;
 $('yearSpan').textContent=rows.length?Math.min(...rows.map(x=>+x.year))+'–'+Math.max(...rows.map(x=>+x.year)):'—';
 $('countryCount').textContent=new Set(rows.map(x=>x.country)).size;
 const byYear={},byCountry={};for(const r of rows){byYear[r.year]=(byYear[r.year]||0)+1;byCountry[r.country]=(byCountry[r.country]||0)+1}
 const ylabels=Object.keys(byYear).sort(),clabels=Object.keys(byCountry).sort((a,b)=>byCountry[b]-byCountry[a]).slice(0,12);
 if(yearChart)yearChart.destroy();if(countryChart)countryChart.destroy();
 yearChart=new Chart($('yearChart'),{type:'line',data:{labels:ylabels,datasets:[{data:ylabels.map(k=>byYear[k]),borderColor:'#52c7df',backgroundColor:'#52c7df33',fill:true,tension:.25}]},options:chartOptions()});
 countryChart=new Chart($('countryChart'),{type:'bar',data:{labels:clabels,datasets:[{data:clabels.map(k=>byCountry[k]),backgroundColor:'#668cff'}]},options:chartOptions()});
 $('rows').innerHTML=rows.map(r=>'<tr><td>'+esc(r.year)+'</td><td>'+esc(r.country)+'</td><td>'+esc(r.conflict)+'</td><td><span class="pill">'+esc(r.status)+'</span></td><td>'+(r.source_url?'<a target="_blank" rel="noopener" href="'+attr(r.source_url)+'">'+esc(r.source_name||'Open source')+'</a>':esc(r.source_name))+'</td></tr>').join('')||'<tr><td colspan="5">No records match the selected filters.</td></tr>';
}
function esc(v){return String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
function attr(v){return esc(v)}
for(const id of ['year','country','status','phase'])$(id).addEventListener('change',render);
$('imageCount').textContent=DATA.images.length;
$('gallery').innerHTML=DATA.images.map(x=>'<div class="photo"><a href="'+attr(x.url)+'" target="_blank" rel="noopener"><img loading="lazy" src="'+attr(x.url)+'" alt="Non-graphic infrastructure context image"></a><p>'+esc(x.caption)+'<br><span class="small">'+esc(x.source)+' · '+esc(x.license)+'</span></p></div>').join('');
$('noImages').style.display=DATA.images.length?'none':'block';
render();
</script></body></html>""".replace("__DATA__", payload)


def main() -> None:
    events, images = collect()
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(build_html(events, images), encoding="utf-8")
    years = sorted({event["year"] for event in events})
    print(f"Dashboard: {OUTPUT}")
    print(f"Event records: {len(events)}")
    print(f"Year coverage in current CIVID files: {years[0]}–{years[-1]}" if years else "No dated event records found.")
    print(f"Eligible infrastructure images: {len(images)}")


if __name__ == "__main__":
    main()
