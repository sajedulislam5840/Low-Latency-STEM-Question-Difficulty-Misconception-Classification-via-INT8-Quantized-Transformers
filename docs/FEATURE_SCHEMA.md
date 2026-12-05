# HIGGS feature schema

**Scope (Push 02 of P1-A).** The order, names, groups and class label of the HIGGS columns, as documented by the sources. Nothing here was checked against the data file: no dataset has been downloaded. Partition protocol, resource needs, preprocessing and measured statistics remain pending (see [DATASET.md](DATASET.md) section 9).

**Sources read on 5 December 2026 (UTC).** The UCI dataset page, the original paper on nature.com and its arXiv preprint (references in section 10). The paper pages were read as extracted web text, in which some symbols and formulas were garbled, so statements about the paper are limited to what could be read.

**Machine-readable copy:** [`schemas/higgs-feature-schema.json`](../schemas/higgs-feature-schema.json), checked by `tests/data/test_higgs_feature_schema.py`.

## 0. How to read the labels

| Label | Meaning |
|---|---|
| **Official** | Stated by the UCI dataset page |
| **Paper** | Stated in the original paper (Nature Communications or arXiv text) |
| **Paper, contextual** | The paper gives relevant physical interpretation or particle-decay context for the feature, but does not explicitly define its exact construction. Where a row uses this label it has three separate parts: what the feature name suggests, the paper-supported context, and the exact construction, which remains unverified |
| **Paper, general** | Follows from the paper's general description (momentum as pT plus angles); no per-feature definition is given |
| **Name only** | Only the name is documented; no meaning could be verified |
| **Project** | An identifier or numbering chosen by this project |
| **Unverified** | Not established by the sources read |

## 1. Dataset structure overview

The file holds 29 columns per event: 1 class label followed by 28 input features, in this order. The first 21 features are low-level and the last 7 are high-level. **Official** (UCI: "the first column is the class label ... followed by the 28 features (21 low-level features then 7 high-level features)").

| Block | CSV columns (one-based) | Count |
|---|---|---|
| Class label | 1 | 1 |
| Low-level features | 2 to 22 | 21 |
| High-level features | 23 to 29 | 7 |
| **Total** | 1 to 29 | **29** |

UCI also writes "the first 21 features (columns 2-22)", which agrees with the table.

## 2. Label definition

| Value | Meaning | Status |
|---|---|---|
| 1 | Signal: a process that produces Higgs bosons | Official |
| 0 | Background: a process that does not | Official |

In the paper's benchmark the signal process is a heavy neutral Higgs decaying through a charged Higgs to W bosons and a light Higgs that decays to a b-quark pair, and the background is top-quark pair production with the same final-state particles (**Paper**). The paper states the HIGGS data are about 53% positive examples. That is the paper's statement, not a measured value of the file.

## 3. Numbering used here (project-defined)

Two numberings appear in this repository, and both are written out so they cannot be confused:

- **CSV position (one-based):** the label is 1 and the features are 2 to 29. The JSON file also gives the zero-based index (label 0, features 1 to 28).
- **Feature index (one-based):** position among the 28 input features, 1 to 28. UCI's own list of features is in this order. It is **not** the CSV column.

Feature identifiers (`lepton_pt`, `jet1_btag`, `m_wwbb`, ...) are **Project** names for stable machine use. The official names are kept alongside them. The order is the file order and is never sorted.

## 4. Complete ordered feature table

Every row: group is **Official**, official name is **Official**, position is **Official** (order as listed by UCI). The tag in the meaning column says how well that meaning is supported.

| CSV position | Feature index | Feature name (identifier) | Feature group | Scientific meaning | Source |
|---|---|---|---|---|---|
| 2 | 1 | `lepton_pt` (lepton pT) | low-level | [Paper] Transverse momentum of the single observed lepton (an electron or a muon). | UCI, paper, arXiv |
| 3 | 2 | `lepton_eta` (lepton eta) | low-level | [Paper, general] Pseudorapidity of the lepton. The paper describes particle momentum as pT plus two angles, with pseudorapidity used at hadron colliders; it gives no per-feature definition. | UCI, paper |
| 4 | 3 | `lepton_phi` (lepton phi) | low-level | [Paper, general] Azimuthal angle of the lepton. The paper gives no per-feature definition. | UCI, paper |
| 5 | 4 | `missing_energy_magnitude` (missing energy magnitude) | low-level | [Paper] Magnitude of the missing transverse momentum (the paper's term). UCI calls it 'missing energy magnitude'. | UCI, paper, arXiv |
| 6 | 5 | `missing_energy_phi` (missing energy phi) | low-level | [Name only] Azimuthal angle of the missing transverse momentum. The paper text read for this verification shows no angle for it. | UCI |
| 7 | 6 | `jet1_pt` (jet 1 pt) | low-level | [Paper] Transverse momentum of jet 1. Whether jets are ordered by pT is not stated in the sources read. | UCI, paper, arXiv |
| 8 | 7 | `jet1_eta` (jet 1 eta) | low-level | [Paper, general] Pseudorapidity of jet 1. No per-feature definition in the paper. | UCI, paper |
| 9 | 8 | `jet1_phi` (jet 1 phi) | low-level | [Paper, general] Azimuthal angle of jet 1. No per-feature definition in the paper. | UCI, paper |
| 10 | 9 | `jet1_btag` (jet 1 b-tag) | low-level | [Paper] b-tagging information for jet 1: whether the jet is consistent with originating from a b-quark. The numeric encoding is not stated in the sources read. | UCI, paper, arXiv |
| 11 | 10 | `jet2_pt` (jet 2 pt) | low-level | [Paper] Transverse momentum of jet 2. Whether jets are ordered by pT is not stated in the sources read. | UCI, paper, arXiv |
| 12 | 11 | `jet2_eta` (jet 2 eta) | low-level | [Paper, general] Pseudorapidity of jet 2. No per-feature definition in the paper. | UCI, paper |
| 13 | 12 | `jet2_phi` (jet 2 phi) | low-level | [Paper, general] Azimuthal angle of jet 2. No per-feature definition in the paper. | UCI, paper |
| 14 | 13 | `jet2_btag` (jet 2 b-tag) | low-level | [Paper] b-tagging information for jet 2: whether the jet is consistent with originating from a b-quark. The numeric encoding is not stated in the sources read. | UCI, paper, arXiv |
| 15 | 14 | `jet3_pt` (jet 3 pt) | low-level | [Paper] Transverse momentum of jet 3. Whether jets are ordered by pT is not stated in the sources read. | UCI, paper, arXiv |
| 16 | 15 | `jet3_eta` (jet 3 eta) | low-level | [Paper, general] Pseudorapidity of jet 3. No per-feature definition in the paper. | UCI, paper |
| 17 | 16 | `jet3_phi` (jet 3 phi) | low-level | [Paper, general] Azimuthal angle of jet 3. No per-feature definition in the paper. | UCI, paper |
| 18 | 17 | `jet3_btag` (jet 3 b-tag) | low-level | [Paper] b-tagging information for jet 3: whether the jet is consistent with originating from a b-quark. The numeric encoding is not stated in the sources read. | UCI, paper, arXiv |
| 19 | 18 | `jet4_pt` (jet 4 pt) | low-level | [Paper] Transverse momentum of jet 4. Whether jets are ordered by pT is not stated in the sources read. | UCI, paper, arXiv |
| 20 | 19 | `jet4_eta` (jet 4 eta) | low-level | [Paper, general] Pseudorapidity of jet 4. No per-feature definition in the paper. | UCI, paper |
| 21 | 20 | `jet4_phi` (jet 4 phi) | low-level | [Paper, general] Azimuthal angle of jet 4. No per-feature definition in the paper. | UCI, paper |
| 22 | 21 | `jet4_btag` (jet 4 b-tag) | low-level | [Paper] b-tagging information for jet 4: whether the jet is consistent with originating from a b-quark. The numeric encoding is not stated in the sources read. | UCI, paper, arXiv |
| 23 | 22 | `m_jj` (m_jj) | high-level | [Paper] Derived from the 21 low-level features (UCI). Invariant mass of two jets (the paper uses it for the hadronic W). Which two jets is not stated. | UCI, paper, arXiv |
| 24 | 23 | `m_jjj` (m_jjj) | high-level | [Name only] Derived from the 21 low-level features (UCI). Invariant mass of three jets. The paper shows its distribution but does not define which jets are combined. | UCI, arXiv |
| 25 | 24 | `m_lv` (m_lv) | high-level | [Paper] Derived from the 21 low-level features (UCI). Invariant mass of the lepton and the reconstructed neutrino (the leptonic W). The neutrino rapidity is chosen so the mass is closest to 80.4 GeV. | UCI, paper, arXiv |
| 26 | 25 | `m_jlv` (m_jlv) | high-level | [Paper, contextual] Derived from the 21 low-level features (UCI). The feature name suggests an invariant-mass quantity involving a jet, the lepton and the neutrino. Paper-supported context: the paper presents the high-level features as invariant masses in GeV, and reports that the top-quark decay t to W b gives a peak at the top-quark mass in the quantity it labels m_jlν (matched to this feature by name). Exact construction (unverified): which jet is used and how the three objects are combined are not stated in the sources read. | UCI, paper, arXiv |
| 27 | 26 | `m_bb` (m_bb) | high-level | [Paper, contextual] Derived from the 21 low-level features (UCI). The feature name suggests an invariant-mass quantity involving a pair of b-quark jets. Paper-supported context: the paper presents the high-level features as invariant masses in GeV, and expects a peak at the light-Higgs mass for the signal decay of the light Higgs to a b-quark pair. Exact construction (unverified): whether it uses one specific b-jet pair, and which jets form it, are not stated in the sources read. | UCI, arXiv |
| 28 | 27 | `m_wbb` (m_wbb) | high-level | [Paper, contextual] Derived from the 21 low-level features (UCI). The feature name suggests an invariant-mass quantity involving a W boson and the b-quark pair. Paper-supported context: the paper presents the high-level features as invariant masses in GeV, and states that the charged Higgs decays to a W and the light Higgs (which decays to a b-quark pair), with a peak expected at the charged-Higgs mass for signal. Exact construction (unverified): how the W and the b-jet pair are combined is not stated in the sources read. | UCI, arXiv |
| 29 | 28 | `m_wwbb` (m_wwbb) | high-level | [Paper, contextual] Derived from the 21 low-level features (UCI). The feature name suggests an invariant-mass quantity involving two W bosons and the b-quark pair. Paper-supported context: the paper presents the high-level features as invariant masses in GeV, and states that the neutral heavy Higgs decays to a W and the charged Higgs, with a peak expected at the neutral-Higgs mass for signal. Exact construction (unverified): how the two W bosons and the b-jet pair are combined is not stated in the sources read. | UCI, arXiv |

## 5. Low-level versus high-level features

- **Low-level (features 1 to 21, CSV 2 to 22).** UCI describes them as kinematic properties measured by the particle detectors. The data are simulated (Monte Carlo, with a detector simulation per the paper), so these are simulated detector-level quantities. The paper says they are the momentum of each observed particle, the missing transverse momentum and b-tagging information for each jet.
- **High-level (features 22 to 28, CSV 23 to 29).** UCI describes them as functions of the first 21 features, derived by physicists to help separate the two classes. The paper shows them as invariant masses in GeV. Being functions of the low-level features, they are derived, not independently measured.
- The paper's interest is whether deep networks can do without hand-built high-level features. This project does not rely on that question.

## 6. Data types as documented

UCI lists the dataset feature type as **Real**. Its per-variable table is empty (no names, roles, types or units). So a per-feature type is **not** documented, and the JSON file records `real` as dataset-level only. The label is a binary value (**Official**: 1 or 0). The storage type of the label in the file (integer or float text) is **Unverified**.

## 7. Units (only where verified)

- **GeV** for transverse momenta (lepton, jets, missing transverse momentum) and for the seven masses: **Paper** (figures and selection cuts).
- **Angles** (eta, phi): the paper gives no unit. eta is a dimensionless pseudorapidity. The unit of phi is **Unverified** (radians are likely).
- **b-tag:** no unit and no stated numeric encoding. **Unverified**.
- UCI's units field is empty for every variable.

## 8. Missing values, header and delimiter

- **Missing values:** UCI states there are none ("no" for every variable). This is **source-declared, not measured**.
- **Header row:** UCI does not mention one. Its description says the first column is the class label, which suggests the file starts with data, but that is an inference. Whether a header exists is **Unverified** and is recorded as such in the JSON file (`present: null`). No header is invented here. It is to be checked on the downloaded file in a later push.
- **Delimiter:** not stated in the UCI text. A comma is implied by the `.csv` file name. **Unverified**.

## 9. Scientific background

The paper compares Bayesian decision trees and neural networks on distinguishing a signal that produces Higgs bosons from a background without them, using simulated 8 TeV proton collisions (MadGraph5 for events, Pythia for showers, Delphes for the detector; **Paper**). Event selection in the paper requires exactly one electron or muon and at least four jets, with at least two b-tagged (**Paper**). Hence the lepton block, four jet blocks and missing momentum in the low-level list.

The high-level masses reconstruct intermediate particles: the leptonic W (m_lv), the hadronic W (m_jj), the top-quark decay (m_jlv), the light Higgs (m_bb), the charged Higgs (m_wbb) and the heavy neutral Higgs (m_wwbb) (**Paper**; each peak is described only for the signal or background process named in the paper). For m_jlv, m_bb, m_wbb and m_wwbb the paper gives this physical context but not the exact construction, so they are classified **Paper, contextual**, and the construction is an inference from the names.

**Limitations, stated rather than guessed:**

- The paper does not give a named list of the 21 low-level features. Their names and order come from UCI alone.
- The paper does not define which three jets form m_jjj, nor which jets enter m_jj, m_jlv and m_bb. The m_jjj meaning is therefore "name only" beyond being a three-jet invariant mass implied by its name.
- Whether jets are ordered by pT is not stated in the sources read.
- The paper's figure labels are matched to UCI's feature names by name (for example Mjlν to m_jlv). That mapping is **Project**, not stated by either source.
- UCI says the names are explained in the paper ("for more detailed information about each feature see the original paper"), but the paper text read does not give a per-feature definition for every one. The missing detail is documented here as missing.
- The paper reports standardizing inputs for its own networks. That is recorded for context only. **No preprocessing choice is made in this push.**

## 10. Source references

All read on 5 December 2026 (UTC).

1. UCI Machine Learning Repository, HIGGS (label definition, column order, names, 21 + 7 grouping, no missing values): <https://archive.ics.uci.edu/dataset/280/higgs>
2. Baldi, P., Sadowski, P., & Whiteson, D. (2014). Searching for exotic particles in high-energy physics with deep learning. *Nature Communications*, 5, 4308: <https://doi.org/10.1038/ncomms5308>
3. Preprint of the same paper, arXiv:1402.4735: <https://arxiv.org/abs/1402.4735>

Full provenance and licence: [DATASET.md](DATASET.md). Citations for the dataset and the paper are in DATASET.md section 6.
