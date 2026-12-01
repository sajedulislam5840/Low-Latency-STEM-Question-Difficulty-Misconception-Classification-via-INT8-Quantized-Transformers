# Provenance

Where everything this project builds on comes from, what exactly was used, and under what terms. Verified facts are separated from items still to be verified.

## 1. Reference hardware repository

| | |
|---|---|
| Repository | https://github.com/sajedulislam5840/riscv-edge-ai |
| Pinned commit (full SHA) | `da25928bd626115e85e95f6d3b799fc4e7ff1d14` |
| Verified | 1 December 2026, with `git ls-remote` for both `HEAD` and `refs/heads/main`, and by the `HEAD` of a read-only shallow clone |
| Commit subject | "README: headline claim and badges, results graphic, current demo screenshot, full author name" |
| Author and licence | Same author as this project. MIT licence (`LICENSE`: "Copyright (c) 2026 Mir Mohammad Sajedul Islam") |
| How it is used | **Unmodified.** To be added as a Git submodule at `third_party/riscv-edge-ai/`, pinned to the SHA above, in sub-phase **P4-A**, because scalar RTL simulation (P4) already needs it. It has **not been added yet.** |
| Before P4-A | A plain read-only clone at the pinned SHA is used for the toolchain smoke test (P1-C). It is not a submodule. |
| Modification policy | The reference repository is never modified by this project. Adaptations are made in this repository. |
| Updating the pin | Only by explicit owner approval, recorded in PROGRESS.md and in this file with the old and new SHA. |

**Reference results are quoted, not re-run.** The README of this project quotes figures from the reference repository's `BENCHMARKS.md` and `README.md` at the pinned commit:

- Cycles and instructions (measured in simulation there): 4.58x instructions, 4.47x cycles (2,583,289 vs 577,451), 4.27x with 16 wait states; MNIST 98.23% / 98.21%.
- Hardware cost, at two levels: MAC unit alone on ECP5 (419 LUT4, 34 flip-flops, 4 DSP); complete core without the unit (1,942 LUT4, 924 FF, 4 DSP, 82.1 to 84.8 MHz) and with the unit (2,487 LUT4, 958 FF, 8 DSP, 69.7 to 72.8 MHz). The difference between the last two rows is computed in this project's README.
- Estimated wall-clock latency: about 30.5 ms scalar at 84.8 MHz and about 7.9 ms with the unit at 72.8 MHz, about 3.8x, which that repository states is an estimate that ignores the memory system.

None of these has been reproduced here. Reproducing the cycle counts is part of sub-phase P1-C.

**Third-party component inside the reference repository.** PicoRV32 (RISC-V core), at `hardware/third_party/picorv32/`, unmodified according to that repository's README. Licence: ISC, "Copyright (C) 2015 - 2021 Claire Xenia Wolf" (from the `COPYING` file at that path). The ISC notice must be kept with any redistribution of that file.

**Toolchain versions pinned by the reference repository at the pinned commit** (read from `firmware/setup_toolchain.sh` and `.github/workflows/ci.yml`; these are that repository's pins, not yet verified to run in this project's environment):

| Component | Pinned version |
|---|---|
| RISC-V GCC (xPack `riscv-none-elf-gcc`) | 14.2.0-3 |
| Spike (`riscv-isa-sim`) | tag v1.1.0 |
| Device tree compiler (`dtc`) | v1.7.2 (built by the setup script) |
| flex (build dependency of the setup script) | 2.6.4 |
| Python (CI) | 3.13 |
| NumPy (CI) | 2.5.3 |
| yowasp-yosys | 0.70.0.0.post1259 |
| yowasp-nextpnr-ice40, yowasp-nextpnr-ecp5 | 0.11.1.0.post826 |

This project records its own versions when each tool is first used (P1-B, P1-C, P4-A) in `environment/` and in every results file.

## 2. Repository history

| | |
|---|---|
| Repository | https://github.com/sajedulislam5840/riscv-int8-benchmark (this repository) |
| History | On 1 December 2026 the repository's earlier contents and history were removed by owner decision. The history starts with this project's documentation. |
| Verified remote state | `main` = `5f8025cbd08e24808d9546609a71c0c2e2e681d0`, one commit, 17 tracked files, checked on 1 December 2026. |
| Earlier commits | Not ancestors of `main`. Commits that existed before the restart may remain fetchable by SHA on GitHub until it garbage-collects them. One of them was amended earlier to remove automatically added co-author trailers. See PROGRESS.md. |
| Backup | A private backup of the previous contents exists outside this repository. It is not part of this project and is not published. |
| Licence | MIT, see `LICENSE`. |
| Reuse | Nothing from the previous contents is used by this project. |

## 3. Documentation package versions

| Version | Identified by | SHA-256 | Note |
|---|---|---|---|
| v1 | `riscv-int8-benchmark-docs.zip` | `5598031ab18b07a85669a5675e97c1bfa1fe6be2b32013e9709f3e86162e4563` | First package, preserved unchanged |
| v2 | `riscv-int8-benchmark-docs-v2.zip` | `620f83dc77b41ad6350d38de6b601793092e0e05686b784c551a9812e244817a` | Revised after review; approved by the owner |
| v3 | The six files as committed in the P0.1-C cleanup commit | n/a (identified by the Git commit, not by an archive) | Version 2 updated only for the decision to reuse this repository: repository URLs, publication steps, provenance and status |

## 4. Dataset

| | |
|---|---|
| Name | HIGGS |
| Expected source | UCI Machine Learning Repository |
| Expected size | About 11 million samples, 28 features, binary label |
| Citation (to be verified) | Baldi, Sadowski and Whiteson, "Searching for exotic particles in high-energy physics with deep learning", Nature Communications 5, 4308 (2014) |
| Licence | **Not yet verified.** To be read from the source in P1-A before any download or redistribution. |
| Status | **Not downloaded.** Raw data will never be committed to this repository. |

All details in this section come from prior knowledge and are unverified until P1-A. They are given as plans, not facts.

## 5. Planned software (versions recorded when first used)

| Component | Planned use | Licence |
|---|---|---|
| TensorFlow / Keras | Training on Colab TPU | To be recorded when pinned |
| NumPy | Integer reference model, tooling | To be recorded when pinned |
| RISC-V GCC, Spike, Yosys (CXXRTL), nextpnr | Firmware build, instruction-set simulation, RTL simulation, synthesis | Starting from the reference repository's pins above; recorded when first used |

Exact versions and licences are added to this file at the sub-phase where each is first used.

## 6. Attribution

- Author: Mir Mohammad Sajedul Islam. Independent project.
- This repository: MIT licence, see [LICENSE](../LICENSE).
- Any third-party code, data or text added later is recorded here at the time it is added, with its source, licence and the file it affects.

## 7. How this file was verified

| Fact | Method |
|---|---|
| Reference SHA | `git ls-remote https://github.com/sajedulislam5840/riscv-edge-ai.git HEAD refs/heads/main`, and `git rev-parse HEAD` in a read-only shallow clone |
| Reference licences | Read `LICENSE` and `hardware/third_party/picorv32/COPYING` in the clone |
| Reference figures and hardware cost levels | Read `BENCHMARKS.md` and `README.md` in the clone (quoted, not re-run) |
| Reference toolchain pins | Read `firmware/setup_toolchain.sh` and `.github/workflows/ci.yml` in the clone |
