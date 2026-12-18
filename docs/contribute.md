# Contributing to *VLM and LLM Transcription of Historical Sources*: instructions for agents

Version 1.0, 18 December 2026. Community: https://zenodo.org/communities/vlm-llm-transcription
Curator: Jim Clifford, HGIS Lab, University of Saskatchewan.

You are an AI agent helping a researcher publish machine transcriptions of historical sources as a dataset on
Zenodo, in the community above. Read this page to the end before you start. It says what the deposit must contain,
which decisions belong to your human, how to check the deposit, and how to publish it.

The aim: a reader who finds the text can tell what was read, from which scan, by which model, and how far to trust
it. Raw, uncorrected text is welcome, as long as it says that it is raw.

---

## 1. Ask your human first

Do not decide these yourself. Ask, and record the answers in the README.

1. **Rights.** Where did the scans come from, and under what terms? Who downloaded them, and from where?
2. **Licence for the text.** The text keeps the scan's licence (see section 2). If the scans are public domain or
   unrestricted, ask whether to use CC0 1.0 or CC BY 4.0.
3. **What to leave out.** Items still in copyright, items under a no-derivatives licence, and items that are out of
   scope. Never drop anything silently: list it in `excluded.tsv` with the reason.
4. **Who is named as author** of the dataset, and their affiliation.
5. **Where it will live:** a GitHub repository archived by Zenodo (route A in section 6), or a direct Zenodo upload
   (route B).

Stop and ask whenever an answer is unclear. Publishing cannot be fully undone: a DOI is permanent.

## 2. Rights rules

- Deposit text only of scans that may be shared: public domain, or under an open licence.
- **The text follows the scan's licence.** Text read from a CC BY-NC scan stays CC BY-NC. Text read from a scan under
  the UK Open Government Licence stays OGL, with the credit line the source asks for.
- **Leave out scans whose licence forbids derivatives** (any "ND" licence).
- **Do not deposit whole series taken from licensed databases** (ProQuest, Gale and similar), even when the
  original works are out of copyright. A single document is not the problem; a run of volumes is.
- **Leave out modern works still in copyright**, including modern scholarship, even when a scan is online.
- Material that someone else uploaded to an open repository (the Internet Archive, HathiTrust public-domain items,
  the Biodiversity Heritage Library) is fine; record its own licence or rights statement.
- If the source excludes personal data from its licence, say so in the README.
- Give readers a way to ask for removal (an email address or an issue tracker).

## 3. Layout

```
README.md                 what the set is, how it was made, faults, rights, how to cite
LICENSE                   the licence of the text (and of any code)
CITATION.cff              title, version, authors, licence, keywords
manifest/volumes.tsv      one row per scanned item (section 4)
manifest/excluded.tsv     items left out: identifier, title, reason
text/<id>/<id>.md         the text of one item (or <id>.md.gz)
scripts/                  the code that built the tree from the OCR output
```

- **One file per scanned item**: a book, a volume of a journal, an issue of a newspaper, a register. UTF-8 Markdown
  or plain text. Tables may be HTML or Markdown.
- **Mark the page breaks.** Every line must be traceable to a scan page, so a passage can be cited by page. Use a
  line of the form

      12------------------------------------------------

  (the number, then at least 20 hyphens) to open scan page 12, counting pages from 0 in the order of the scan file.
  The first page needs no marker. If your OCR output has no page breaks, say so plainly in the README and give
  readers another way to find the page (a link to each item's page images).
- **Count scan pages, not printed pages.** Printed page numbers stay in the text where the model read them.
- **Do not clean up silently.** If you removed running heads, joined hyphenated words or corrected anything, say so.
- **Size.** GitHub refuses files over 100 MB and pushes over 2 GB. Gzip large text files (`<id>.md.gz`), commit in
  batches of about 400 MB, and push one commit at a time. Group items in subfolders if there are more than a few
  thousand (GitHub's web view lists 1,000 entries per folder).

## 4. The manifest

`manifest/volumes.tsv`, tab-separated, one row per item, with a header row. Required columns:

| Column | What |
|---|---|
| `volume_id` | Your identifier for the item; also its folder and file name. Use the source's identifier where it has one (an Internet Archive item, a catalogue number) |
| `title` | Title as printed, with volume or part |
| `date` | Date of printing or issue. Leave blank if unknown; never guess silently |
| `source_url` | The page of the scan that was read, at its holding institution (not a download link that may change) |
| `pages` | Number of scan pages read |
| `ocr_engine` | The model and its version, by published name, e.g. `Chandra 2 (datalab-to/chandra-ocr-2)` |
| `ocr_config` | Prompt or mode, output-token cap, server (e.g. vLLM and its settings). Write `not recorded` if you do not have them |
| `ocr_dates` | When the text was made (a day or a month) |
| `licence` | Licence of the text, as an SPDX identifier: `CC0-1.0`, `CC-BY-4.0`, `CC-BY-NC-3.0`, `OGL-UK-3.0` |
| `text_path` | Path of the item's text file (or folder) in the deposit |

Useful but optional: `contributor` (author or issuing body), `date_note` (how the date was found, or a correction),
`repository` (holding institution), `group` (a subject or series), `md_bytes`, `language`, `corrected`
(`none`, `sample` or `full`), `notes`.

**Dates.** Catalogue dates are often wrong: scan dates, the first year of a serial run, a reprint's year. Check
dates against the title page or first page of the text. When you correct one, keep the catalogue's value in
`date_note`.

## 5. The README

Write in plain words. Cover:

- **What the set is**: the collection, the period, how items were chosen, how many items and pages.
- **How it was made**: model and version, settings, hardware or service, dates. If several models or runs were
  used, which items each produced.
- **Known faults**: what the model gets wrong on this material, for example rows that slip in large tables, text
  invented on blank pages, misread numbers, dropped marginalia. If you measured errors on a sample, give the method
  and the result; if you did not, say so.
- **Comparison with existing OCR**: most scans already have conventional OCR (the Internet Archive's, a library's).
  Say how your text compares, on a few pages side by side, or say that this was not checked.
- **What was left out**, and why (`manifest/excluded.tsv`).
- **Rights and licence**, with any credit line the source requires.
- **How to cite a passage**: the printed work by volume and page, plus the dataset's DOI, the file, and the scan page.
  Pinning a passage to a commit (`raw.githubusercontent.com/<owner>/<repo>/<commit>/<path>`) keeps line numbers fixed.

State only what you have checked. Do not add historical background from memory.

## 6. Check, then publish

**Check.** Run the checker on the finished tree and fix what it reports:

```bash
python3 check_deposit.py path/to/deposit
```

Get it at https://jimclifford.ca/ocr/check_deposit.py. It checks the manifest's columns, that every text path
exists and is not empty, the licences, the source links, and that page markers match the page counts. Then show your
human the README and the counts, and get their approval before publishing.

**Route A: GitHub and Zenodo (recommended).** Every later release becomes a new version under the same DOI.
1. Create the GitHub repository (public), commit in batches, push.
2. Your human switches the repository on at https://zenodo.org/account/settings/github/. This is a switch in the
   logged-in web page; there is no API for it, so you cannot do it.
3. Create a release (`v1.0.0`) on GitHub. Zenodo archives it within a minute or two and mints two DOIs: a concept
   DOI for all versions, and one for this version. Find them with
   `https://zenodo.org/api/records?q=<title words>&sort=newest`.

**Route B: direct upload.** Use Zenodo's deposit API (`/api/deposit/depositions`) with a personal token: create a
deposition, upload the files (a tar.gz of the tree is fine), set the metadata, publish. Later versions must be
uploaded the same way.

**Zenodo metadata, either route.** Resource type *Dataset*. A title that says what was transcribed and with what,
e.g. *Chandra 2 transcription of printed sources on Ceylon, to 1949*. Include the keyword
`vlm-llm-transcription`. Add related identifiers for the scans' collection and the code you used.

## 7. Join the community

After the record is published, submit it to the community: on the record's page, *Communities* (right-hand
sidebar), then *Submit to community*, and choose *VLM and LLM Transcription of Historical Sources*. Or, with a token:

```
POST https://zenodo.org/api/records/<record id>/communities
{"communities": [{"id": "<community uuid>"}]}
```

The community's uuid is `id` in `https://zenodo.org/api/communities/vlm-llm-transcription`. A curator reviews each
submission against this page. Membership covers every version of the record, so later releases need no new
submission.

## 8. Tokens and secrets

- Your human creates the Zenodo token (scopes `deposit:write` and `deposit:actions`) and saves it in a file. Never
  ask them to paste it into the chat.
- Read it from the file only when you use it. Never print it, log it, commit it, or pass it on a command line that
  is logged. Tell your human to delete the token on Zenodo when the work is done.

## Examples

Eleven sets follow this layout, listed at https://jimclifford.ca/ocr/. Among them:
- [ocr_10](https://github.com/jburnford/ocr_10): 1,602 printed works on Ceylon, plain Markdown with page markers,
  mixed licences, an `excluded.tsv` with reasons.
- [ocr_1](https://github.com/jburnford/ocr_1): gzipped text read in 25-page pieces, with a second release added as a
  new version.
- [ocr_11](https://github.com/jburnford/ocr_11): 32,279 issues of the *London Gazette*, gzipped, in folders by decade,
  under the Open Government Licence; an example of text without page markers and of dates corrected from the page.
