"""Structural checks for schemas/higgs-feature-schema.json.

Run from the repository root:  python3 tests/data/test_higgs_feature_schema.py
Standard library only. It reads the schema file and nothing else: no dataset is downloaded or opened.
"""
import json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
doc = json.loads((ROOT / "schemas/higgs-feature-schema.json").read_text())
feats = doc["features"]
failures = []

def check(cond, msg):
    print(("PASS  " if cond else "FAIL  ") + msg)
    if not cond:
        failures.append(msg)

# the order below is the exact order UCI lists the 28 features (checked 5 December 2026)
UCI_ORDER = ["lepton pT", "lepton eta", "lepton phi", "missing energy magnitude", "missing energy phi",
             "jet 1 pt", "jet 1 eta", "jet 1 phi", "jet 1 b-tag", "jet 2 pt", "jet 2 eta", "jet 2 phi", "jet 2 b-tag",
             "jet 3 pt", "jet 3 eta", "jet 3 phi", "jet 3 b-tag", "jet 4 pt", "jet 4 eta", "jet 4 phi", "jet 4 b-tag",
             "m_jj", "m_jjj", "m_lv", "m_jlv", "m_bb", "m_wbb", "m_wwbb"]

check(len(feats) == 28, "exactly 28 input feature definitions")
check(sum(f["group"] == "low_level" for f in feats) == 21, "exactly 21 low-level features")
check(sum(f["group"] == "high_level" for f in feats) == 7, "exactly 7 high-level features")
check(isinstance(doc["label"], dict) and doc["label"]["id"] == "label", "exactly one label definition")
check(sorted(v["value"] for v in doc["label"]["values"]) == [0, 1], "label values are 0 and 1")
meaning = {v["value"]: v["meaning"] for v in doc["label"]["values"]}
check(meaning[1].startswith("signal") and meaning[0].startswith("background"), "1 = signal, 0 = background")
check(doc["csv"]["column_count"] == 29 and 1 + len(feats) == 29, "29 CSV columns = 1 label + 28 features")
c = doc["counts"]
check((c["csv_columns"], c["labels"], c["features"], c["low_level_features"], c["high_level_features"]) == (29, 1, 28, 21, 7),
      "declared counts are 29 / 1 / 28 / 21 / 7")

pos = [f["csv_position"] for f in feats]
idx0 = [f["csv_index_0based"] for f in feats]
fidx = [f["feature_index"] for f in feats]
check(len(set(pos)) == 28 and len(set(idx0)) == 28 and len(set(fidx)) == 28, "feature positions are unique")
check(len({f["id"] for f in feats}) == 28, "feature identifiers are unique")
check(pos == list(range(2, 30)), "csv_position runs 2..29 in file order (one-based)")
check(idx0 == list(range(1, 29)), "csv_index_0based runs 1..28 in file order (zero-based)")
check(fidx == list(range(1, 29)), "feature_index runs 1..28 in file order")
check(all(p == i + 1 for p, i in zip(pos, idx0)), "one-based and zero-based positions are consistent")
check(doc["label"]["csv_position"] == 1 and doc["label"]["csv_index_0based"] == 0, "label is at position 1 (one-based) / 0 (zero-based)")
check([f["official_name"] for f in feats] == UCI_ORDER, "feature names are in the UCI order, not sorted")
check([f["id"] for f in feats] != sorted(f["id"] for f in feats), "features were not reordered alphabetically")
check(all(f["group"] == "low_level" for f in feats[:21]) and all(f["group"] == "high_level" for f in feats[21:]),
      "first 21 are low-level, last 7 are high-level")
check(all(f["kind"] == ("detector_level" if f["group"] == "low_level" else "derived") for f in feats),
      "low-level = detector level, high-level = derived")
check(all(f["id_status"] == "project_defined" for f in feats), "identifiers are marked project-defined")
check(doc["csv"]["header_row"]["present"] is None and doc["csv"]["header_row"]["status"] == "unverified",
      "header row is recorded as unverified, not invented")
check(all(f["sources"] and all(s in doc["sources"] for s in f["sources"]) for f in feats), "every feature cites a listed source")
check(all(f["meaning_status"] in doc["status_vocabulary"] for f in feats), "every meaning status is in the vocabulary")
check(all(f["unit_status"] in doc["status_vocabulary"] for f in feats), "every unit status is in the vocabulary")
check(all((f["unit"] is None) == (f["unit_status"] in ("unverified", "not_applicable")) for f in feats),
      "a unit is given only where the source states it")
check(all(not isinstance(v, (int, float)) or isinstance(v, bool) or k in ("csv_position", "csv_index_0based", "feature_index")
          for f in feats for k, v in f.items()), "no numeric measurement is stored in any feature definition")

# conservative classification of features whose exact construction the paper does not define
CONTEXTUAL = ["m_jlv", "m_bb", "m_wbb", "m_wwbb"]
by_id = {f["id"]: f for f in feats}
check(all(i in by_id for i in CONTEXTUAL), "the four contextual features exist")
check(all(by_id[i]["meaning_status"] == "paper_contextual" for i in CONTEXTUAL),
      "m_jlv, m_bb, m_wbb and m_wwbb are classified paper_contextual")
check(all(by_id[i]["meaning_status"] != "paper_stated" for i in CONTEXTUAL),
      "none of the four is classified paper_stated")
check("paper_contextual" in doc["status_vocabulary"], "paper_contextual is defined in the status vocabulary")
MARKERS = ["The feature name suggests", "Paper-supported context:", "Exact construction (unverified):"]
check(all(all(k in by_id[i]["meaning"] for k in MARKERS) for i in CONTEXTUAL),
      "each of the four has the three parts: name suggests, paper-supported context, unverified construction")
def in_order(text):
    pos = [text.find(k) for k in MARKERS]
    return all(p >= 0 for p in pos) and pos == sorted(pos)
check(all(in_order(by_id[i]["meaning"]) for i in CONTEXTUAL),
      "the three parts appear in that order, with the name-based reading first")
check(all("Invariant mass of" not in by_id[i]["meaning"] and "Invariant-mass combination" not in by_id[i]["meaning"] for i in CONTEXTUAL),
      "no description states a construction as fact (no 'Invariant mass of ...' assertion)")
check(sorted(f["id"] for f in feats if f["meaning_status"] == "paper_contextual") == sorted(CONTEXTUAL),
      "paper_contextual is used for exactly these four features")
check(by_id["m_jjj"]["meaning_status"] == "name_only", "m_jjj stays name_only")

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
