#!/usr/bin/env python3
"""Check a transcription deposit before publishing it to the Zenodo community
"VLM and LLM Transcription of Historical Sources" (https://jimclifford.ca/ocr/contribute.md).

usage:  python3 check_deposit.py DEPOSIT_DIR [--manifest manifest/volumes.tsv]

Checks: README, LICENSE and manifest present; required manifest columns; one row per identifier; every text path
exists and is not empty; licences look like SPDX identifiers; source links are https; dates present or noted;
page markers ("12----...", 20+ hyphens, opening scan page 12, counted from 0) match the page count.
Reads only; changes nothing. Exit status 1 if any error is found.
"""
import argparse, csv, gzip, re, sys
from pathlib import Path

REQUIRED = {  # column: accepted alternative names
    "volume_id": ["item_id", "identifier"],
    "title": [],
    "date": [],
    "source_url": [],
    "pages": ["scan_pages"],
    "ocr_engine": ["engine"],
    "ocr_config": ["engine_settings"],
    "ocr_dates": ["ocr_date", "run_date"],
    "licence": ["license"],
    "text_path": [],
}
SPDX = re.compile(r"^(CC0-1\.0|CC-BY(-SA|-NC|-NC-SA)?-[1-4]\.0|OGL-UK-[1-3]\.0|PDDL-1\.0|ODC-BY-1\.0|[A-Za-z0-9.+-]+)$")
MARKER = re.compile(rb"^\d+-{20,}\s*$", re.M)

errors, warnings = [], []
def err(m): errors.append(m)
def warn(m): warnings.append(m)


def read_text(p):
    with (gzip.open(p, "rb") if p.suffix == ".gz" else open(p, "rb")) as f:
        return f.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("deposit")
    ap.add_argument("--manifest")
    a = ap.parse_args()
    root = Path(a.deposit)

    for f in ("README.md", "LICENSE"):
        if not (root / f).exists():
            err(f"missing {f}")
    if not (root / "CITATION.cff").exists():
        warn("no CITATION.cff")

    if a.manifest:
        man = root / a.manifest
    else:
        cands = sorted((root / "manifest").glob("*.tsv")) if (root / "manifest").is_dir() else []
        pref = [c for c in cands if c.name in ("volumes.tsv", "issues.tsv", "items.tsv")]
        man = (pref or cands or [None])[0]
    if not man or not man.exists():
        err("no manifest (manifest/volumes.tsv)")
        return report(0)
    rows = list(csv.DictReader(open(man, encoding="utf-8", newline=""), delimiter="\t"))
    cols = set(rows[0].keys()) if rows else set()
    col = {}
    for c, alts in REQUIRED.items():
        found = next((x for x in [c] + alts if x in cols), None)
        if found:
            col[c] = found
        else:
            err(f"{man.name}: missing column {c}" + (f" (or {', '.join(alts)})" if alts else ""))
    if not (root / "manifest" / "excluded.tsv").exists():
        warn("no manifest/excluded.tsv (list items left out, with reasons; an empty file with a header is fine)")
    if "volume_id" not in col:
        return report(len(rows))

    seen = set()
    n_pages = n_files = n_marked = 0
    for i, r in enumerate(rows, start=2):
        vid = r[col["volume_id"]]
        where = f"{man.name} line {i} ({vid})"
        if not vid:
            err(f"{where}: empty identifier"); continue
        if vid in seen:
            err(f"{where}: identifier repeated")
        seen.add(vid)
        if "\n" in "".join(r.values()):
            err(f"{where}: a field contains a line break")
        if r.get("status", "released") not in ("released", ""):
            continue  # listed only: no text expected
        if "title" in col and not r[col["title"]].strip():
            err(f"{where}: no title")
        if "date" in col and not r[col["date"]].strip() and not r.get("date_note", "").strip():
            warn(f"{where}: no date and no date_note")
        if "licence" in col:
            lic = r[col["licence"]].strip()
            if not lic:
                err(f"{where}: no licence")
            elif not SPDX.match(lic) or " " in lic:
                warn(f"{where}: licence '{lic}' is not an SPDX identifier")
        if "source_url" in col and not r[col["source_url"]].startswith("https://"):
            warn(f"{where}: source_url is not an https link")
        pages = 0
        if "pages" in col:
            try:
                pages = int(r[col["pages"]])
                n_pages += pages
            except ValueError:
                err(f"{where}: pages '{r[col['pages']]}' is not a number")
        if "text_path" not in col:
            continue
        tp = root / r[col["text_path"]]
        if not r[col["text_path"]].strip() or not tp.exists():
            err(f"{where}: text path '{r[col['text_path']]}' not found"); continue
        if tp.is_dir():  # a folder of pieces: check it holds non-empty text
            files = [p for p in tp.rglob("*") if p.is_file() and re.search(r"\.(md|txt)(\.gz)?$", p.name)]
            if not files:
                err(f"{where}: folder has no .md/.txt files")
            n_files += len(files)
            continue
        n_files += 1
        t = read_text(tp)
        if not t.strip():
            err(f"{where}: text file is empty"); continue
        nums = [int(m.group(0).split(b"-")[0]) for m in MARKER.finditer(t)]
        if nums:
            n_marked += 1
            if pages and len(nums) != pages - 1:
                warn(f"{where}: {len(nums)} page markers for {pages} pages (expected {pages - 1})")
            if nums != sorted(nums):
                warn(f"{where}: page markers out of order")
    if n_files and not n_marked:
        warn("no page markers found in any text file: say so in the README, and how to find a page")
    return report(len(rows), n_pages, n_files, n_marked)


def report(n_rows, n_pages=0, n_files=0, n_marked=0):
    print(f"{n_rows:,} manifest rows, {n_pages:,} pages, {n_files:,} text files, {n_marked:,} with page markers")
    for label, items in (("ERROR", errors), ("warning", warnings)):
        for m in items[:50]:
            print(f"{label}: {m}")
        if len(items) > 50:
            print(f"... and {len(items) - 50} more {label.lower()}s")
    print(f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
