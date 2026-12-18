#!/usr/bin/env python3
"""Build the OCR landing page (docs/, served by GitHub Pages) from the manifests of the OCR repositories.

usage:  python3 scripts/build_index.py            # reads each repo's manifest/volumes.tsv from GitHub
        python3 scripts/build_index.py --local ~   # reads ~/<repo>/manifest/volumes.tsv instead

The repositories and their descriptions are listed in collections.tsv. Writes docs/index.html,
docs/all_volumes.tsv (every volume of every repository, one row each) and docs/.nojekyll.
"""
import csv
import html
import io
import json
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
OWNER = "jburnford"
GH = f"https://github.com/{OWNER}"
RAW = f"https://raw.githubusercontent.com/{OWNER}"
LICENCES = {
    "CC0-1.0": ("CC0 1.0", "cc0"),
    "CC-BY-SA-4.0": ("CC BY-SA 4.0", "sa"),
    "CC-BY-NC-4.0": ("CC BY-NC 4.0", "nc"),
    "CC-BY-NC-3.0": ("CC BY-NC 3.0", "nc"),
    "CC-BY-4.0": ("CC BY 4.0", "sa"),
    "OGL-UK-3.0": ("OGL 3.0", "sa"),
}


def read_manifest(repo, local, name="volumes.tsv"):
    if local:
        return open(Path(local).expanduser() / repo / "manifest" / name, encoding="utf-8").read()
    req = urllib.request.Request(f"{RAW}/{repo}/main/manifest/{name}", headers={"User-Agent": "ocr-index/1.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8")


def year_of(row):
    for key in ("year_printed", "date", "title"):
        m = re.search(r"\b(1[5-9]\d\d|20\d\d)\b", row.get(key) or "")
        if m:
            return int(m.group(1))
    return None


def doi_link(doi):
    if not doi:
        return '<span class="muted">to come</span>'
    d = html.escape(doi)
    return f'<a href="https://doi.org/{d}">{d}</a>'


def main():
    local = sys.argv[sys.argv.index("--local") + 1] if "--local" in sys.argv else None
    cols = list(csv.DictReader(open(ROOT / "collections.tsv", encoding="utf-8"), delimiter="\t"))
    vols, all_rows, summary = [], [], []
    for c in cols:
        repo = c["repo"]
        rows = list(csv.DictReader(io.StringIO(read_manifest(repo, local, c.get("manifest") or "volumes.tsv")),
                                   delimiter="\t"))
        n_rel = n_pages = 0
        if c["text_layout"] == "gz_decades":  # ocr_11: one row per issue; list one entry per decade on the page
            dec = {}
            for r in rows:
                d = r["text_path"].split("/")[1]
                e = dec.setdefault(d, {"n": 0, "p": 0, "y": int(r["year"]), "l": r.get("licence", "")})
                e["n"] += 1; e["p"] += int(r.get("scan_pages") or 0)
                all_rows.append([repo, r["volume_id"], r["title"], r["year"], r.get("scan_pages", ""), r.get("licence", ""),
                                 "released", r["source_url"], f"{GH}/{repo}/blob/main/{r['text_path']}",
                                 f"{RAW}/{repo}/main/{r['text_path']}"])
            for d, e in sorted(dec.items()):
                t = f"{c['name']}, {d} ({e['n']:,} issues)"
                vols.append({"c": repo, "id": f"text/{d}", "t": t, "k": t.lower(), "y": e["y"], "p": e["p"], "l": e["l"],
                             "x": f"{GH}/{repo}/tree/main/text/{d}", "r": "", "u": "", "dec": e["n"]})
                n_rel += e["n"]; n_pages += e["p"]
            summary.append({**c, "n": n_rel, "pages": n_pages, "listed": 0})
            continue
        for r in rows:
            released = r.get("status", "released") == "released"
            path = r.get("text_path") or ""
            if not released:
                text = raw = ""
            elif c["text_layout"] == "plain":
                text, raw = f"{GH}/{repo}/blob/main/{path}", f"{RAW}/{repo}/main/{path}"
            else:  # ocr_1: gzipped text in a folder per volume
                text, raw = f"{GH}/{repo}/tree/main/text/{r['volume_id']}", ""
            url = r["source_url"] if r["source_url"].startswith("https://") else ""
            pages = int(r.get("pages") or 0)
            if released:
                n_rel += 1
                n_pages += pages
            vols.append({"c": repo, "id": r["volume_id"], "t": r["title"] or r["volume_id"],
                         "k": re.sub(r"^[^0-9A-Za-zÀ-￿]+", "", r["title"] or r["volume_id"]).lower(),
                         "y": year_of(r), "p": pages, "l": r.get("licence", "") if released else "",
                         "x": text, "r": raw, "u": url})
            all_rows.append([repo, r["volume_id"], r["title"], year_of(r) or "", pages, r.get("licence", ""),
                             "released" if released else "listed_only", r["source_url"], text, raw])
        summary.append({**c, "n": n_rel, "pages": n_pages, "listed": len(rows) - n_rel})
    vols.sort(key=lambda v: v["k"])

    released = [v for v in vols if v["x"]]
    pages = sum(v["p"] for v in released)
    years = [v["y"] for v in released if v["y"]]
    lic = Counter(v["l"] for v in released)

    coll_opts = "".join(f'<option value="{html.escape(s["repo"])}">{html.escape(s["name"])} ({s["n"]:,})</option>'
                        for s in summary)
    coll_rows = "".join(
        f'<tr><td><a href="{GH}/{html.escape(s["repo"])}">{html.escape(s["repo"])}</a></td>'
        f'<td><strong>{html.escape(s["name"])}</strong><br><span class="muted">{html.escape(s["description"])}</span></td>'
        f'<td class="num">{s["n"]:,}</td><td class="num">{s["pages"]:,}</td>'
        f'<td>{doi_link(s.get("doi", ""))}<br><span class="muted">{s.get("latest_version") or "v1.0.0"}: {doi_link(s.get("latest_doi") or s.get("doi_v1", ""))}</span></td></tr>'
        for s in summary)
    data = json.dumps({"vols": vols, "lic": {k: v for k, v in LICENCES.items()},
                       "names": {s["repo"]: s["name"] for s in summary}},
                      ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    page = TEMPLATE
    for key, val in {
        "{{N_VOLS}}": f"{sum(v.get('dec', 1) for v in released):,}",
        "{{N_PAGES}}": f"{pages:,}",
        "{{YEARS}}": f"{min(years)}–{max(years)}" if years else "",
        "{{N_REPOS}}": str(len(summary)),
        "{{COLL_OPTS}}": coll_opts,
        "{{COLL_ROWS}}": coll_rows,
        "{{GH}}": GH,
        "{{DATA}}": data,
    }.items():
        page = page.replace(key, val)

    DOCS.mkdir(exist_ok=True)
    (DOCS / "index.html").write_text(page, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    with open(DOCS / "all_volumes.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["repo", "volume_id", "title", "year", "pages", "licence", "status", "source_url", "text_url",
                    "raw_url"])
        w.writerows(all_rows)
    print(f"docs/index.html: {len(vols):,} volumes in {len(summary)} repositories; {len(released):,} with text, "
          f"{pages:,} pages; licences {dict(lic)}")


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OCR library</title>
<meta name="description" content="Machine-read text of printed historical sources: trade, shipping, parliamentary, census, colonial and reference volumes, with links to each volume's text and scan.">
<style>
:root { color-scheme: light; --ink:#1e242b; --muted:#5c6672; --bg:#f8f6f1; --surface:#fff; --border:#dfd9cc;
  --accent:#1d4e6b; --navy:#17374b; --gold:#b58d3d; }
* { box-sizing: border-box; min-width: 0; }
html { background: var(--bg); }
body { margin: 0; color: var(--ink); background: var(--bg);
  font: 1rem/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
header { background: var(--navy); border-bottom: .22rem solid var(--gold); }
nav, main, footer { max-width: 68rem; margin: auto; padding: 1rem clamp(1rem, 4vw, 3rem); }
nav { display: flex; gap: 1.25rem; flex-wrap: wrap; }
nav a { color: #fff; text-decoration: none; font-weight: 650; }
nav a.dim { color: #cedae3; font-weight: 500; }
main { padding-block: 2.25rem 1rem; overflow-wrap: anywhere; }
h1 { margin: 0 0 .4rem; font: bold clamp(2rem, 5vw, 3rem)/1.12 Georgia, serif; }
h2 { font: bold 1.35rem/1.25 Georgia, serif; margin: 2.5rem 0 .75rem; }
.lede { font-size: 1.1rem; max-width: 46rem; margin: 0 0 1.5rem; }
p { max-width: 46rem; }
a { color: var(--accent); text-underline-offset: .14em; }
.muted { color: var(--muted); font-size: .9rem; }
.kpis { display: grid; grid-template-columns: repeat(auto-fit, minmax(10rem, 1fr)); gap: .75rem; margin: 1.5rem 0; }
.kpi { background: var(--surface); border: 1px solid var(--border); border-radius: 8px; padding: .8rem 1rem; }
.kpi .val { font-size: 1.45rem; font-weight: 700; color: var(--accent); font-variant-numeric: tabular-nums; }
.kpi .lbl { font-size: .78rem; color: var(--muted); }
code { font-size: .9em; background: #eceae4; padding: .05em .3em; border-radius: 3px; }
pre { background: #eceae4; padding: .7rem .9rem; border-radius: 6px; overflow-x: auto; font-size: .85rem; max-width: 52rem; }
.controls { display: flex; gap: .6rem; flex-wrap: wrap; align-items: center; margin: 1rem 0 .5rem; }
.controls input, .controls select { font: inherit; padding: .45rem .6rem; border: 1px solid var(--border);
  border-radius: 6px; background: var(--surface); color: var(--ink); }
.controls input { flex: 1 1 16rem; }
.controls select { flex: 0 1 20rem; }
#count { color: var(--muted); font-size: .9rem; margin: 0 0 .5rem; }
.tablewrap { overflow-x: auto; border: 1px solid var(--border); border-radius: 8px; background: var(--surface); }
table { border-collapse: collapse; width: 100%; font-size: .92rem; }
th, td { text-align: left; padding: .5rem .7rem; border-bottom: 1px solid var(--border); vertical-align: top; }
th { background: #f1eee6; font-weight: 600; white-space: nowrap; }
th button { font: inherit; background: none; border: 0; padding: 0; cursor: pointer; color: inherit; }
th button[aria-sort]::after { content: " ↕"; color: var(--muted); }
th button[aria-sort=ascending]::after { content: " ↑"; color: var(--accent); }
th button[aria-sort=descending]::after { content: " ↓"; color: var(--accent); }
td.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
td.id { font-family: monospace; font-size: .82rem; color: var(--muted); }
td.coll { font-size: .82rem; color: var(--muted); white-space: nowrap; }
td.links a { margin-right: .6rem; white-space: nowrap; }
.tag { display: inline-block; font-size: .75rem; padding: .05rem .4rem; border-radius: 4px; white-space: nowrap; }
.tag.cc0 { background: #dff3e8; color: #146c43; }
.tag.sa { background: #e3ecf7; color: #1d4e6b; }
.tag.nc { background: #fcf0d4; color: #7a4f01; }
.tag.no { background: #eceae4; color: var(--muted); }
#more { margin: .75rem 0; font: inherit; padding: .45rem .9rem; border: 1px solid var(--border);
  border-radius: 6px; background: var(--surface); color: var(--accent); cursor: pointer; }
footer { border-top: .12rem solid var(--gold); margin-top: 2rem; padding-bottom: 2.5rem; color: var(--muted); font-size: .9rem; }
@media (max-width: 40rem) { td.id, th.id, td.coll, th.coll { display: none; } }
</style>
</head>
<body>
<header><nav><a href="./">OCR library</a><a class="dim" href="https://jimclifford.ca/spark-drive-archive/">Global Ghost Acres</a><a class="dim" href="{{GH}}/ocr">GitHub</a></nav></header>
<main>
<h1>OCR library</h1>
<p class="lede">Machine-read text of printed historical sources, read with Chandra 2, Infinity-Parser and olmOCR from open scans:
trade returns, shipping registers, parliamentary papers, census tables, directories, official lists and encyclopaedias.
Each volume links to its text and to the scan it was read from.</p>

<div class="kpis">
  <div class="kpi"><div class="val">{{N_VOLS}}</div><div class="lbl">Volumes and Gazette issues</div></div>
  <div class="kpi"><div class="val">{{N_PAGES}}</div><div class="lbl">Pages</div></div>
  <div class="kpi"><div class="val">{{YEARS}}</div><div class="lbl">Years printed</div></div>
  <div class="kpi"><div class="val">{{N_REPOS}}</div><div class="lbl">Repositories</div></div>
</div>

<p>This is raw OCR, uncorrected, as the model produced it. Research projects cite passages from these files
and display them with the scan; the files themselves are not edited in place.</p>

<h2>Volumes</h2>
<div class="controls">
  <input id="q" type="search" placeholder="Search titles or identifiers" aria-label="Search titles or identifiers">
  <select id="coll" aria-label="Collection"><option value="">All collections</option>{{COLL_OPTS}}</select>
</div>
<p id="count" aria-live="polite"></p>
<div class="tablewrap">
<table>
<thead><tr>
  <th><button data-k="k">Title</button></th>
  <th><button data-k="y">Printed</button></th>
  <th><button data-k="p">Pages</button></th>
  <th>Licence</th>
  <th>Links</th>
  <th class="coll"><button data-k="c">Repo</button></th>
  <th class="id"><button data-k="id">Identifier</button></th>
</tr></thead>
<tbody id="rows"></tbody>
</table>
</div>
<button id="more" hidden>Show more</button>
<p class="muted">All volumes as one table: <a href="all_volumes.tsv">all_volumes.tsv</a> (repository, identifier,
title, year, pages, licence, scan, text and raw links).</p>

<h2>Repositories</h2>
<div class="tablewrap"><table>
<thead><tr><th>Repo</th><th>Collection</th><th>Volumes</th><th>Pages</th><th>Zenodo</th></tr></thead>
<tbody>{{COLL_ROWS}}</tbody>
</table></div>
<p class="muted">Each repository has a <code>manifest/volumes.tsv</code> (for the Gazette, <code>issues.tsv</code>) with the source, OCR settings and licence
of every volume, and a README on its layout. The search lists the Gazette by decade; every issue is in all_volumes.tsv. Each release is archived on Zenodo. The first DOI covers all versions and always resolves to the latest; the second is the v1.0.0 release. Cite a DOI for the dataset, and the commit for a passage.</p>

<h2>Contributing</h2>
<p>All these sets are in the Zenodo community <a href="https://zenodo.org/communities/vlm-llm-transcription">VLM and LLM
Transcription of Historical Sources</a>, which is open to anyone depositing machine transcriptions of historical
sources. <a href="contribute.md">Instructions for contributors and their agents</a> set out what a deposit needs, and
<a href="check_deposit.py">check_deposit.py</a> checks a deposit before it is published.</p>

<h2>Citing a passage</h2>
<p>Cite the printed work by volume and page, and the OCR text at a fixed commit so that line numbers never move.
In the plain-text repositories (ocr_2 onward) each volume is one Markdown file; a line such as
<code>12------</code> opens scan page 12 (counted from 0 in the order of the PDF):</p>
<pre>https://raw.githubusercontent.com/jburnford/&lt;repo&gt;/&lt;commit&gt;/text/&lt;volume_id&gt;/&lt;volume_id&gt;.md</pre>
<p>ocr_1 stores each volume gzipped, with the same page markers. In ocr_5 (Britannica) each page opens with a line such as <code>&lt;!-- page 12 | image 192263434.3.jpg --&gt;</code>, giving the page number from 1 and the National Library of Scotland image it was read from. ocr_7 (India Office List) and ocr_11 (London Gazette) have no page markers: cite them by line, with the printed page. The Gazette's text is gzipped, one file per issue, and each issue links to its page on thegazette.co.uk.</p>

<h2>Licences</h2>
<p><span class="tag cc0">CC0 1.0</span> for text read from open scans of out-of-copyright works.
<span class="tag sa">CC BY-SA 4.0</span> where the scan itself carries that licence (most Lloyd's Register volumes).
<span class="tag nc">CC BY-NC 4.0</span> for the London and Kelly's directories read from University of Leicester
scans. In ocr_1, <span class="tag nc">CC BY-NC 3.0</span> for four BioStor articles and
<span class="tag sa">OGL 3.0</span> for a Kew list. In the Ceylon set, <span class="tag nc">CC BY-NC 3.0</span> for seven BioStor articles and
<span class="tag sa">CC BY 4.0</span> for four works, following their scans' licences. The London Gazette is under the
<span class="tag sa">OGL 3.0</span>, as on thegazette.co.uk: it contains public sector information licensed under the Open Government Licence v3.0. Each repository's manifest
gives the licence of every volume.</p>

<h2>How it was made</h2>
<p>Text read with <a href="https://huggingface.co/datalab-to/chandra-ocr-2">Chandra 2</a>, and for the Colonial Office Lists also with <a href="https://huggingface.co/infly/Infinity-Parser2-Pro">Infinity-Parser2-Pro</a>, and the Philosophical Transactions with <a href="https://github.com/allenai/olmocr">olmOCR</a>, on Digital Research
Alliance of Canada and university GPU clusters, 2026. This page is built by <code>scripts/build_index.py</code>
from the repositories' manifests.</p>
</main>
<footer>
Jim Clifford, HGIS Lab, University of Saskatchewan. Source: <a href="{{GH}}/ocr">{{GH}}/ocr</a>.
</footer>
<script id="data" type="application/json">{{DATA}}</script>
<script>
(function () {
  var D = JSON.parse(document.getElementById("data").textContent);
  var rowsEl = document.getElementById("rows"), countEl = document.getElementById("count");
  var q = document.getElementById("q"), coll = document.getElementById("coll"), more = document.getElementById("more");
  var sortKey = "k", sortDir = 1, PAGE = 200, limit = PAGE;

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function link(href, text) { var a = document.createElement("a"); a.href = href; a.textContent = text; return a; }

  function filtered() {
    var s = q.value.trim().toLowerCase(), c = coll.value;
    var out = D.vols.filter(function (v) {
      return (!c || v.c === c) && (!s || v.t.toLowerCase().indexOf(s) >= 0 || v.id.toLowerCase().indexOf(s) >= 0);
    });
    out.sort(function (a, b) {
      var x = a[sortKey], y = b[sortKey];
      if (x == null || x === "") return 1; if (y == null || y === "") return -1;
      if (typeof x === "string") { x = x.toLowerCase(); y = y.toLowerCase(); }
      return x < y ? -sortDir : x > y ? sortDir : 0;
    });
    return out;
  }

  function render() {
    var list = filtered(), frag = document.createDocumentFragment();
    list.slice(0, limit).forEach(function (v) {
      var tr = document.createElement("tr");
      tr.appendChild(el("td", null, v.t));
      tr.appendChild(el("td", "num", v.y || ""));
      tr.appendChild(el("td", "num", v.p ? v.p.toLocaleString() : ""));
      var L = D.lic[v.l], lt = el("td");
      lt.appendChild(el("span", "tag " + (L ? L[1] : "no"), L ? L[0] : "Not released"));
      tr.appendChild(lt);
      var lk = el("td", "links");
      if (v.x) lk.appendChild(link(v.x, "Text"));
      if (v.r) lk.appendChild(link(v.r, "Raw"));
      if (v.u) lk.appendChild(link(v.u, "Scan"));
      tr.appendChild(lk);
      tr.appendChild(el("td", "coll", v.c));
      tr.appendChild(el("td", "id", v.id));
      frag.appendChild(tr);
    });
    rowsEl.replaceChildren(frag);
    var shown = Math.min(limit, list.length);
    countEl.textContent = list.length === D.vols.length
      ? "Showing " + shown.toLocaleString() + " of " + list.length.toLocaleString() + " volumes"
      : shown.toLocaleString() + " of " + list.length.toLocaleString() + " matching volumes (" + D.vols.length.toLocaleString() + " in all)";
    more.hidden = list.length <= limit;
    document.querySelectorAll("th button").forEach(function (b) {
      b.setAttribute("aria-sort", b.dataset.k === sortKey ? (sortDir > 0 ? "ascending" : "descending") : "none");
    });
  }

  q.addEventListener("input", function () { limit = PAGE; render(); });
  coll.addEventListener("change", function () { limit = PAGE; render(); });
  more.addEventListener("click", function () { limit += PAGE; render(); });
  document.querySelectorAll("th button").forEach(function (b) {
    b.addEventListener("click", function () {
      if (sortKey === b.dataset.k) sortDir = -sortDir; else { sortKey = b.dataset.k; sortDir = 1; }
      render();
    });
  });
  render();
})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
