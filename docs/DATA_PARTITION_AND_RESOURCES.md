# HIGGS data partition and resource estimation

**Scope (Push 03 of P1-A).** The official partition convention, a *proposed* split, storage and memory arithmetic, and a recommended processing approach for Google Colab. This is analysis only. **No dataset has been downloaded, nothing was measured, and no splitting or preprocessing code exists.** The final partition protocol and the preprocessing details are decided in P1-D and later pushes, not here.

**Sources read on 5 December 2026 (UTC).** See section 11. Nothing in this file has been checked against the data file.

## 0. Labels used for every number and statement

| Label | Meaning |
|---|---|
| **Official** | Stated on the UCI dataset page |
| **Paper** | Stated in the original paper (read as extracted web text) |
| **Source-reported** | A size or count published by a source, not measured by this project |
| **Calculated** | Exact arithmetic from the formula shown, from the counts below |
| **Estimated** | Depends on an assumption written next to it |
| **Assumed** | A planning assumption that has to be measured later |
| **Proposed** | A project decision proposal, subject to P1-D approval |

**Units.** Decimal: 1 MB = 10^6 B, 1 GB = 10^9 B. Binary: 1 MiB = 2^20 B, 1 GiB = 2^30 B. Both are given for computed sizes. 1 GiB = 1.0737 GB.

**Fixed counts used throughout** (the total is **Official** and the rest is **Calculated**): total N = 11,000,000 rows; 29 columns (1 label + 28 features, see [FEATURE_SCHEMA.md](FEATURE_SCHEMA.md)).

## 1. Official partition convention

| Question | Finding | Status |
|---|---|---|
| Total number of examples | 11,000,000 | Official (UCI); the paper also says 11 million simulated events |
| Official test partition | "The last 500,000 examples are used as a test set." | Official (UCI) |
| Remaining development partition | 11,000,000 - 500,000 = **10,500,000** | Calculated |
| Must row order be preserved? | UCI does not say whether the file is shuffled or ordered. "Last 500,000" only has meaning in file order, so **the file order must not be changed before the boundary is applied** | Official wording, requirement is Proposed |
| Does the source specify a validation set? | **No.** UCI gives only the test-set sentence. It names no validation set and no training size | Official (absence) |
| Must a validation set be chosen from the development partition? | Yes, because the source supplies none. This is a project decision | Proposed |

**What the paper says, kept separate from any dataset convention.** The paper reports its own experiment: hyperparameter tuning on 2.6 million training and 100,000 validation examples, early stopping on a 500,000-example validation set, and testing on 500,000 simulated examples (**Paper**). The sources read do not state the full training-set size or the exact split, and do not state that the paper's 500,000 test examples are the UCI "last 500,000" rows, although the matching size suggests it. These are the authors' experimental choices, not a convention of the dataset.

**One paper practice this project will not follow.** The paper standardizes inputs using statistics over the training and test data together (**Paper**). This project computes any statistic from training rows only (section 5).

## 2. Proposed split (Proposed)

| Partition | Rows | Share of 11,000,000 | Rows (0-based file index) | Rows (1-based) |
|---|---:|---:|---|---|
| Training | 10,000,000 | 90.909% | the development rows not chosen for validation | |
| Validation | 500,000 | 4.545% | chosen from 0 to 10,499,999 | |
| Test | 500,000 | 4.545% | **10,500,000 to 10,999,999** | 10,500,001 to 11,000,000 |
| Development (training + validation) | 10,500,000 | 95.455% | **0 to 10,499,999** | 1 to 10,500,000 |
| **Total** | **11,000,000** | 100% | | |

**Arithmetic checks** (all Calculated and re-verified independently): 10,000,000 + 500,000 + 500,000 = 11,000,000; the development partition 10,500,000 = 10,000,000 + 500,000; the test rows (10,500,000 to 10,999,999) share no index with development rows (0 to 10,499,999).

**Evaluation of the proposal.**

- **It keeps the official test set intact.** It uses exactly the official last 500,000 rows as test.
- **It leaves no source-given validation set to contradict.** UCI names none, so the proposal does not conflict with the source.
- **The sizes are large enough that sampling noise is small.** For a 500,000-row set the standard error of a measured proportion is at most sqrt(0.25 / 500,000) = 0.000707, i.e. 0.07 percentage points (**Calculated**, worst case p = 0.5). Differences between models smaller than a few tenths of a point need a paired comparison on the same rows. No accuracy value is claimed here.
- **It spends 4.5% of the data on validation, which is generous for a small MLP.** The paper's 500,000-row early-stopping validation size is the same, which is a coincidence of convenience and not evidence for this choice.
- **Open risk:** whether the file rows are in random order is unknown. If the last rows differ systematically from the first rows, a random validation sample would not mimic the test block. P1-D can look for row-order drift **inside the development partition only** (section 4); the test block itself stays sealed. A shift confined to the last 500,000 rows therefore cannot be detected before final evaluation. That residual risk is accepted, because inspecting the test block to choose the validation method would leak test information into a design decision.

## 3. Row-index protocol (Proposed)

1. **`row_id`** is the zero-based index of a *data* row in file order, counting after any header line. Whether the file has a header is **unverified** ([FEATURE_SCHEMA.md](FEATURE_SCHEMA.md) section 8). If a header exists it is not a row.
2. **Gate:** the number of data rows must be exactly 11,000,000. Any other count stops the pipeline.
3. **Test** = `row_id` 10,500,000 to 10,999,999. **Development** = `row_id` 0 to 10,499,999.
4. **Validation** = a set of 500,000 development `row_id`s (section 4). **Training** = the other 10,000,000 development `row_id`s.
5. Every processed record keeps its `row_id`. The partitions are stored as sorted `row_id` index files (int32 is enough, since 11,000,000 < 2^31), each with a recorded SHA-256. Counts, disjointness and the test boundary are asserted when the files are written and again when they are read.
6. The index files are the canonical record of the split. The seed is documented but is not relied on alone (section 4).

## 4. Validation selection and stratification (Proposed)

**Provisional proposal.** Draw 500,000 `row_id`s without replacement from the 10,500,000 development rows with a seeded NumPy `Generator`, sort them, and store them as the validation index file. Proposed seed: **20261205**. The training index file is the sorted complement within development.

**Why the index file, not the seed, is canonical.** NumPy does not guarantee that a `Generator` produces the same stream across versions, so the stored, checksummed index file is the reproducible artifact. The NumPy version is recorded next to it.

**Alternatives considered.**

| Method | Reproducible without a library | Reflects test-like row position | Note |
|---|---|---|---|
| Seeded random sample (provisional proposal) | Only through the stored index file | No | Standard; best if rows are in random order |
| Rank development rows by SHA-256 of (salt, `row_id`) and take the 500,000 smallest | Yes (standard hash only) | No | Removes the NumPy-version dependence; slightly more code |
| Contiguous block (`row_id` 10,000,000 to 10,499,999, just before test) | Yes | Yes | Best if the file has a time or batch order, but a poor sample if the first rows differ from the last |

The choice between these is **P1-D's decision**, made after P1-D has compared block-wise class balance and feature means within the development partition (rows 0 to 10,499,999) of the file downloaded in P1-A. No test-row label or feature statistic is used.

**Stratification: not yet decided.** The provisional proposal stays an **unstratified seeded random sample**. That is a starting point, not a conclusion that stratification is unnecessary.

- **Scale of sampling noise (Calculated, for orientation only).** *If* the positive rate were near 53%, the standard error of the positive fraction in a random 500,000-row sample would be about 0.07 percentage points (0.000706 without, and 0.000689 with, the finite-population correction for sampling from 10,500,000 rows). This only says how much such a sample would vary under that assumption.
- **Why this does not settle the question.** The 53% positive rate is the paper's statement about its data (**Paper**). It has **not** been measured on this file, and nothing is known yet about the class balance of the development partition, of the official test block, or of any other part of the file. The 53% therefore says nothing that justifies or rules out stratification.

**What P1-D inspects before it freezes the protocol: development partition only** (`row_id` 0 to 10,499,999 of the file downloaded in P1-A; all measured, none assumed here):

1. **Predefined blocks.** The development partition is divided in file order into **21 contiguous blocks of 500,000 rows** (block *k* = `row_id` 500,000·*k* to 500,000·*k* + 499,999, for *k* = 0 to 20; 21 × 500,000 = 10,500,000, **Calculated**). The blocks are fixed here, before any data is read.
2. **Class balance:** the positive rate of the whole development partition and of each block.
3. **Feature means:** the mean of each of the 28 features over the development partition and in each block.

**Not inspected:** the official test block (`row_id` 10,500,000 to 10,999,999). Its labels, feature values and any statistic of them are not computed or viewed when choosing the validation method, the stratification or the seed.

**Threshold, fixed before the data is examined (Proposed; frozen in the P1-D specification before any data is loaded, and not changed after the data is seen).** The question is whether the file order is random, so the test is against sampling noise under random order:

- **Class balance.** For each block, z = (p_block − p_dev) / sqrt(p_dev (1 − p_dev) / 500,000 × 20/21), where p_dev is the development positive rate and 20/21 is the finite-population correction. A block is **flagged** if |z| > 4.
- **Feature means.** For each block and feature, z = (m_block − m_dev) / (s_dev / sqrt(500,000) × sqrt(20/21)), with the development mean m_dev and standard deviation s_dev. A pair is **flagged** if |z| > 4.5.
- **False-alarm rate under random order** (**Calculated**, approximate, treating the tests as independent): P(|Z| > 4) = 6.3 × 10^-5, so about 0.13% that any of the 21 class-balance tests is flagged by chance; P(|Z| > 4.5) = 6.8 × 10^-6, so about 0.40% for the 21 × 28 = 588 feature tests.

**How to read the result.**

- **No flag:** no row-order drift was detected under the predefined thresholds. This does not prove that the row order is random or that distribution shift is absent. The provisional proposal (an unstratified seeded random sample) then stands unless P1-D records another reason to change it.
- **Any flag:** the result provides evidence of a possible row-order effect. P1-D records the affected blocks and features and investigates before selecting the validation method, then chooses among the methods in the table above and states why. The investigation and the choice use the development partition only and do **not** look at the test block.

**Limit of stratifying by label.** Stratification by label alone fixes only the class proportions in the validation sample. It cannot repair a difference in feature distributions. If P1-D finds feature drift across the development blocks, a random validation sample (stratified or not) averages over that drift, and other selection methods (for example the contiguous block in the table above) have to be weighed.

**Decision and sequence.** This follows the order in ROADMAP.md: P1-A downloads the file (after owner approval) and records its checksum and row and column counts; **P1-D** runs the development-only inspection above against the predefined blocks and thresholds, then **freezes the validation protocol** (selection method, whether to stratify, seed and the resulting index files) in its specification; **P1-E** implements that frozen protocol, produces the published dataset statistics, and does not reopen the decision. The last 500,000 rows stay sealed until final model evaluation (section 5).

## 5. Leakage prevention (Proposed rules)

1. Test rows are never part of training, validation, normalization statistics, calibration, hyperparameter tuning, early stopping or model selection.
2. Normalization means and standard deviations are computed from **training rows only**.
3. Quantization calibration data (a later phase) comes from training or validation rows, never from test.
4. Model selection and early stopping use validation only.
5. The test set is scored once per final model, after all choices are frozen. Its results are labelled as test results.
6. Index files are checked for exact sizes, sortedness, no duplicates, and an empty intersection between every pair of partitions, before any training.
7. The processed test array is written once and not opened by training code. Later tests assert that no code path computes a statistic over test rows.
8. **Sealed test partition.** The last 500,000 rows stay sealed until final model evaluation. Before then, the only operations on them are the whole-file row count and checksum (P1-A) and their conversion to the stored format with training-derived transforms (P1-E). No label count, class balance, feature statistic, plot or sample of test rows is computed or viewed. The dataset statistics published in P1-E cover the development partition only.

## 6. Storage calculations

### 6.1 Compressed download and source file (A and B)

| Quantity | Value | Status |
|---|---|---|
| UCI download page | "Download (2.6 GB)" for `HIGGS.csv.gz` | Source-reported; the unit is not defined (GB or GiB) |
| TensorFlow Datasets catalogue, download size | 2.62 GiB = 2.62 x 1.0737 = **2.813 GB** | Source-reported by a secondary source |
| Directory listing on paper author P. Baldi's UCI web server | `HIGGS.csv.gz` "2.6G" | Source-reported by a secondary source; probably binary |
| Archive actually served by UCI (`higgs.zip`) | **Not verified.** A HEAD request returned no size header | Unverified |

Planning size for the download: **about 2.6 to 2.8 GB (2.4 to 2.6 GiB)**, with the TensorFlow Datasets figure of 2.813 GB used as the cautious upper value. The real size is measured at download time.

**Decompressed CSV (B): no source publishes it.** TensorFlow Datasets lists a "dataset size" of 6.88 GiB, but that is TensorFlow's own serialized format (float64 features, float32 label, per-record overhead). It is **not** the CSV size and is not used. The CSV size is therefore **Estimated** from the number of characters per field:

bytes per row = 29 fields x L + 28 commas + 1 newline; file size = 11,000,000 x bytes per row

| Assumed L (bytes per numeric field) | Bytes per row | File size (GB) | File size (GiB) |
|---:|---:|---:|---:|
| 8 | 261 | 2.871 | 2.674 |
| 12 | 377 | 4.147 | 3.862 |
| 18 | 551 | 6.061 | 5.645 |
| 26 | 783 | 8.613 | 8.021 |

These rows are **Estimated** and the true value is unknown until the file is read (P1-E measures it). To size temporary disk, assume the worst case: 2.813 GB compressed + 8.613 GB decompressed = **about 11.4 GB** (**Assumed upper bound**). Streaming the decompression through the converter (section 9) avoids writing the CSV at all.

### 6.2 In-memory and stored arrays (C to G), all Calculated

| Item | Formula | Bytes | GB | GiB |
|---|---|---:|---:|---:|
| float32, features only, all rows | 11,000,000 x 28 x 4 | 1,232,000,000 | 1.232 | 1.1474 |
| float32, label + features (29 cols) | 11,000,000 x 29 x 4 | 1,276,000,000 | 1.276 | 1.1884 |
| float64, features only, all rows | 11,000,000 x 28 x 8 | 2,464,000,000 | 2.464 | 2.2948 |
| float64, label + features (29 cols) | 11,000,000 x 29 x 8 | 2,552,000,000 | 2.552 | 2.3767 |
| float32 features + uint8 label | 11,000,000 x (28 x 4 + 1) | 1,243,000,000 | 1.243 | 1.1576 |
| Training features, float32 | 10,000,000 x 28 x 4 | 1,120,000,000 | 1.120 | 1.0431 |
| Training labels, uint8 | 10,000,000 x 1 | 10,000,000 | 0.010 | 0.0093 |
| Validation features, float32 | 500,000 x 28 x 4 | 56,000,000 | 0.056 | 0.0522 |
| Validation labels, uint8 | 500,000 x 1 | 500,000 | 0.0005 | 0.0005 |
| Test features, float32 | 500,000 x 28 x 4 | 56,000,000 | 0.056 | 0.0522 |
| Test labels, uint8 | 500,000 x 1 | 500,000 | 0.0005 | 0.0005 |
| Training + validation features, float32 | 10,500,000 x 28 x 4 | 1,176,000,000 | 1.176 | 1.0952 |
| Row-index files, int32 (train / val / test) | 10,000,000 x 4 / 500,000 x 4 / 500,000 x 4 | 40,000,000 / 2,000,000 / 2,000,000 | 0.040 / 0.002 / 0.002 | 0.0373 / 0.0019 / 0.0019 |

The processed training and validation data (G) as float32 features, uint8 labels and int32 indices is therefore about **1.1 GB (1.0 GiB)** for training plus 0.06 GB for validation. Overhead from file formats (headers, alignment, compression metadata) is **Estimated** at a few percent or less for plain array files and is not measured. A standardized copy has the same size as the raw float32 copy.

For context only: the same server (section 11, item 4) also lists a `HIGGS.h5` of "1.2G", which is close to a 29-column float32 array (1.19 GiB). That is a similarity of size only. The contents and dtype of that file are not verified, and it is not used.

### 6.3 Checkpoints (H)

Parameters for the **provisional** architectures in `web/data/model-configs.json` (frozen only in P2): parameters = sum over layers of (inputs x outputs + outputs).

| Model | Layer widths | Parameters (Calculated) | float32 weights | Weights + 2 optimizer slots (Assumed Adam) |
|---|---|---:|---:|---:|
| Small | 28, 64, 64, 2 | 6,146 | 24.6 KB | about 74 KB |
| Medium | 28, 256, 256, 128, 2 | 106,370 | 425.5 KB | about 1.28 MB |
| Large | 28, 512, 512, 512, 256, 2 | 672,002 | 2.69 MB | about 8.06 MB |

The optimizer factor of 3 (one weight copy plus two slots) is an **Assumption** for Adam, and framework metadata adds an unmeasured overhead. Even with generous overhead and a checkpoint every epoch, checkpoint storage is **orders of magnitude smaller than the dataset**. It is not the constraint. What matters is writing checkpoints to storage that survives a runtime reset (section 8).

## 7. RAM calculations

All **Estimated** from the formulas shown. Peak figures include assumed overheads that must be measured before they are relied on.

| Approach | Resident array size (Calculated) | Estimated peak | Verdict |
|---|---|---|---|
| Load the full CSV into pandas (float64, 29 cols) | 2.552 GB (2.377 GiB) | 2x to 3x during parsing = 5.1 to 7.7 GB (4.8 to 7.1 GiB). The 2x to 3x multiplier is **Assumed**, not measured | Risky on small hosts. Not recommended |
| float32 NumPy array, features only | 1.232 GB (1.147 GiB) | The same, plus the size of the chunk being converted | Fits comfortably if the host has a few GiB free |
| float32 NumPy array, 29 cols | 1.276 GB (1.188 GiB) | As above | Same |
| float64 NumPy array, 29 cols | 2.552 GB (2.377 GiB) | 3.828 GB (3.565 GiB) if converted from float64 to float32 in one step (2.552 + 1.276) | Avoid; no precision gain is needed for 28 inputs |
| Chunked CSV (500,000-row chunks, 22 chunks) | 116 MB per chunk as float64 29 cols; 56 MB as float32 features | A few hundred MB including text and parser buffers (**Assumed**) | Robust; memory independent of file size |
| Memory-mapped float32 file | 1.232 GB on disk; RAM use bounded by what the operating system caches | Bounded by free RAM; sequential reads are cheap | Robust; random access depends on disk speed |
| `tf.data` from an in-memory float32 array | 1.12 GB for training features | Plus batches and shuffle buffers | Works if the array is passed in pieces; see the caution below |
| `tf.data` reading shard files | One shard in RAM at a time (for example 1,000,000 rows = 112 MB features) | Prefetch depth times shard size | Robust |

**Caution to test, not to assume.** Passing one very large NumPy array directly into `tf.data.Dataset.from_tensor_slices` embeds it in the graph, and there is a known size limit on a serialized graph (about 2 GB). The training features alone are 1.12 GB, so a second copy or an extra tensor could approach it. This is recalled from TensorFlow behaviour and has **not** been tested here. Shard files or a generator avoid the question.

**Batch size and per-step cost.** One example is 28 x 4 = 112 bytes, so a batch of 1,024 is 114,688 bytes, 8,192 is 917,504 bytes and 65,536 is 7,340,032 bytes (**Calculated**). Memory per batch is never the problem. Steps per epoch over 10,000,000 training rows (**Calculated**):

| Batch size | Steps per epoch (drop remainder / keep remainder) |
|---:|---:|
| 1,024 | 9,765 / 9,766 |
| 8,192 | 1,220 / 1,221 |
| 65,536 | 152 / 153 |

## 8. Colab feasibility

**No Colab RAM, disk, TPU type or quota is assumed here.** The amounts available differ between runtimes, accounts and days, and are not known without a test. P1-B records them. This file states what the project would *need*, and the approach is chosen from the measured values.

| Topic | What is known | What is not known (to be tested) |
|---|---|---|
| Host RAM | The float32 working set is about 1.2 GiB, and a chunked pipeline needs a few hundred MB | How much RAM the runtime offers at the time |
| Temporary disk | Worst-case need of about 11.4 GB if the CSV is written out (section 6.1), or about 3 GB plus 1.3 GB processed if it is streamed | The free space on the runtime disk |
| Google Drive | Persists across runtimes. Suitable for the processed shards (about 1.3 GB), index files and checkpoints | Drive's read speed for many files, and its quota |
| Transfer overhead | The download is about 2.6 GB each time the raw file is fetched. Copying about 1.3 GB of processed shards from Drive to the runtime disk at the start of a session is cheaper than re-processing | Download and copy times |
| Checkpoint storage | Tiny (section 6.3), written to Drive or Cloud Storage during training so a runtime reset loses at most one interval | Write latency |
| TPU input pipeline | The model is small, so compute per step is small and the input path can dominate. Large batches, a cached or in-memory dataset and shard files reduce overhead | Whether the runtime's TPU can read local files or needs data in cloud storage (setups differ), host-to-device throughput, and TPU availability and quota |
| Local laptop | Is **not** needed to download, store or process HIGGS. All of it runs in Colab | Nothing |

## 9. Recommended processing architecture (Proposed, details deferred to P1-D and P1-E)

1. **Measure first (P1-B):** record host RAM, free disk and TPU availability in the runtime. Choose among the options below from those numbers.
2. **Download inside Colab**, not on the laptop. Verify and record the SHA-256 and size of the archive.
3. **Stream, do not load.** Read the gzip file in 500,000-row chunks (about 22 chunks), convert to float32 (labels to uint8), write float32 shard files in file order (for example 1,000,000 rows each) while counting rows and recording each shard's checksum. This keeps peak memory at hundreds of MB and never needs the full CSV on disk.
4. **Apply the row-index protocol** (section 3) to produce the three index files and assert sizes, sortedness and disjointness.
5. **Compute normalization statistics from training rows only**, in a streaming pass over the training indices. The exact transform and storage format are fixed in P1-D, not here.
6. **Persist the processed shards, index files and manifest to Google Drive** (about 1.3 GB), with checksums committed to Git as small manifests. Raw and processed data are never committed.
7. **At the start of each session** copy the shards to the runtime's local disk, verify the checksums, then build the `tf.data` input from shard files or in-memory slices.
8. **Fallback order if RAM is low:** chunked or sharded reads, then memory-mapped arrays. Do not use a full pandas load.

The file format for shards (NumPy arrays or TFRecord) is left open for P1-D.

## 10. Assumptions and uncertainties

- **The decompressed CSV size is unknown.** Only an estimate range (2.9 to 8.6 GB) exists, and it is not a measurement.
- **The unit of UCI's "2.6 GB" is unclear.** The secondary sources point to a binary size of about 2.62 GiB. The size of the `higgs.zip` that UCI serves is unverified.
- **Row order and shuffling are unknown.** The test block is "the last 500,000", and whether earlier rows resemble it is not known. By design it stays unknown until final evaluation, because the test block is sealed (section 5, rule 8); P1-D checks for drift within the development partition only.
- **The header row and delimiter are unverified** ([FEATURE_SCHEMA.md](FEATURE_SCHEMA.md) section 8). The row-index protocol is defined to survive a header.
- **The paper's 53% positive rate is the paper's statement,** not a measured value. The paper's test set is not confirmed to be the same rows as the UCI test set.
- **The pandas 2x to 3x peak, the Adam factor of 3 and the format overhead are assumptions.** None was measured.
- **The `from_tensor_slices` graph limit and Colab's TPU data-access rules are recalled, not tested.**
- **No Colab RAM, disk or TPU figure is assumed or claimed.**
- **The split is a proposal.** The validation method, the seed and the shard format are decided in P1-D.

## 11. Source references

All read on 5 December 2026 (UTC).

1. UCI Machine Learning Repository, HIGGS (instances, "last 500,000 examples are used as a test set", download size, no validation set): <https://archive.ics.uci.edu/dataset/280/higgs>
2. Baldi, P., Sadowski, P., & Whiteson, D. (2014), *Nature Communications* 5, 4308 (event counts, class balance, tuning, early-stopping and test sizes, standardization): <https://doi.org/10.1038/ncomms5308> and preprint <https://arxiv.org/abs/1402.4735>
3. TensorFlow Datasets catalogue, `higgs` (download size 2.62 GiB, 11,000,000 examples; its 6.88 GiB dataset size is TensorFlow's own format): <https://www.tensorflow.org/datasets/catalog/higgs>
4. Directory listing of paper author P. Baldi's UCI web server (`HIGGS.csv.gz` 2.6G, `HIGGS.h5` 1.2G): <https://www.igb.uci.edu/~pfbaldi/physics/data/higgs>
5. Provisional model widths: `web/data/model-configs.json` in this repository.

Provenance, licence and the download link are in [DATASET.md](DATASET.md). The column schema is in [FEATURE_SCHEMA.md](FEATURE_SCHEMA.md).
