<p align="center">
  <img src="assets/hero.svg" alt="RISC-V INT8 Accelerator Benchmark: four INT8 values stream into a 4-lane SIMD multiply-accumulate unit that outputs one INT32 sum" width="100%">
</p>

<p align="center"><b>A 30-day, measurement-first study of whether a custom RISC-V instruction keeps paying off as the neural network grows.</b></p>

<p align="center"><a href="https://sajedulislam5840.github.io/riscv-int8-benchmark/"><img src="assets/badge-dashboard.svg" alt="Live research dashboard: open the project website" width="420"></a></p>

<p align="center"><b><a href="https://sajedulislam5840.github.io/riscv-int8-benchmark/">Live Research Dashboard</a></b> &middot; early preview from phase P0.2: the plan, the model arithmetic and empty result slots. It contains no results. The final dashboard is scheduled for P7.</p>

> **Status: Day 01 of 30. P0 (cleanup and documentation) is complete: 1 of 10 phases, 10% of phases and not of engineering effort. P1, dataset and environment verification, is in progress: HIGGS provenance, licence, column schema and a proposed partition are documented, and nothing has been downloaded.** Nothing in this repository has been measured yet. The only numbers below are labelled as results of the earlier project, [`riscv-edge-ai`](https://github.com/sajedulislam5840/riscv-edge-ai), and are quoted from its documentation. They are not results of this project and were not re-run here. An early preview of the dashboard is live (link above); it shows the plan and labelled empty slots, not results, and the final dashboard is scheduled for P7. There is no CI badge or published report yet, and none is linked.

> **About this repository.** It previously held an unrelated project. By owner decision on 1 December 2026 that project and its history were removed, so the history here starts with this project's documentation. See [docs/PROVENANCE.md](docs/PROVENANCE.md).

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

## The project at a glance

The pictures below tell the whole story. The text sections after them give the detail and the exact wording.

### What is being asked

<p align="center"><img src="assets/questions.svg" alt="Three questions: does the accelerator generalise to a different task, does it scale with network size, and what do memory and clock frequency cost" width="100%"></p>

### What the hardware does

A neural network spends most of its time on multiply-accumulate (MAC) operations. The accelerator under study packs four 8-bit values into one 32-bit register and does four products and their sum in one instruction.

<p align="center"><img src="assets/simd-mac.svg" alt="Four INT8 activation and weight pairs are multiplied in parallel and summed into one INT32 accumulator. Example: 60 minus 63 minus 100 plus 33 equals minus 70" width="100%"></p>

<p align="center"><img src="assets/scalar-vs-simd.svg" alt="Idealised sketch: a scalar core needs four multiply-add steps for four products, the SIMD MAC needs one" width="100%"></p>

### How the study is run

<p align="center"><img src="assets/pipeline.svg" alt="Pipeline: HIGGS data, Keras MLP trained on a Colab TPU, INT8 quantization, integer reference, scalar and SIMD PicoRV32 simulation, results dashboard and report" width="100%"></p>

### Which networks

<p align="center"><img src="assets/models.svg" alt="Three provisional MLPs: Small 28-64-64-2 with 6,016 MACs, Medium 28-256-256-128-2 with 105,728 MACs (mandatory), Large 28-512-512-512-256-2 with 670,208 MACs" width="100%"></p>

### What is already known, and what is not

<p align="center"><img src="assets/reference-numbers.svg" alt="Quoted from the earlier project: 4.47 times fewer cycles on one MNIST network, hardware cost and clock figures, an estimated 3.8 times time speed-up. Results for this project: not measured" width="100%"></p>

### When

<p align="center"><img src="assets/roadmap.svg" alt="Roadmap: ten phases over 30 days. P0 cleanup is complete, P1 is in progress, final release is on day 30" width="100%"></p>

### Where things stand

<p align="center"><img src="assets/status.svg" alt="Day 1 of 30. P0 complete: 1 of 10 phases. Done: audit and backup, repository reset, documentation, website preview. In progress: P1, dataset provenance, schema and partition documented, not downloaded. Planned: dataset, trained models, hardware submodule, experiments, final dashboard, technical report" width="100%"></p>

<p align="center"><img src="assets/divider.svg" alt="" width="100%"></p>

By Mir Mohammad Sajedul Islam.

**Documents:** [ROADMAP.md](ROADMAP.md) · [PROGRESS.md](PROGRESS.md) · [docs/PROVENANCE.md](docs/PROVENANCE.md)

---

## Contents

1. [Motivation](#1-motivation)
2. [Why RISC-V](#2-why-risc-v)
3. [Relationship to the previous accelerator](#3-relationship-to-the-previous-accelerator)
4. [Research questions and contribution](#4-research-questions-and-contribution)
5. [Dataset and training plan](#5-dataset-and-training-plan)
6. [System architecture](#6-system-architecture)
7. [Provisional MLP architectures](#7-provisional-mlp-architectures)
8. [Experimental methodology and reproducibility](#8-experimental-methodology-and-reproducibility)
9. [30-day roadmap](#9-30-day-roadmap)
10. [Website plan](#10-website-plan)
11. [Technical report plan](#11-technical-report-plan)
12. [Current project status](#12-current-project-status)
13. [Limitations and non-goals](#13-limitations-and-non-goals)
14. [Planned repository layout](#14-planned-repository-layout)
15. [Provenance, licence and author](#15-provenance-licence-and-author)

---

## 1. Motivation

Many embedded and edge processors have no floating-point unit (FPU). Such a processor can still run floating-point code through software emulation, but each operation then costs many instructions. Integer arithmetic can reduce the computational cost, and the inner loop of a neural network is the multiply-accumulate (MAC), which maps well to integers. A 32-bit register can hold four 8-bit values, but a plain RV32IM core multiplies one pair at a time. A SIMD MAC instruction can do four products and their sum in one step.

The earlier project, `riscv-edge-ai`, built such an instruction and measured it on one small network (an MNIST classifier). One network is a thin basis for a general claim. This project asks what happens on other networks:

- Does the benefit hold on a different task and dataset?
- Does it change with network size?
- What do memory capacity, memory latency and clock frequency do to the result?

The contribution is about **hardware acceleration and its evaluation**. It is not about building a better classifier. Model accuracy is reported so the networks are shown to be meaningful, and it is not the goal.

## 2. Why RISC-V

RISC-V is an open instruction set architecture (ISA). Its specification is public and can be implemented without a licence fee. Two properties matter for this work:

- **Openness.** The core, the compiler toolchain, the simulators and the synthesis tools used here are open source, so every step can be inspected and independently re-implemented. Openness does not by itself make a result reproducible: that depends on pinned tool versions, fixed configurations and documented procedures, which this project records (section 8).
- **Extensibility.** The ISA reserves opcode space for custom instructions (for example the `custom-0` major opcode). A designer can add an instruction without asking permission and without breaking compatibility with standard software. The previous project uses this to add a SIMD MAC to the RV32IM core PicoRV32.

That combination makes a controlled comparison possible: the same core, the same firmware generator and the same compiler, with and without one added instruction.

## 3. Relationship to the previous accelerator

The hardware under study is the unit built in [`riscv-edge-ai`](https://github.com/sajedulislam5840/riscv-edge-ai), pinned at commit `da25928bd626115e85e95f6d3b799fc4e7ff1d14` (see [PROVENANCE](docs/PROVENANCE.md)). It is used **unmodified**. It is needed from the scalar RTL simulation onward, so it will be added as a pinned Git submodule at `third_party/riscv-edge-ai/` in sub-phase **P4-A**. It has not been added yet.

### Previously measured (riscv-edge-ai, MNIST 784-128-10 MLP, 101,632 MACs per inference)

These figures are quoted from `BENCHMARKS.md` and `README.md` at the pinned commit. They are **not** assumed to carry over to the workloads in this project.

**Cycle and instruction counts (measured in simulation)**

| Quantity | Value reported there | Measured on |
|---|---|---|
| Instruction count, unrolled scalar vs unrolled SIMD MAC | 4.58x fewer | Spike |
| Clock cycles, no memory wait states | 4.47x fewer (2,583,289 vs 577,451) | PicoRV32, RTL simulation |
| Clock cycles, 16 wait states | 4.27x fewer | PicoRV32, RTL simulation |
| MNIST accuracy, FP32 / INT8 | 98.23% / 98.21% | C++ engine, 10,000 images |

**Hardware cost, reported at two different levels** (ECP5, Yosys synthesis; clock speed after place-and-route over three seeds)

| Level | LUT4 | Flip-flops | DSP blocks | Fmax |
|---|---|---|---|---|
| MAC unit alone | 419 | 34 | 4 | n/a |
| Complete core without the unit | 1,942 | 924 | 4 | 82.1 to 84.8 MHz |
| Complete core with the unit | 2,487 | 958 | 8 | 69.7 to 72.8 MHz |
| Integration increment (with minus without, computed here from the two rows above) | +545 | +34 | +4 | best seed 84.8 to 72.8 MHz, a 14% drop |

The unit alone and the cost of integrating it into the complete core are different quantities and are reported separately.

**Estimated wall-clock latency (an estimate, not a measurement)**

The reference repository combines the measured cycles with place-and-route clock speeds: about 30.5 ms for the unrolled scalar loop at 84.8 MHz and about 7.9 ms with the unit at 72.8 MHz, so an estimated time speed-up of about 3.8x against 4.47x in cycles. It uses the best of three placement seeds for both, and it takes no memory system into account.

### Pending in this project

| Question | Status |
|---|---|
| Cycle speed-up on MLPs of other sizes | **Not measured** |
| Cycle speed-up on a different dataset and task | **Not measured** |
| Behaviour when the weights are much larger (memory capacity and latency) | **Not measured** |
| Estimated time speed-up per model size, after applying the clock-frequency ratio | **Not estimated** |
| Resource cost of the unit alone and of its integration, for this project's configuration | **Not measured** |
| Bit-exact agreement of scalar and SIMD firmware on the new networks | **Not verified** |

## 4. Research questions and contribution

The project investigates the **generalisability**, **scalability** and **hardware-software trade-offs** of the existing accelerator.

**Hypotheses.** These are the questions the experiments are designed to answer. They are not findings, and any of them may turn out false. All are evaluated experimentally.

| ID | Hypothesis (to be tested, not assumed) | Evaluated in |
|---|---|---|
| H1 | The cycle speed-up depends on model size, because fixed per-layer overhead is a different share of the runtime for different sizes. | P6 |
| H2 | The cycle speed-up changes with memory wait states, by a different amount for different model sizes. | P6 |
| H3 | The Large model's INT8 weights (about 654.5 KiB) are close to the 1 MiB RAM region in the previous project's PicoRV32 linker script, so capacity may limit what can be run without a larger memory map. | P4, P6 |
| H4 | For a given pair of processor configurations, the clock-frequency ratio is a property of the hardware and is the same for every model size. The question is how this fixed frequency penalty changes the estimated end-to-end latency gain relative to the cycle speed-up (formulas below). | P6 |

**Definitions used throughout** (cycle counts are measured; frequencies come from place-and-route, so the second quantity is an estimate):

```
Cycle speedup = scalar_cycles / simd_cycles

Estimated time speedup =
  (scalar_cycles / scalar_frequency) / (simd_cycles / simd_frequency)
  = Cycle speedup x (simd_frequency / scalar_frequency)
```

Under H4, the unit gains in estimated time for a given model only if its cycle speed-up is larger than `scalar_frequency / simd_frequency`. Model size enters only through the measured cycle speed-up (H1, H2), not through the frequency ratio. If a model needs a different processor configuration (for example a larger memory map for Large), that is a different configuration and its frequency is measured separately, not assumed equal.

**Planned contributions:**

- A configurable multi-layer integer inference engine: configurable multi-layer MLP inference within supported layer dimensions and available memory.
- Multiple network sizes (three are targeted; see the claims rule in section 5).
- A large-scale scientific dataset (HIGGS) instead of a toy benchmark.
- End-to-end INT8 inference with no floating point on the target.
- Bit-exact verification of scalar firmware, SIMD firmware and a NumPy integer reference.
- Controlled hardware performance comparisons.
- Analysis of memory and clock-frequency trade-offs, with unit-only and integration costs reported separately.

## 5. Dataset and training plan

**Dataset: HIGGS.** A binary classification dataset of simulated particle-collision events, about 11 million samples with 28 features each. The source, creator, citations and licence terms are verified from the published sources and recorded in [docs/DATASET.md](docs/DATASET.md), the column schema in [docs/FEATURE_SCHEMA.md](docs/FEATURE_SCHEMA.md), and the official test convention (the last 500,000 examples), a provisional split and storage estimates in [docs/DATA_PARTITION_AND_RESOURCES.md](docs/DATA_PARTITION_AND_RESOURCES.md). The final partition protocol is decided in P1-D. Nothing has been downloaded yet, so the counts are source-reported, not measured.

**Model: multi-layer perceptron** (fully connected layers with ReLU), built in TensorFlow/Keras. Three sizes are proposed in [section 7](#7-provisional-mlp-architectures).

**Training platform: Google Colab TPU.** TPU is the primary training target. An early smoke test (P1-B) checks that a small Keras model trains on the TPU runtime. If a TPU test or run fails, the project stops and reports for an owner decision. It does not silently switch to another device.

### Milestones and the scalability claim

| Level | Content |
|---|---|
| **Mandatory** | Complete the **Medium** MLP end-to-end: TPU training, FP32 evaluation, INT8 quantization, integer reference, bit-exact scalar and SIMD firmware, cycle measurements, browser export. |
| **Extended** | Train and evaluate **Small** and **Large**, and train additional seeds, subject to available TPU quota and runtime. |

All three models remain the target for the scalability study. **Scalability across three sizes is claimed only if all three are actually evaluated.** If only Medium is completed, the project reports a single-model case study and states that the scalability hypotheses (H1 to H3) were not tested. If TPU quota is insufficient for the plan, the project stops and reports, and the owner decides the scope.

### Checkpoint persistence

Colab local storage is ephemeral. Checkpoints are written during training, not only at the end, to storage outside the runtime (a mounted Google Drive folder or a Cloud Storage bucket, chosen and tested in P1-B). Each checkpoint's SHA-256 is recorded in an artifact manifest committed to Git. Large checkpoints stay out of Git. Small artifacts (exported INT8 weights, results files, manifests) are committed. A restore test in a fresh runtime is part of P2.

### Training and inference are different things

| | Training | Inference on RISC-V |
|---|---|---|
| Where | Google Colab TPU | PicoRV32 core, RTL simulation |
| Arithmetic | Floating point (precision settings recorded in P2) | Integer only: INT8 weights and activations, INT32 accumulators |
| Software | TensorFlow/Keras | Bare-metal C and RISC-V assembly |
| Purpose | Produce the FP32 reference model | Run the quantized model and count cycles |
| Role of TPU | Used | **Not used.** TPU accelerates training only. |

Browser inference on the website (section 10) is a third, separate thing: a software demonstration of the integer model, not execution on physical RISC-V hardware.

## 6. System architecture

```mermaid
flowchart LR
    subgraph T["Training: Colab TPU, floating point"]
        D["HIGGS<br/>about 11M x 28 features"] --> P["Preprocess<br/>fixed split"]
        P --> K["Keras MLP<br/>small, medium, large"]
        K --> F["FP32 evaluation"]
    end
    subgraph Q["Quantization: host"]
        F --> QN["INT8 quantization"]
        QN --> R["Integer reference<br/>NumPy"]
    end
    subgraph H["RISC-V: PicoRV32 RTL simulation"]
        R --> G["Firmware generator<br/>packed weights and test vectors"]
        G --> S["Scalar RV32IM<br/>inference"]
        G --> M["SIMD MAC<br/>inference"]
    end
    R -. "bit-exact check" .-> S
    R -. "bit-exact check" .-> M
    S --> X["Cycles, instructions,<br/>memory, clock speed"]
    M --> X
    X --> W["Results and artifact files"]
    R --> J["Browser demo<br/>software, integer arithmetic"]
    W --> B["GitHub Pages dashboard"]
    J --> B
    W --> RP["Technical report"]
```

Design constraints that follow from the hardware and are fixed in advance:

- **Packing applies to the input (dot-product) dimension.** The SIMD unit multiplies four byte pairs and adds them, so it consumes four consecutive inputs of one neuron per instruction. Each layer's *input* width must therefore be a multiple of four. The *output* width has no such constraint, so a 2-neuron output layer needs no padding.
- **Weights are stored once.** The scalar and SIMD versions read the same packed weight blob. No duplicate scalar copy is kept, which matters for the memory comparison.
- **The firmware is configurable** within supported layer dimensions and available memory. Layer count and widths come from a generated description, not from constants written for one network. Layers whose dimensions the engine does not support, or models that do not fit in memory, are rejected with a clear error rather than run incorrectly.
- **The hardware is not modified.** Any mismatch between the unit and the workload is handled in software in this repository.

## 7. Provisional MLP architectures

These are provisional. They are **not implemented**, and they may change before the P2 architecture freeze. Any change will be recorded with its reason.

| Name | Layers | Dense layers | Weights (= MACs per inference) | Biases | INT8 weights | Milestone |
|---|---|---|---|---|---|---|
| Small | 28-64-64-2 | 3 | 6,016 | 130 | 5.9 KiB | Extended |
| Medium | 28-256-256-128-2 | 4 | 105,728 | 642 | 103.2 KiB | **Mandatory** |
| Large | 28-512-512-512-256-2 | 5 | 670,208 | 1,794 | 654.5 KiB | Extended |

These counts come from arithmetic on the layer widths. They are not measurements. Every layer input width in all three networks (28, 64, 256, 512, 128) is a multiple of four.

For scale, the earlier MNIST workload had 101,632 MACs, close to Medium. The previous project's PicoRV32 linker script defines a 1 MiB RAM region, so whether Large fits with code, activations and stack is **unverified** and will be checked in P4.

## 8. Experimental methodology and reproducibility

**Verification levels.** Every network must pass all of these before any performance number is accepted:

1. FP32 Keras model against its exported weights (reloaded model reproduces predictions within a stated tolerance).
2. INT8 model against FP32 on the full test split. The accuracy tolerance is fixed *before* quantization results are looked at.
3. NumPy integer reference against hand-checked vectors.
4. Scalar firmware against the integer reference: every layer output, every test vector, zero mismatches.
5. SIMD firmware against the same reference, with the same criterion.
6. Browser integer inference against the same reference on the same vectors.

**Controlled comparison.**

- Same networks, same quantized weights, same test vectors for scalar and SIMD.
- Same compiler, flags and firmware generator. Only the inner loop differs.
- The fair baseline is an **unrolled** scalar loop, matching the unrolling used for the SIMD loop, so the comparison isolates the hardware.

**Measured and estimated quantities are kept apart.**

| Quantity | Kind | Source |
|---|---|---|
| Clock cycles per inference | **Measured** | RTL simulation with the core's cycle counter |
| Instruction count | **Measured** | Instruction-set simulator and RTL simulation |
| Memory footprint | **Measured** | Link reports of the firmware that was run |
| LUT, flip-flop and DSP counts | **Measured** | Synthesis tool output |
| Clock frequency (Fmax) | **Estimated** | Place-and-route result, not a silicon measurement |
| Wall-clock latency and estimated time speedup | **Estimated** | Measured cycles divided by estimated frequency; not a measurement of a running device |

**Factors.** Model size (up to 3), implementation (scalar, SIMD), memory wait states (at least 0 and 16, for comparability with the earlier project; the full set is fixed in P6-A).

### Reproducibility is three different claims

| Class | Claim | How it is checked |
|---|---|---|
| R1. Bit-exact integer and RTL verification | Integer reference, scalar firmware, SIMD firmware and browser integer inference give identical outputs for every layer of every frozen test vector. | Exact equality, zero mismatches. |
| R2. Deterministic cycle counts | For a fixed firmware binary, RTL configuration and input, the cycle count repeats exactly. | Repeated runs; comparison with recorded values. Any change of compiler, flags, memory configuration or tool version can change the count, so those are pinned. |
| R3. Floating-point training reproducibility | Training is **not** expected to be bit-exact, because floating-point reductions on accelerators can differ between runs even with the same seed. Runs are compared by metric spread across seeds and by reload equivalence within documented numerical tolerances. | Tolerances are written down before comparison. |

**Environment and dependency versions** are not guessed in advance. They are recorded when first used and embedded in every results file: Python, TensorFlow/Keras, NumPy, the Colab runtime and accelerator type (P1-B), and the RISC-V toolchain, simulators and synthesis tools (P1-C, P4-A). The versions pinned by the reference repository are listed in [PROVENANCE](docs/PROVENANCE.md) and are the starting point for the hardware side.

**Repository hygiene.** A credential scan of the full tree and Git history is run before the initial push to GitHub. See ROADMAP P0.1-C.

**Reporting rules.**

- Results are written to machine-readable files by scripts, with the command that produced them.
- Tables, figures and web pages are generated from those files, not typed by hand.
- Hypotheses are reported as supported, not supported or inconclusive. Negative results are kept.
- A speed-up from an earlier project is never reused as a result of this one.

## 9. 30-day roadmap

Day 01 is 1 December 2026. Dates assume work happens on the planned days; slips are recorded in [PROGRESS.md](PROGRESS.md) and later phases are not silently compressed. Full detail, with sub-phases, deliverables, verification and completion gates, is in [ROADMAP.md](ROADMAP.md).

| Phase | Days | Focus | Status |
|---|---|---|---|
| P0 | 01-02 | Cleanup and documentation | **Complete** (1 December 2026) |
| P1 | 03-05 | Dataset and environment verification (including TPU and RISC-V toolchain smoke tests) | **In progress** (P1-A: provenance, schema and partition documented; download pending) |
| P2 | 06-10 | TPU training and FP32 evaluation | Not started |
| P3 | 11-13 | INT8 quantization and verification | Not started |
| P4 | 14-17 | Generalized scalar inference engine (including the pinned hardware submodule) | Not started |
| P5 | 18-20 | Custom SIMD integration | Not started |
| P6 | 21-24 | Hardware performance experiments | Not started |
| P7 | 25-26 | Website finalization and deployment | Not started |
| P8 | 27-29 | Technical report | Not started |
| P9 | 30 | Final release | Not started |

```mermaid
gantt
    dateFormat  YYYY-MM-DD
    axisFormat  %d %b
    section Setup
    P0 Cleanup and documentation        :done, p0, 2026-12-01, 2d
    P1 Dataset and environment checks   :active, p1, 2026-12-03, 3d
    section Model
    P2 TPU training, FP32 evaluation    :p2, 2026-12-06, 5d
    P3 INT8 quantization                :p3, 2026-12-11, 3d
    section Hardware
    P4 Generalized scalar engine        :p4, 2026-12-14, 4d
    P5 SIMD integration                 :p5, 2026-12-18, 3d
    P6 Performance experiments          :p6, 2026-12-21, 4d
    section Delivery
    P7 Website                          :p7, 2026-12-25, 2d
    P8 Technical report                 :p8, 2026-12-27, 3d
    P9 Final release                    :p9, 2026-12-30, 1d
```

Website scaffolding begins in sub-phase P0.2, and website data is updated throughout the project: training results in P2, quantization results in P3, hardware results in P4 to P6. Technical report notes accumulate throughout.

## 10. Website plan

A static research dashboard on GitHub Pages: <https://sajedulislam5840.github.io/riscv-int8-benchmark/>. **An early preview has been live since 1 December 2026 (P0.2).** It has all ten sections as clearly marked empty states, derived model arithmetic, and the quoted reference figures in a separate labelled block. It contains no result of this project. Data is added as each phase produces it, and the **final** dashboard (data binding, interactive SIMD demonstration, browser inference, deployment sign-off) is scheduled for P7.

| # | Section | Content | Data arrives |
|---|---|---|---|
| 1 | Project overview and RISC-V motivation | Question, method, why an open and extensible ISA, relation to the earlier project | P0.2 |
| 2 | Dataset statistics and feature visualization | Row counts, class balance, feature distributions | P1 |
| 3 | TPU training dashboard | Accuracy and loss versus epoch, validation metrics, ROC-AUC, training duration, runtime and device information | P2 |
| 4 | Interactive MLP architecture explorer | Layers, widths, parameters, MACs and weight bytes per model | P2 |
| 5 | FP32 versus INT8 comparison | Accuracy and AUC difference per model | P3 |
| 6 | Interactive four-lane SIMD MAC playground | Four signed byte lanes in, one INT32 sum out, showing the arithmetic of one instruction | P5 and P7 |
| 7 | Hardware benchmark dashboard | Cycles, speed-up, wait-state sweep, memory footprint, unit-only and integration cost, estimated time speed-up | P4 to P6 |
| 8 | Actual trained-model inference playground | Runs an exported trained model in the browser on verified test samples using integer arithmetic | P3 export, P7 |
| 9 | Development timeline and phase status | Phase status generated from the project's progress record | P0.2, updated throughout |
| 10 | Technical report and source links | Report, repository, pinned references | P8 and P9 |

Rules for the website:

- **All numerical results must originate from verified experiment artifacts.** Pages read the committed results files. No number is typed into a page.
- **The inference playground (8) executes an exported trained model in the browser**, on test samples that passed verification, with integer arithmetic only. Its outputs are checked automatically against the integer reference on the same samples.
- **Browser inference is a software demonstration, not execution on physical RISC-V hardware.** The page says so next to the demo. Hardware cycle counts come only from the RTL simulation results.
- Estimated quantities (clock frequency, wall-clock latency, estimated time speed-up) are labelled as estimates wherever they appear.
- An automated check compares the numbers shown on the site with the results files before deployment.

## 11. Technical report plan

A written report with the author's full name, built from sources kept in this repository.

- Notes accumulate from the start, in `docs/report/notes/`, and are not written from memory at the end.
- Planned structure: introduction, background, methodology, results, trade-off analysis, threats to validity, limitations, reproducibility appendix (R1 to R3 and environment versions).
- Every number in the report must trace to a results file and the command that produced it.
- Reproducibility audit in P8: run the documented commands from a fresh clone before the report is finalised.

## 12. Current project status

**P0 is complete as of Day 01 of 30 (1 December 2026).** That is 1 of 10 phases, or 10% of phases. The percentage counts completed phases. It is not a measure of engineering effort, and phases differ widely in size. **P1, dataset and environment verification**, is in progress. Sub-phase P1-A has documented the dataset's provenance, licence, column schema and a proposed partition ([docs/DATASET.md](docs/DATASET.md)); it is not complete, because the download, checksum and row and column counts are still to do. P1-B to P1-E have not started.

| Sub-phase | State |
|---|---|
| P0.1-A Read-only audit | Complete |
| P0.1-B Backup and documentation package | Complete, backup kept outside this repository |
| P0.1-C Cleanup and reset | Complete: the history starts with this project's documentation |
| P0.2-A Website scaffold | Complete |
| P0.2-B Early preview, link and badge | Complete: live at <https://sajedulislam5840.github.io/riscv-int8-benchmark/> |

**Day 01 accomplishments**

- Audited the earlier repository and made a verified backup.
- Restarted the repository so its history holds only this project.
- Wrote the documentation set and ten animated README graphics.
- Built a ten-section website with JSON data contracts, schemas, tests and a manual deployment workflow, and published it as an early preview.

| Item | State |
|---|---|
| Website | **Early preview only** (plan, derived model arithmetic, quoted reference figures, labelled empty result slots). The final dashboard is scheduled for P7. See [web/README.md](web/README.md) |
| Dataset | Not downloaded. Provenance, licence, column schema and a proposed partition are documented (P1-A, in progress) |
| Models | Not trained |
| Hardware submodule | Not added |
| Hardware experiments | Not started |
| Results of this project | None |

Full history is in [PROGRESS.md](PROGRESS.md).

## 13. Limitations and non-goals

**Limitations (known in advance).**

- All hardware results will come from simulation and synthesis tools. There is no silicon, and wall-clock figures are estimates.
- The baseline core is PicoRV32, which has no caches. A core with caches or tightly coupled memory could behave differently, and this project does not test that.
- The baseline core has a fast multiplier. A core with a slower multiplier would make the scalar code slower and is not tested here.
- One accelerator design, one ISA extension and one dataset family. Results may not generalise beyond them.
- Fully connected networks only, within the layer dimensions and memory the engine supports.
- The architectures are provisional and the chosen sizes are not a survey of the design space.
- If only the Medium model is completed, there is no scalability claim.
- Statistical claims are limited by the number of training seeds that quota allows. Cycle counts from RTL simulation are expected to be deterministic.
- Browser inference demonstrates the integer algorithm in software and says nothing about hardware speed.

**Non-goals.**

- State-of-the-art HIGGS accuracy or new model architectures.
- Transformers or NLP.
- Modifying the existing accelerator hardware.
- Convolutional or recurrent networks, quantization-aware training research, or new quantization methods.
- Silicon fabrication or FPGA board deployment.
- Using the TPU for inference.

## 14. Planned repository layout

This layout is a plan. Paths marked present exist; the others do not yet.

```
README.md  ROADMAP.md  PROGRESS.md  LICENSE  .gitignore
docs/PROVENANCE.md            references, pinned commits, licences, attribution
assets/                       README graphics (SVG), present
tools/gen_readme_assets.py    script that generates assets/*.svg, present
docs/report/                  report sources, notes and generated figures (planned)
environment/                  recorded versions and dependency locks     (planned)
artifacts/manifests/          checksums of checkpoints and exports       (planned)
data/                         dataset tooling only, never raw data       (planned)
training/                     Keras models and TPU training              (planned)
quantization/                 INT8 conversion, integer reference         (planned)
firmware/                     configurable inference engine              (planned)
third_party/riscv-edge-ai/    pinned submodule, added in P4-A            (planned)
experiments/                  protocols, scripts, CSV and JSON results   (planned)
web/                          static research dashboard, early preview   (live; final version in P7)
schemas/                      JSON Schemas for the data contracts, present
tests/web/                    contract, arithmetic and browser checks, present
.github/workflows/            manual Pages workflow, deploys nothing by itself, present
```

Raw data, large model checkpoints, temporary files, credentials and build output are not committed.

## 15. Provenance, licence and author

- Reference hardware: [`riscv-edge-ai`](https://github.com/sajedulislam5840/riscv-edge-ai), pinned at `da25928bd626115e85e95f6d3b799fc4e7ff1d14`.
- Licence: MIT, see [LICENSE](LICENSE). Third-party licences and dataset terms are recorded in [docs/PROVENANCE.md](docs/PROVENANCE.md).

Author: Mir Mohammad Sajedul Islam. Independent project.
