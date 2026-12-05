# Roadmap

30-day plan for the RISC-V INT8 Accelerator Benchmark (repository `riscv-int8-benchmark`). Overview and motivation are in [README.md](README.md). Completed work is recorded only in [PROGRESS.md](PROGRESS.md).

Day 01 is 1 December 2026, so Day 30 is 30 December 2026. The plan is indexed by day number. Daily availability is not confirmed, so slips are recorded in PROGRESS.md and later phases are not silently compressed.

## How to read this plan

**Status values:** `Not started` · `In progress` · `Done` (shown as `Complete` with a date in the phase overview). A sub-phase is `Done` only when its completion gate has passed and the evidence is recorded in PROGRESS.md.

**Sub-phase format.** Every sub-phase lists: Objective, Tasks, Deliverables, Dependencies, Verification, Completion gate.

**Working rules.**

- One sub-phase at a time. The owner approves before the next one starts.
- No result is written anywhere (README, website, report) before it has been measured, and every result carries the command that produced it.
- No remote writes, repository creation, dataset download or training happens without being listed in an approved sub-phase.
- The existing hardware repository is never modified. Any adaptation is made in this repository.
- Scope is frozen to what is listed here. Additions are recorded as change requests in PROGRESS.md.

## Fixed technical constraints

| ID | Constraint |
|---|---|
| C1 | SIMD packing applies to the **input (dot-product) dimension**. Every layer's input width must be a multiple of 4. Output widths have no such requirement, so a 2-neuron output layer is not padded. |
| C2 | The firmware provides **configurable multi-layer MLP inference within supported layer dimensions and available memory**. It is not hard-coded to one network. Unsupported dimensions or models that do not fit are rejected with a clear error. |
| C3 | Weights are stored **once**, in the packed layout. The scalar path reads the same blob. No duplicate scalar and packed copies. |
| C4 | **TPU is the primary training target.** A failed TPU test or run stops the project for an owner decision. There is no automatic switch to GPU. |
| C5 | The earlier 4.47x speed-up is **not assumed** to reproduce on new workloads. |
| C6 | Hypotheses H1 to H4 are **tested, not treated as results**. Unsupported and inconclusive outcomes are reported. |
| C7 | **Scalability across three sizes is claimed only if all three are evaluated.** Otherwise the work is reported as a Medium-only case study and H1 to H3 as untested. |
| C8 | Cycle counts are **measured**. Wall-clock latency is **estimated** (cycles divided by an estimated frequency) and is always labelled as an estimate. |

## Milestones

| Level | Content | Where |
|---|---|---|
| **Mandatory M1** | The **Medium** MLP end-to-end: TPU training, FP32 evaluation, INT8 quantization, integer reference, bit-exact scalar and SIMD firmware, cycle measurements, browser export. | P2 to P6, P7 |
| Extended E1 | **Small** and **Large** models through the same pipeline. | P2 to P6 |
| Extended E2 | Additional training seeds. | P2 |

Every phase handles Medium first. Extended work proceeds only after the Medium step of that phase has passed its gate.

**Quota rule.** Extended work is subject to available TPU quota and runtime. If quota or runtime is insufficient for any milestone, stop and report with the numbers. The owner then decides the scope. Scope is not reduced silently.

## Hypotheses to test

| ID | Hypothesis | Tested in |
|---|---|---|
| H1 | Cycle speed-up depends on model size, because fixed per-layer overhead is a different share of the runtime for different sizes. | P6-B, P6-E |
| H2 | Cycle speed-up changes with memory wait states, by a different amount per model size. | P6-B, P6-E |
| H3 | The Large model's INT8 weights (about 654.5 KiB) are close to the 1 MiB RAM region in the previous project's PicoRV32 linker script, so capacity may limit what runs without a larger memory map. | P4-E, P6-C |
| H4 | For a given pair of processor configurations, the clock-frequency ratio is a property of the hardware and is the same for every model size. The question is how this fixed frequency penalty changes the estimated end-to-end latency gain relative to the cycle speed-up. | P6-D, P6-E |

Definitions (cycle counts are measured, frequencies are estimates from place-and-route):

```
Cycle speedup = scalar_cycles / simd_cycles

Estimated time speedup =
  (scalar_cycles / scalar_frequency) / (simd_cycles / simd_frequency)
  = Cycle speedup x (simd_frequency / scalar_frequency)
```

H4 notes: the frequency ratio is measured once per processor configuration pair and applied to all models. The unit gains in estimated time for a model only if its cycle speed-up exceeds `scalar_frequency / simd_frequency`. Model size enters only through the measured cycle speed-up. A change of processor configuration (for example a larger memory map for Large) is a different configuration and is measured separately. The project does not assume the frequency penalty depends on model size.

## Reproducibility classes

| Class | Meaning | Verified in |
|---|---|---|
| R1 | Bit-exact integer and RTL verification: integer reference, scalar firmware, SIMD firmware and browser integer inference agree exactly on every layer of every frozen vector. | P3-C, P4-D, P5-C, P7-C |
| R2 | Deterministic cycle counts: for a fixed binary, RTL configuration and input, cycle counts repeat exactly. Compiler, flags, memory configuration and tool versions are pinned. | P4-E, P5-D, P6-B |
| R3 | Floating-point training reproducibility within documented numerical tolerances. Training is not expected to be bit-exact. Tolerances are written before comparison. | P2-C, P2-D |

**Environment and versions.** Versions are recorded when first used and embedded in every results file; none are guessed in advance. Python, TensorFlow/Keras, NumPy, Colab runtime and accelerator type are recorded in P1-B. Toolchain, simulator and synthesis versions are recorded in P1-C and P4-A, starting from the versions the reference repository pins (listed in PROVENANCE.md). Dependency locks and a versions record live in `environment/`.

## Website plan by section

Scaffolding begins in P0.2. Website data is updated throughout the project. Each phase gate below includes "website data updated" where it produces data.

| # | Section | Data from | Final in |
|---|---|---|---|
| 1 | Project overview and RISC-V motivation | Documentation | P0.2 |
| 2 | Dataset statistics and feature visualization | P1-E | P7 |
| 3 | TPU training dashboard (accuracy and loss versus epoch, validation metrics, ROC-AUC, training duration, runtime and device information) | P2-B, P2-C | P7 |
| 4 | Interactive MLP architecture explorer | P2-A | P7 |
| 5 | FP32 versus INT8 comparison | P3-D | P7 |
| 6 | Interactive four-lane SIMD MAC playground | P5-A, P5-C | P7 |
| 7 | Hardware benchmark dashboard | P4-E, P5-D, P6 | P7 |
| 8 | Actual trained-model inference playground | P3-E (export), P7-C | P7 |
| 9 | Development timeline and phase status | PROGRESS.md and this file | P0.2, throughout |
| 10 | Technical report and source links | P8, P9 | P9 |

Rules: all numerical results originate from verified experiment artifacts; browser inference is a software demonstration, not execution on physical RISC-V hardware; estimated quantities are labelled as estimates.

## Phase overview

| Phase | Days | Dates | Focus | Status |
|---|---|---|---|---|
| P0 | 01-02 | 1-2 Dec | Cleanup and documentation | Complete — 1 December 2026 |
| P1 | 03-05 | 3-5 Dec | Dataset and environment verification | In progress (P1-A in progress; P1-B to P1-E not started) |
| P2 | 06-10 | 6-10 Dec | TPU training and FP32 evaluation | Not started |
| P3 | 11-13 | 11-13 Dec | INT8 quantization and verification | Not started |
| P4 | 14-17 | 14-17 Dec | Generalized scalar inference engine | Not started |
| P5 | 18-20 | 18-20 Dec | Custom SIMD integration | Not started |
| P6 | 21-24 | 21-24 Dec | Hardware performance experiments | Not started |
| P7 | 25-26 | 25-26 Dec | Website finalization and deployment | Not started |
| P8 | 27-29 | 27-29 Dec | Technical report | Not started |
| P9 | 30 | 30 Dec | Final release | Not started |

---

# P0: Cleanup and documentation (Days 01-02)

### P0.1-A Read-only audit of the earlier project
- **Objective:** Establish exactly what exists before changing anything.
- **Tasks:** Inspect Git state, remotes, tracked and untracked files; identify reusable and obsolete parts; compare new-repository and reset options.
- **Deliverables:** Audit report.
- **Dependencies:** None.
- **Verification:** Authoritative clone HEAD equals remote HEAD; no file in any repository changed.
- **Completion gate:** Owner reviewed the report and recorded decisions D1 to D5 (D1 was later revised by the owner: the existing repository is reused).
- **Status:** Done (see PROGRESS.md).

### P0.1-B Local backup and documentation package
- **Objective:** Preserve the previous work and prepare the documentation for the repository reset, with no remote writes.
- **Tasks:** Create and verify a Git bundle; export uncommitted changes as a patch; preserve relevant untracked files; checksums and manifest; draft and revise README, ROADMAP, PROGRESS, LICENSE, .gitignore, PROVENANCE.
- **Deliverables:** Bundle, patches, manifest, checksums, six-file documentation package (versioned).
- **Dependencies:** P0.1-A.
- **Verification:** `git bundle verify` passes and a restore from the bundle reproduces the same HEAD; checksums match; every document has real content; no invented results.
- **Completion gate:** Owner approves the final package version.
- **Status:** Done. Backup independently checked; documentation approved by the owner as version 2.

### P0.1-C Existing repository cleanup and reset
- **Objective:** Replace the repository's earlier contents with the approved documentation and leak no credential. Owner decisions: no new repository; the repository was renamed `riscv-int8-benchmark`; and the history was restarted afterwards so it holds only this project.
- **Tasks:** Re-confirm the backup and the remote state; work in a fresh clone; remove every tracked file of the earlier project; install the six documentation files (version 3, which is version 2 updated for the reuse decision); verify links, diagrams and consistency; **run a credential scan before the push**; make the cleanup commit on `main`; push; verify. The owner later chose to restart the history (see PROGRESS.md).
- **Credential scan requirements:**
  - Scan the working tree and the complete Git history, including history already on the remote, with a secret scanner (the tool and version are recorded) and an additional pattern search for token prefixes, key blocks and `token=` style assignments.
  - Confirm that `.git/config`, shell history and notebook outputs contain no credential, and that the push helper strips the token from remote URLs and error output.
  - The scan result is kept as a small log. The push does not happen until the scan reports nothing, or each finding is reviewed and resolved.
- **Deliverables:** Cleanup commit on `main` containing exactly the six files; scan log; verification report.
- **Dependencies:** P0.1-B; owner authorisation for the cleanup and the push (given).
- **Verification:** Backup checksums pass; remote HEAD equals the local commit after the push; the six documentation files are tracked (the remote holds 17 files in total: those six, ten README SVGs and the SVG generator); the working tree is clean; the scan log is clean; both Mermaid diagrams are syntactically valid.
- **Completion gate:** The repository page shows the new README and both Mermaid diagrams render on GitHub.
- **Status:** Done (remote verified 1 December 2026). Exception: GitHub rendering of the Mermaid diagrams is unconfirmed, see PROGRESS.md.

### P0.2-A Website scaffolding
- **Objective:** Create the dashboard skeleton for all ten sections so later results have a place to land.
- **Tasks:** Static page structure with the ten sections listed above; empty-state components that say "no data yet"; a data-loading layer that reads only committed results files; local build; a GitHub Pages workflow file. The workflow was added here and used once, by the owner, to publish an early preview (P0.2-B). Final deployment sign-off is P7-D.
- **Deliverables:** `web/` skeleton that builds locally.
- **Dependencies:** P0.1-C.
- **Verification:** Page loads locally with no dependency on third-party services; every section is present; no placeholder number resembles a result.
- **Completion gate:** Skeleton committed; PROGRESS.md updated.
- **Status:** Done. Published in commit `1c56143`; the owner ran the manual Pages workflow and the public preview was verified on 1 December 2026 (see PROGRESS.md). Evidence is limited to Chromium. See [web/README.md](web/README.md).

### P0.2-B Website preview and Day 01 closure
- **Objective:** Confirm the early preview is publicly reachable and make it discoverable, then close Day 01 truthfully.
- **Tasks:** Verify the deployed site against the repository; add a dashboard link and badge to the README and a link back to GitHub from the site; record status; publish by a normal fast-forward push; redeploy with the existing manual workflow.
- **Deliverables:** README link and badge, updated progress records, a verified push.
- **Dependencies:** P0.2-A.
- **Verification:** Public URL returns 200 and its files match the commit; browser checks pass on the public URL; remote HEAD equals the local commit after the push; no force-push; commit metadata has no automatic co-author trailer.
- **Completion gate:** Push verified, the repository About website URL set, owner confirms. A redeploy of later documentation commits is a routine step and is not part of the gate.
- **Status:** Done on 1 December 2026. Evidence: remote `main` was `d9ee39c` after the owner's push; the owner reported the GitHub Actions run `46667055594` (verification and deployment jobs passed, deploying commit `1c56143`) and the About URL; the README link and badge are published. This is an **early preview**. The final dashboard (data binding, interactive SIMD demonstration, browser inference, final results, report delivery) remains the work of P7 and P8 and is not done.

**P0 phase gate:** Repository reset and published, credential scan clean, website skeleton built and publicly reachable as an early preview. **Met and closed on 1 December 2026 on the owner's authorization**, with the evidence listed under P0.1-C, P0.2-A and P0.2-B and in PROGRESS.md. P0 is 1 of 10 phases complete (10% of phases, not of effort). P1 is in progress (see the P1-A status line below).

---

# P1: Dataset and environment verification (Days 03-05)

### P1-A Dataset provenance and licence check
- **Objective:** Confirm what HIGGS is, where it comes from and under what terms.
- **Tasks:** Identify the canonical source; confirm licence, size, checksum, feature schema, label definition and the recommended train/test convention from the source's own documentation; download only after approval.
- **Deliverables:** Dataset notes in `docs/`; checksum recorded; PROVENANCE.md updated.
- **Dependencies:** P0 gate; approval to download.
- **Verification:** Row count and column count match the documentation; checksum is recorded; the licence text is read, not assumed.
- **Completion gate:** Licence and split convention documented; terms permit the intended use.
- **Status (5 December 2026):** In progress, not complete. Published: provenance and licence (Push 01, `1d347cc`), feature schema (Push 02, `88624f0`), official partition convention and resource estimates (Push 03, `88330ff`), all in `docs/`. The website integration (Push 04) awaits review. The completion-gate wording (licence and split convention documented, terms permit the use) is met, but the P1-A verification (checksum recorded, row and column counts matching the documentation) needs the download, which needs owner approval. P1-A is therefore not complete.

### P1-B TPU smoke test and persistence test (early)
- **Objective:** Find out in Days 03-05, not Days 06-10, whether Keras training works on the Colab TPU runtime and whether checkpoints survive outside ephemeral storage.
- **Tasks:** Record runtime type, accelerator type and library versions into `environment/`; train a tiny Keras MLP for a few steps on synthetic data under the TPU distribution strategy; check the input pipeline can feed the TPU with static shapes; choose the persistence location (mounted Google Drive or Cloud Storage bucket); write a checkpoint there, restart the runtime and reload it.
- **Deliverables:** Smoke-test notebook and log (device type, versions, steps, throughput); persistence procedure; first artifact manifest entry.
- **Dependencies:** P0 gate. Does not need the real dataset.
- **Verification:** The log shows the TPU device was used, not CPU fallback. The reloaded checkpoint reproduces the saved model's outputs within a stated tolerance and its SHA-256 matches the manifest.
- **Completion gate (C4):** Pass, then continue. Fail, then **stop and report** with logs for an owner decision. No automatic switch to GPU.

### P1-C RISC-V toolchain smoke test (early)
- **Objective:** Find out early whether the simulation flow runs in the available environment, and how long it takes.
- **Tasks:** In Colab, read-only clone the reference repository at the pinned commit (a plain clone, not yet the submodule); set up its toolchain at the versions it pins; run its existing MNIST SoC simulation; record wall-clock time and tool versions into `environment/`.
- **Deliverables:** Smoke-test notebook and log; list of required tools and versions.
- **Dependencies:** P0 gate.
- **Verification:** The cycle counts printed by the simulation are compared with the values recorded in the reference repository's `BENCHMARKS.md`. They are expected to match exactly because RTL simulation is deterministic (R2). A difference is recorded and investigated, not hidden.
- **Completion gate:** Flow runs end to end and the result is documented. If it does not run, stop and report; the plan for P4 to P6 is revisited with the owner.

### P1-D Preprocessing specification
- **Objective:** Fix how raw rows become model inputs, before any training.
- **Tasks:** Choose normalisation computed on the training split only; define the split and seed; define the stored format; decide how features map to the integer range later used on the target.
- **Deliverables:** Written specification and unit tests for the transform.
- **Dependencies:** P1-A.
- **Verification:** Tests cover leakage (no statistic computed from validation or test rows).
- **Completion gate:** Specification reviewed.

### P1-E Data pipeline implementation, check and dataset statistics
- **Objective:** Implement the specification, prove it reproducible and produce the statistics the website needs.
- **Tasks:** Build the pipeline; produce processed shards outside Git; record counts and checksums; compute dataset statistics and feature summaries into a results file.
- **Deliverables:** Pipeline code, count and checksum report, dataset statistics file.
- **Dependencies:** P1-D.
- **Verification:** Split sizes sum to the dataset size; rerunning gives identical checksums.
- **Completion gate:** Reproducible processed data available to Colab; website data for section 2 updated.

**P1 phase gate:** P1-A to P1-E complete; TPU and RISC-V smoke tests have passed or been escalated.

---

# P2: TPU training and FP32 evaluation (Days 06-10)

### P2-A Model definition and architecture freeze
- **Objective:** Turn the provisional sizes into a frozen, configurable definition.
- **Tasks:** Implement the MLP from a configuration (layer list); assert that every layer input width is a multiple of 4 (C1); confirm or amend the three architectures and record the reason for any change.
- **Deliverables:** Model code, architecture config files, parameter-count test.
- **Dependencies:** P1 gate.
- **Verification:** Parameter counts match the README table (or the amended table).
- **Completion gate:** Architecture configs frozen and hashed; website data for section 4 updated.

### P2-B Medium TPU training (mandatory M1)
- **Objective:** Train the Medium model on the TPU.
- **Tasks:** Fix the hyperparameter procedure before running; train with at least one seed; write checkpoints during training to persistent storage and record hashes in the manifest; select by validation metrics; score the test split once; keep logs with epoch history, validation metrics, ROC-AUC, training duration, runtime and device information.
- **Deliverables:** Training logs and results JSON; checkpoints on persistent storage with manifest entries.
- **Dependencies:** P2-A; P1-B passed.
- **Verification:** Logs confirm TPU execution; the test split was scored once for the final model; the checkpoint reloads from persistent storage in a fresh runtime.
- **Completion gate:** Medium run finished and persisted. If TPU quota or runtime is insufficient, stop and report.

### P2-C Medium FP32 evaluation and export (mandatory M1)
- **Objective:** Produce the FP32 reference that quantization starts from.
- **Tasks:** Evaluate accuracy and ROC-AUC; export weights and metadata in a framework-neutral format; reload and compare (R3 tolerances written first).
- **Deliverables:** Results file; exported FP32 weights.
- **Dependencies:** P2-B.
- **Verification:** A reloaded model reproduces the original predictions within the stated tolerance.
- **Completion gate:** Results recorded in PROGRESS.md; website data for section 3 updated.

### P2-D Extended training: Small, Large and additional seeds (E1, E2)
- **Objective:** Train the remaining sizes and extra seeds as quota allows.
- **Tasks:** Repeat P2-B and P2-C for Small and Large; add seeds for any size; report mean and spread only for sizes with two or more seeds.
- **Deliverables:** Results files and persisted checkpoints for each completed run; a record of what was not completed and why.
- **Dependencies:** P2-C.
- **Verification:** Same procedure and split as Medium; each run's logs show TPU execution.
- **Completion gate:** Each of Small and Large is either complete or listed as not completed with the quota figures. If not complete, stop and report; the owner decides the scope (C7).

### P2-E Report notes for training
- **Objective:** Keep the report current.
- **Tasks:** Record setup, hyperparameters, anomalies, tolerances and limits in `docs/report/notes/`.
- **Deliverables:** Notes file.
- **Dependencies:** P2-C.
- **Verification:** Every figure in the notes cites a results file.
- **Completion gate:** Notes committed.

**P2 phase gate:** Medium FP32 results and exported weights exist (mandatory). Small, Large and extra seeds are complete or escalated. Website data updated.

---

# P3: INT8 quantization and verification (Days 11-13)

Medium first; Small and Large follow when their FP32 models exist.

### P3-A Quantization specification
- **Objective:** Decide the integer arithmetic before implementing it.
- **Tasks:** Choose the scheme (the reference repository documents an affine scheme with zero points and a software correction term for the raw-byte MAC; decide whether to follow it or use a simpler symmetric one, with the reason); define requantization (integer multiplier and shift), rounding and saturation; bound the INT32 accumulator for the widest layer; fix the calibration data subset (training split only); **fix the accuracy tolerance before any quantized result is viewed**.
- **Deliverables:** Specification document.
- **Dependencies:** P2-C.
- **Verification:** Worst-case accumulator bound shown to fit INT32 for every layer.
- **Completion gate:** Specification reviewed.

### P3-B Quantization implementation
- **Objective:** Produce INT8 weights, INT32 biases and per-layer requantization parameters.
- **Tasks:** Implement calibration and conversion; save parameters in a documented format.
- **Deliverables:** Quantization code and parameter files.
- **Dependencies:** P3-A.
- **Verification:** Parameter ranges satisfy the specification (int8 range, shift bounds).
- **Completion gate:** Parameters generated reproducibly.

### P3-C Integer reference model
- **Objective:** A NumPy implementation of inference using integers only, defining the bit-exact golden result (R1).
- **Tasks:** Implement all layers, requantization, ReLU and the final decision in integer arithmetic; test against hand-computed vectors.
- **Deliverables:** Reference model and tests.
- **Dependencies:** P3-B.
- **Verification:** A test confirms no floating-point operation is in the inference path.
- **Completion gate:** Tests pass and the model is frozen.

### P3-D FP32 versus INT8 evaluation
- **Objective:** Measure what quantization costs in accuracy.
- **Tasks:** Evaluate the integer reference on the full test split for every available model; compare with FP32.
- **Deliverables:** Results file; FP32 versus INT8 comparison.
- **Dependencies:** P3-C.
- **Verification:** Same test split and labels as P2-C.
- **Completion gate:** Difference is within the tolerance fixed in P3-A. If not, document and take the decision to the owner. Do not change the tolerance afterwards. Website data for section 5 updated.

### P3-E Test-vector freeze and browser export
- **Objective:** Fix the inputs used on the target and the artifact the website will run.
- **Tasks:** Choose test vectors by a seeded, documented rule; store inputs and expected outputs for every layer; export the trained Medium model's INT8 parameters and a subset of verified vectors in a compact web-friendly format.
- **Deliverables:** Vector files and web export, with hashes in the artifact manifest.
- **Dependencies:** P3-C.
- **Verification:** Hashes recorded; expected outputs regenerate identically; the export round-trips to the quantized parameters.
- **Completion gate:** Vector set and web export frozen.

**P3 phase gate:** Quantized Medium model, integer reference, frozen vectors and web export exist, with accuracy loss reported against the pre-set tolerance. Other sizes are complete or escalated.

---

# P4: Generalized scalar inference engine (Days 14-17)

### P4-A Pin the hardware submodule and set up the simulation toolchain
- **Objective:** Make the reference hardware part of this project, unmodified, because scalar RTL simulation already needs it (decision D3).
- **Tasks:** Add `riscv-edge-ai` as a Git submodule at `third_party/riscv-edge-ai/` pinned to commit `da25928bd626115e85e95f6d3b799fc4e7ff1d14`; record the submodule in PROVENANCE.md; set up the toolchain at the versions recorded in P1-C; run the reference's own simulation once through the submodule.
- **Deliverables:** Submodule entry; updated PROVENANCE.md; toolchain setup script and versions record in `environment/`.
- **Dependencies:** P3 gate; P1-C passed; owner approval to add the submodule.
- **Verification:** The submodule SHA equals the recorded SHA; the submodule tree has no local modifications; the reference simulation reproduces its recorded cycle counts (R2).
- **Completion gate:** Pinned, unmodified and runnable.

### P4-B Firmware generator design
- **Objective:** A generator that turns a quantized MLP into firmware inputs: configurable multi-layer MLP inference within supported layer dimensions and available memory (C2, C3).
- **Tasks:** Define the layer description format; define one packed weight layout (little-endian, lane 0 in bits [7:0]); generate weight blob, bias arrays, requantization parameters and per-layer metadata; check the multiple-of-4 input rule (C1); reject unsupported dimensions and models that exceed memory, with clear errors.
- **Deliverables:** Generator and format description.
- **Dependencies:** P4-A.
- **Verification:** Generated data round-trips to the original quantized parameters for every available model; rejection cases tested.
- **Completion gate:** One weight copy per model confirmed (C3).

### P4-C Scalar kernel and runtime
- **Objective:** Fair scalar baseline firmware in RV32IM.
- **Tasks:** Layer loop driven by metadata; unrolled scalar dot product reading bytes from the packed blob; integer requantization, ReLU and decision; cycle and instruction counters.
- **Deliverables:** Firmware source.
- **Dependencies:** P4-B.
- **Verification:** Builds for every available model from one source.
- **Completion gate:** Compiles and runs on the instruction-set simulator.

### P4-D Bit-exact verification of scalar firmware
- **Objective:** Prove the scalar firmware equals the integer reference (R1).
- **Tasks:** Run all frozen vectors; compare every layer output.
- **Deliverables:** Verification report.
- **Dependencies:** P4-C; P3-E.
- **Verification:** Zero mismatches for every layer, vector and model.
- **Completion gate:** Zero mismatches for Medium (mandatory) and for every other model that is available.

### P4-E Scalar baseline measurements and memory fit
- **Objective:** Record the baseline cost and find out whether Large fits.
- **Tasks:** Measure cycles and instructions on the PicoRV32 RTL simulation with no wait states; repeat runs to check determinism (R2); produce link reports; determine whether Large fits in the memory map (H3).
- **Deliverables:** Results file with commands; memory report.
- **Dependencies:** P4-D.
- **Verification:** Repeated runs give identical cycle counts.
- **Completion gate:** Baselines recorded; website data for section 7 updated. If Large does not fit, record the finding and the proposed memory-map change in this repository for owner approval; that change makes it a different processor configuration (see H4).

**P4 phase gate:** Submodule pinned; scalar firmware bit-exact for Medium (and every other available model); baseline numbers recorded.

---

# P5: Custom SIMD integration (Days 18-20)

### P5-A SIMD instruction and interface review
- **Objective:** Understand exactly what the unit computes and how firmware reaches it, using the pinned submodule.
- **Tasks:** Read the ISA header and unit specification; confirm the instruction encodings and the semantics of each variant; decide how zero points or correction terms are handled in software, as decided in P3-A; write the semantics down for the website's four-lane playground.
- **Deliverables:** Short interface note.
- **Dependencies:** P4 gate.
- **Verification:** The note's semantics are checked against the reference repository's golden vectors or the NumPy MAC model.
- **Completion gate:** Reviewed.

### P5-B SIMD kernel
- **Objective:** Same networks and same blob, using the custom instructions.
- **Tasks:** SIMD inner loop with matching unrolling; keep the single weight copy (C3).
- **Deliverables:** Firmware source variant.
- **Dependencies:** P5-A; P4-C.
- **Verification:** Builds for every available model from the same generator output.
- **Completion gate:** Compiles and runs.

### P5-C Bit-exact verification of SIMD firmware
- **Objective:** Prove scalar, SIMD and the integer reference agree (R1).
- **Tasks:** Run all frozen vectors on both versions.
- **Deliverables:** Verification report.
- **Dependencies:** P5-B.
- **Verification:** Zero mismatches for every layer, vector and model, in both versions.
- **Completion gate:** Zero mismatches. Any hardware limitation found is handled in software here and recorded. The reference hardware is not modified.

### P5-D Functional SIMD measurements
- **Objective:** First SIMD cycle counts.
- **Tasks:** Measure cycles and instructions with no wait states; repeat to check determinism (R2).
- **Deliverables:** Results file with commands.
- **Dependencies:** P5-C.
- **Verification:** Repeated runs agree.
- **Completion gate:** Recorded without interpretation. The earlier 4.47x is not assumed (C5). Website data for section 7 updated.

**P5 phase gate:** SIMD firmware bit-exact for Medium (and every other available model); first measurements recorded.

---

# P6: Hardware performance experiments (Days 21-24)

### P6-A Experiment protocol freeze
- **Objective:** Decide what is measured before measuring it.
- **Tasks:** Fix the experiment matrix over the models that exist, the wait-state set (at least 0 and 16), metrics, commands and controls; fix the definitions of cycle speedup and estimated time speedup given above; write down in advance what result would count as supporting, not supporting, or leaving each of H1 to H4 inconclusive; state which hypotheses cannot be tested if fewer than three sizes exist (C7).
- **Deliverables:** Protocol document.
- **Dependencies:** P5 gate.
- **Verification:** Protocol reviewed before any sweep is run.
- **Completion gate:** Protocol frozen.

### P6-B Cycle and instruction sweeps
- **Objective:** Test H1 and H2.
- **Tasks:** Run every available model, scalar and SIMD, across the wait-state set; keep raw outputs.
- **Deliverables:** Results file; raw logs.
- **Dependencies:** P6-A.
- **Verification:** Same vectors, flags and generator for every cell of the matrix; the 0-wait-state cells agree with P4-E and P5-D; repeated runs agree (R2).
- **Completion gate:** Full matrix complete.

### P6-C Memory analysis
- **Objective:** Test H3.
- **Tasks:** Report footprint by component (code, weights, activations, stack) for each model and version; determine behaviour at the memory limit.
- **Deliverables:** Memory report.
- **Dependencies:** P6-B.
- **Verification:** Numbers come from link reports and are consistent with the firmware that was run.
- **Completion gate:** Report complete.

### P6-D Resource cost and clock-frequency effect
- **Objective:** Test H4, and report hardware cost at the right level.
- **Tasks:**
  1. **MAC unit alone:** resource usage of the unit by itself (LUT, flip-flops, DSP).
  2. **Integration into the complete processor:** the same figures for the complete core without the unit and with the unit, and the difference. This is reported separately from item 1.
  3. **Clock frequency:** the estimated frequency of each of the two processor configurations from place-and-route, with the spread over placement seeds, and the ratio `simd_frequency / scalar_frequency` for the same configuration pair.
  4. **Estimated time speedup:** for each model, `Cycle speedup x (simd_frequency / scalar_frequency)`, labelled as an estimate. Report whether the cycle speed-up exceeds the break-even factor `scalar_frequency / simd_frequency`.
  5. Where only the reference repository's published figures are used, label them as reused from the earlier project and not remeasured. A different processor configuration (for example a larger memory map) gets its own measurement.
- **Deliverables:** Resource and frequency results with provenance for each figure.
- **Dependencies:** P6-B.
- **Verification:** Every figure states whether it was measured here or reused, and whether it is a measurement or an estimate.
- **Completion gate:** Documented.

### P6-E Analysis
- **Objective:** Draw only the conclusions the data supports.
- **Tasks:** Evaluate H1 to H4 against the criteria set in P6-A; record negative and inconclusive outcomes; list threats to validity.
- **Deliverables:** Analysis document.
- **Dependencies:** P6-B to P6-D.
- **Verification:** Each conclusion cites a results file. No scalability statement is made unless all three sizes were evaluated (C7).
- **Completion gate:** Reviewed; website data for section 7 updated.

**P6 phase gate:** Complete matrix, memory analysis, resource and frequency figures, and analysis.

---

# P7: Website finalization and deployment (Days 25-26)

The scaffold exists since P0.2 and data has been added throughout. P7 finishes the interactive parts and deploys.

### P7-A Data binding and static sections
- **Objective:** Every static section shows only what the results files contain.
- **Tasks:** Finalise sections 1 to 5, 7, 9 and 10 from results files; remove empty states only where data exists; label estimates.
- **Deliverables:** Dashboard reading the results files.
- **Dependencies:** P6 gate.
- **Verification:** No number is typed by hand into a page; sections whose data does not exist keep their empty state.
- **Completion gate:** All sections with data populated from files.

### P7-B Four-lane SIMD MAC playground (section 6)
- **Objective:** An interactive illustration of what one SIMD MAC instruction computes.
- **Tasks:** Four signed byte lanes for each of two operands, per-lane products, the INT32 sum; edge cases such as -128 and 127.
- **Deliverables:** Playground page.
- **Dependencies:** P5-A.
- **Verification:** Its results are checked automatically against the NumPy MAC model for a set of vectors.
- **Completion gate:** Reviewed. States that it illustrates the arithmetic and is not hardware execution.

### P7-C Trained-model inference playground (section 8)
- **Objective:** Run an exported trained model in the browser with integer arithmetic on verified test samples.
- **Tasks:** Implement integer-only inference in the page from the web export; use only samples from the frozen, verified vector set; show layer outputs and the decision.
- **Deliverables:** Playground page.
- **Dependencies:** P3-E; P7-A.
- **Verification:** An automated test runs the same code on all frozen vectors and compares every layer output with the integer reference, zero mismatches (R1). Arithmetic stays within INT32 behaviour.
- **Completion gate:** Test passes. The page states that browser inference is a software demonstration and not execution on physical RISC-V hardware.

### P7-D Deployment
- **Objective:** Publish the site.
- **Tasks:** The Pages source is already set to GitHub Actions and an early preview is live at <https://sajedulislam5840.github.io/riscv-int8-benchmark/> (P0.2-B). For the final site: re-resolve the action pins in `.github/workflows/deploy-pages.yml`; the owner re-runs the workflow with "deploy" ticked; verify the deployed files against the commit; update the README wording from "early preview" to final only after the final results are bound.
- **Deliverables:** Live site.
- **Dependencies:** P7-A to P7-C; owner approval.
- **Verification:** An automated check compares the numbers shown on the site with the results files; all links resolve; phone and desktop widths checked.
- **Completion gate:** Live URL loads and the check passes.

**P7 phase gate:** Site live with verified numbers.

---

# P8: Technical report (Days 27-29)

### P8-A Outline and figures
- **Objective:** Assemble a report from the notes that accumulated since Day 01.
- **Tasks:** Final outline; generate figures from the results files into `docs/report/figures/`.
- **Deliverables:** Outline and figure scripts.
- **Dependencies:** P7 gate.
- **Verification:** Figures regenerate from files.
- **Completion gate:** Outline approved.

### P8-B Writing
- **Objective:** Write methodology, results, trade-offs, limitations and threats to validity.
- **Tasks:** Draft all sections; state negative results; keep measured and estimated quantities apart.
- **Deliverables:** Full draft.
- **Dependencies:** P8-A.
- **Verification:** Every number traces to a results file and a command.
- **Completion gate:** Draft complete.

### P8-C Reproducibility audit
- **Objective:** Show the work can be rerun, class by class.
- **Tasks:** From a fresh clone, run the documented commands. Check R1 (bit-exact verification), R2 (cycle counts repeat) and R3 (training results within the documented tolerances). List artefacts, checksums and the recorded environment versions; fix gaps.
- **Deliverables:** Reproduction log; artefact list.
- **Dependencies:** P8-B.
- **Verification:** Fresh-clone results match the recorded results within each class's criterion.
- **Completion gate:** Report builds with the author's full name; reproduction matches.

**P8 phase gate:** Report and reproducibility audit complete.

---

# P9: Final release (Day 30)

### P9-A Final verification
- **Objective:** Check the finished state.
- **Tasks:** All tests and CI green; all links resolve; README status matches reality; no leftover placeholder; credential scan repeated on the final tree and history.
- **Deliverables:** Verification checklist.
- **Dependencies:** P8 gate.
- **Verification:** Checklist complete.
- **Completion gate:** No open defect.

### P9-B Release
- **Objective:** Publish the final state.
- **Tasks:** Tag the release; write release notes that restate limitations, including which milestones were completed; finalise PROGRESS.md.
- **Deliverables:** Tagged release.
- **Dependencies:** P9-A; owner approval.
- **Verification:** The tag points at the verified commit.
- **Completion gate:** Release published.

---

## Change control

Any change to architectures, schedule, scope or decisions is recorded in PROGRESS.md with the date, the reason and the owner's approval. Provisional architectures may change only at the P2-A freeze or by recorded change request afterward.
