# OCR library

Landing page for the machine-read text of printed historical sources made for
[Global Ghost Acres](https://jimclifford.ca/spark-drive-archive/). Browse it at
**https://jimclifford.ca/ocr/**.

The text itself lives in numbered repositories, one per collection:

| Repository | Contents |
|---|---|
| [ocr_1](https://github.com/jburnford/ocr_1) | Global Ghost Acres sources: trade returns, directories, reference works |
| [ocr_2](https://github.com/jburnford/ocr_2) | Canada: Sessional Papers and Trade and Navigation |
| [ocr_3](https://github.com/jburnford/ocr_3) | Lloyd's Register of Shipping |
| [ocr_4](https://github.com/jburnford/ocr_4) | Cotton in India |

Each repository has a `manifest/volumes.tsv` listing every volume with its title,
date, source scan, licence and text path. The page here is built from those
manifests; `docs/all_volumes.tsv` is the combined list.

The text is raw OCR (Chandra), uncorrected. To cite a passage, link the text file
at a fixed commit with its line numbers, and give the scan page.

## Rebuild

```bash
python3 scripts/build_index.py
```

Add a new collection by adding a row to `collections.tsv`.

## Licence

The page and scripts are CC0. Each volume carries its own licence, shown in the
table and in its repository: most are CC0, the Lloyd's HECROS scans are
CC BY-SA 4.0, and a few volumes are CC BY-NC 4.0.
