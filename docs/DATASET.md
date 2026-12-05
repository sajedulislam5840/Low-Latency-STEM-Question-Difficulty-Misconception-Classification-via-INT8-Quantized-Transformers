# HIGGS dataset: provenance

**Scope of this file (Push 01 of P1-A).** Source, creators, citations, licence and official download location only. The column schema lives in [FEATURE_SCHEMA.md](FEATURE_SCHEMA.md) (Push 02), and the partition convention and resource estimates in [DATA_PARTITION_AND_RESOURCES.md](DATA_PARTITION_AND_RESOURCES.md) (Push 03). Everything else measured or specified about the data is listed in section 9 as **pending**. Nothing has been downloaded; no dataset file exists in this repository and raw data will never be committed to it.

**Verification date:** 4 December 2026 (UTC). Sources were read on that date; pages can change afterwards.

**Convention.** "Source-declared" means a statement made by the source and read by us, not something we measured. Measured values will be added only after the dataset is downloaded and checked in a later P1-A push.

## 1. Introduction

HIGGS is a binary classification dataset of simulated particle-collision events. The task is to distinguish a signal process that produces Higgs bosons from a background process that does not (UCI abstract, paraphrased). The events are produced by Monte Carlo simulation, not recorded from a detector.

Source-declared size and shape (not measured here): 11,000,000 instances, 28 features (21 low-level kinematic properties and 7 high-level features derived from them), real-valued, task type classification, no missing values.

## 2. Scientific background

The dataset accompanies a study that asks whether deep neural networks can learn to separate signal from background in high-energy physics without relying on hand-engineered high-level features. The original paper reports Bayesian decision trees and five-layer neural networks as benchmarks. The Nature Communications article states that the 11 million simulated events are available from the UCI Machine Learning Repository.

This project uses HIGGS only as a realistic, large-scale input for a small MLP whose INT8 inference is benchmarked on custom RISC-V hardware. It makes no claim about physics results.

## 3. Official source

| | |
|---|---|
| Official name | HIGGS |
| Host | UCI Machine Learning Repository, dataset ID 280 |
| Canonical page | <https://archive.ics.uci.edu/dataset/280/higgs> |
| Dataset DOI | [10.24432/C5V312](https://doi.org/10.24432/C5V312) (resolves to the canonical page; checked 4 December 2026) |
| Subject area (UCI) | Physics and Chemistry |
| Donation date (UCI page) | 2 November 2014 as displayed (shown as 2/11/2014) |

## 4. Creators

- **Dataset creator listed by the UCI Repository and DataCite:** Daniel Whiteson (one name only). DataCite lists the publisher as "UCI Machine Learning Repository" and the publication year as 2014.
- **Authors of the original paper:** Pierre Baldi, Peter Sadowski and Daniel Whiteson (section 5). The dataset record does not list Baldi or Sadowski as creators. This file follows the dataset record for dataset attribution and the paper for paper attribution; it does not merge them.

## 5. Original research publication

| | |
|---|---|
| Title | Searching for exotic particles in high-energy physics with deep learning |
| Authors | Pierre Baldi, Peter Sadowski, Daniel Whiteson |
| Journal | Nature Communications, volume 5, article 4308 |
| Published online | 2 July 2014 (Crossref) |
| Year | 2014 |
| DOI | [10.1038/ncomms5308](https://doi.org/10.1038/ncomms5308) (resolves to <https://www.nature.com/articles/ncomms5308>) |
| Preprint | arXiv:[1402.4735](https://arxiv.org/abs/1402.4735) |

UCI links the introductory paper through the arXiv preprint and gives no paper DOI. The DOI above comes from Crossref and the arXiv record, and both agree.

## 6. Citations

The dataset and the paper are separate works and are cited separately.

**Dataset citation** (APA, as given by the UCI page):

> Whiteson, D. (2014). HIGGS [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5V312.

**Paper citation** (formatted by this project from the Crossref record; the journal does not supply this string):

> Baldi, P., Sadowski, P., & Whiteson, D. (2014). Searching for exotic particles in high-energy physics with deep learning. *Nature Communications*, 5, 4308. https://doi.org/10.1038/ncomms5308

Reports and the website from this project cite the dataset using the dataset citation when they use the data, and cite the paper when they refer to its method or results.

## 7. Licence and attribution

- **Licence stated by UCI:** Creative Commons Attribution 4.0 International (CC BY 4.0). UCI describes this as allowing sharing and adaptation of the dataset for any purpose, provided appropriate credit is given.
- **Licence text:** <https://creativecommons.org/licenses/by/4.0/legalcode.en>. The human-readable deed is a summary only; the legal code governs.
- **Attribution requirements (CC BY 4.0):** give appropriate credit (creator, a link to the material), link to the licence, indicate whether changes were made, and do not suggest the licensor endorses this project or its use. No additional restrictions may be applied. The material is provided without warranties, and other rights such as publicity or privacy may still apply.
- **Redistribution:** CC BY 4.0 permits it, including of modified versions, with the conditions above. **Policy of this repository regardless:** the raw or preprocessed data files are not committed here. Derived artefacts (for example model weights or aggregate results) will state that they derive from HIGGS and cite section 6.
- **Limitations of this verification:**
  - The licence statement rests on the UCI web page alone. The UCI JSON API has no licence field and the DataCite record has an empty rights list, so no second machine-readable source independently confirms it. This is an absence of metadata, not a conflicting licence declaration. The owner accepted the official UCI dataset page as sufficient evidence of the dataset licence (Push 01 review, 5 December 2026).
  - The licence of the paper itself was **not** verified. The licence above applies to the dataset only.
  - No separate usage restriction or attribution wording beyond the above was found on the UCI record.

## 8. Official download

| | |
|---|---|
| Archive URL | <https://archive.ics.uci.edu/static/public/280/higgs.zip> |
| Contents listed by UCI | `HIGGS.csv.gz` |
| Size stated by UCI | 2.6 GB (page text; not measured) |
| Alternative offered by UCI | the `ucimlrepo` Python package, `fetch_ucirepo(id=280)` |
| Link check | A HEAD request to the archive URL returned HTTP 200 on 4 December 2026. The response carried no size or content-type header, so size and archive layout are unverified. |
| Download status | **Not downloaded.** Download needs separate owner approval in a later P1-A push. |

## 9. Pending (not established by this file)

| Item | Status |
|---|---|
| Feature schema (names, order, label definition) | **Documented from the sources in [FEATURE_SCHEMA.md](FEATURE_SCHEMA.md) (Push 02), not yet checked against the data file.** Per-feature types, the header row and the numeric encodings stay unverified there |
| Dataset partition protocol (train, validation, test) | **Official convention documented, split proposed, not final.** UCI: the last 500,000 examples are the test set; it names no validation set. See [DATA_PARTITION_AND_RESOURCES.md](DATA_PARTITION_AND_RESOURCES.md) (Push 03). The final protocol is decided in P1-D |
| Storage and RAM requirements | **Calculated and estimated, not measured.** Formulas, units and assumptions are in [DATA_PARTITION_AND_RESOURCES.md](DATA_PARTITION_AND_RESOURCES.md) (Push 03). Real sizes are measured after download |
| Preprocessing specification | **Pending** |
| Download integrity (size and checksum of the downloaded archive and file) | **Pending** |
| Measured dataset statistics (row and column counts, class balance, ranges) | **Pending** |

## 10. Verified source references

All read on 4 December 2026 (UTC).

1. UCI Machine Learning Repository, HIGGS: <https://archive.ics.uci.edu/dataset/280/higgs>
2. Dataset DOI: <https://doi.org/10.24432/C5V312>
3. DataCite record for the dataset DOI (creator, publisher, year, empty rights list): <https://api.datacite.org/dois/10.24432/c5v312>
4. Paper, Nature Communications: <https://www.nature.com/articles/ncomms5308>
5. Paper DOI metadata, Crossref: <https://api.crossref.org/works/10.1038/ncomms5308>
6. Preprint, arXiv: <https://arxiv.org/abs/1402.4735>
7. CC BY 4.0 deed: <https://creativecommons.org/licenses/by/4.0/>
8. CC BY 4.0 legal code: <https://creativecommons.org/licenses/by/4.0/legalcode.en>
9. Official download archive (link checked, not downloaded): <https://archive.ics.uci.edu/static/public/280/higgs.zip>
