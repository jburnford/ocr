# OCR library

Landing page for the machine-read text of printed historical sources made for
[Global Ghost Acres](https://jimclifford.ca/spark-drive-archive/). Browse it at
**https://jimclifford.ca/ocr/**.

The text itself lives in numbered repositories, one per collection:

| Repository | Contents | DOI (all versions) |
|---|---|---|
| [ocr_1](https://github.com/jburnford/ocr_1) | Global Ghost Acres sources: trade returns, consular reports, directories, reference works | [10.5281/zenodo.25306644](https://doi.org/10.5281/zenodo.25306644) |
| [ocr_2](https://github.com/jburnford/ocr_2) | Canada: Sessional Papers and Trade and Navigation | [10.5281/zenodo.25306675](https://doi.org/10.5281/zenodo.25306675) |
| [ocr_3](https://github.com/jburnford/ocr_3) | Lloyd's Register of Shipping | [10.5281/zenodo.25306677](https://doi.org/10.5281/zenodo.25306677) |
| [ocr_4](https://github.com/jburnford/ocr_4) | Cotton in India | [10.5281/zenodo.25306681](https://doi.org/10.5281/zenodo.25306681) |
| [ocr_5](https://github.com/jburnford/ocr_5) | Encyclopaedia Britannica, first to eighth editions, 1771–1860 | [10.5281/zenodo.25306723](https://doi.org/10.5281/zenodo.25306723) |
| [ocr_6](https://github.com/jburnford/ocr_6) | Colonial Office List, 1867–1966 (Infinity-Parser and Chandra) | [10.5281/zenodo.25306725](https://doi.org/10.5281/zenodo.25306725) |
| [ocr_7](https://github.com/jburnford/ocr_7) | India Office List, 1861–1947 (British Library) | [10.5281/zenodo.25306899](https://doi.org/10.5281/zenodo.25306899) |
| [ocr_8](https://github.com/jburnford/ocr_8) | Philosophical Transactions of the Royal Society, 1665–1869 (olmOCR) | [10.5281/zenodo.25307130](https://doi.org/10.5281/zenodo.25307130) |
| [ocr_9](https://github.com/jburnford/ocr_9) | The Tropical Agriculturist, Colombo, 1881–1945 | [10.5281/zenodo.25307335](https://doi.org/10.5281/zenodo.25307335) |
| [ocr_10](https://github.com/jburnford/ocr_10) | Printed sources on Ceylon, to 1949 | [10.5281/zenodo.25334396](https://doi.org/10.5281/zenodo.25334396) |
| [ocr_11](https://github.com/jburnford/ocr_11) | The London Gazette, 1665–1960 (every issue) | [10.5281/zenodo.25348656](https://doi.org/10.5281/zenodo.25348656) |

Each repository has a `manifest/volumes.tsv` listing every volume with its title,
date, source scan, licence and text path. The page here is built from those
manifests; `docs/all_volumes.tsv` is the combined list.

Each release is archived on Zenodo with a DOI (listed on the landing page; the "all versions" DOI resolves to the latest release).

The text is raw OCR (Chandra 2; Infinity-Parser2-Pro for the Colonial Office Lists; olmOCR for the Philosophical Transactions), uncorrected. To cite a passage, link the text file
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
