# Data files

Everything the site reads lives here, in JSON, validated against `../../schemas/`. `manifest.json` is the index. The loader requests only entries with `"available": true`, so a result that does not exist yet never produces a failed request.

| Manifest id | Contract (schema) | File | State |
|---|---|---|---|
| `project_status` | `project-status` | `project-status.json` | available (hand-written, owner-maintained) |
| `model_architectures` | `model-architectures` | `model-configs.json` | available (provisional until P2-A) |
| `hardware_reference` | `hardware-benchmarks`, group `reference` | `reference-mnist.json` | available (quoted from the pinned reference commit) |
| `dataset_statistics` | `dataset-statistics` | `results/dataset-statistics.json` | not produced (P1-E) |
| `training_results` | `training-results` | `results/training-results.json` | not produced (P2) |
| `quantization_results` | `quantization-results` | `results/quantization-results.json` | not produced (P3-D) |
| `hardware_benchmarks` | `hardware-benchmarks`, group `this_project` | `results/hardware-benchmarks.json` | not produced (P4 to P6) |
| `verification_results` | `verification-results` | `results/verification-results.json` | not produced |
| `artifact_provenance` | `artifact-provenance` | `results/artifact-provenance.json` | not produced |

There is no `results/` directory yet, on purpose.

Rules enforced by `tests/web/test_contracts.py`:

- a `missing` quantity has `value: null` and a reason; nothing is ever zero by default;
- `measured` needs an artifact; `reference` needs a source with a 40-hex commit; `derived` needs a formula; `estimated` needs a basis;
- the `this_project` group may not contain `reference` values, so quoted figures cannot be mistaken for this project's results;
- a verification `pass` needs a measured mismatch count of zero; a phase marked `complete` needs evidence;
- no file may exist for a dataset the manifest calls unavailable.

`project-status.json` is written by hand from verified evidence. The day number and every status are the owner's records. They are not computed from the date. Progress counts completed phases only (1 of 10 as of 5 December 2026); published pushes inside a phase do not change it.

The dataset facts shown in the dataset explorer (provenance, licence, label mapping, source-reported counts, provisional partition, derived and estimated storage) are static text in `../index.html`, taken from the documents in `../../docs/`. They are not a data file. `dataset_statistics` stays unavailable until P1-E measures the downloaded data.
