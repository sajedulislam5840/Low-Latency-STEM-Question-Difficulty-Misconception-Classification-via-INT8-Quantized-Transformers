"""Validate the JSON Schemas and the committed data files, and check the 'never zero for missing' rules.

Run from the repository root:  python3 tests/web/test_contracts.py
The negative cases below are in-memory structural checks. They are not data files and carry no results.
"""
import json, pathlib, sys
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = pathlib.Path(__file__).resolve().parents[2]
SCHEMAS = {p.stem.replace(".schema", ""): json.loads(p.read_text()) for p in sorted((ROOT / "schemas").glob("*.schema.json"))}
registry = Registry()
for name, s in SCHEMAS.items():
    registry = registry.with_resource(s["$id"], Resource.from_contents(s))

def validator(name):
    return Draft202012Validator(SCHEMAS[name], registry=registry)

failures = []
def check(cond, msg):
    print(("PASS  " if cond else "FAIL  ") + msg)
    if not cond: failures.append(msg)

# 1. every schema is itself a valid Draft 2020-12 schema
for name, s in SCHEMAS.items():
    try:
        Draft202012Validator.check_schema(s); ok = True
    except Exception as e:
        ok = False; print("   ", e)
    check(ok, f"schema {name} is valid JSON Schema")

# 2. committed data files conform to their contracts
manifest = json.loads((ROOT / "web/data/manifest.json").read_text())
check(not list(validator("data-manifest").iter_errors(manifest)), "manifest.json conforms to data-manifest")
for d in manifest["datasets"]:
    path = ROOT / "web/data" / d["path"]
    if d["available"]:
        check(path.is_file(), f"{d['id']}: file {d['path']} exists")
        errs = sorted(validator(d["contract"]).iter_errors(json.loads(path.read_text())), key=str)
        for e in errs[:5]: print("    ", list(e.absolute_path), e.message[:140])
        check(not errs, f"{d['id']}: conforms to {d['contract']}")
    else:
        check(not path.exists(), f"{d['id']}: marked unavailable and no file exists (no placeholder results)")

# 3. status semantics: nothing is complete without evidence, and statuses are not calendar-derived
status = json.loads((ROOT / "web/data/project-status.json").read_text())
for ph in status["phases"]:
    for item in [ph] + ph.get("subphases", []):
        if item["status"] == "complete":
            check(len(item["evidence"]) > 0, f"{item['id']} is complete and lists evidence")
check([p["id"] for p in status["phases"]] == [f"P{i}" for i in range(10)], "ten phases P0..P9 in order")
check(sum(p["days"]["end"] - p["days"]["start"] + 1 for p in status["phases"]) == 30, "phase day ranges cover exactly 30 days")

def progress_consistent(st):
    done = sum(1 for ph in st["phases"] if ph["status"] == "complete")
    pr = st.get("progress")
    return pr is not None and pr["completed_phases"] == done and pr["percent_of_phases"] == round(100 * done / len(st["phases"]))
check(progress_consistent(status), "progress block (completed phases, percent) matches the phase list")
bad = json.loads(json.dumps(status)); bad["progress"]["percent_of_phases"] += 5
check(not progress_consistent(bad), "a progress block that disagrees with the phases is detected")
check(all(all(sp["status"] == "complete" for sp in ph.get("subphases", [])) for ph in status["phases"] if ph["status"] == "complete"),
      "a complete phase has only complete sub-phases")
check("effort" in status["progress"]["note"], "the progress note says it is not a measure of effort")

# 4. structural negative tests for the 'missing is never zero' contract
Q = "common.schema.json#/$defs/Quantity"
def q_ok(obj):
    s = {"$ref": SCHEMAS["common"]["$id"] + "#/$defs/Quantity"}
    return not list(Draft202012Validator(s, registry=registry).iter_errors(obj))
check(not q_ok({"kind": "missing", "value": 0, "unit": "cycles", "reason": "not run"}), "missing with value 0 is rejected")
check(q_ok({"kind": "missing", "value": None, "unit": "cycles", "reason": "not run"}), "missing with null value is accepted")
check(not q_ok({"kind": "missing", "value": None, "unit": "cycles"}), "missing without a reason is rejected")
check(not q_ok({"kind": "measured", "value": None, "unit": "cycles", "artifact": "x"}), "measured with null value is rejected")
check(not q_ok({"kind": "measured", "value": 1, "unit": "cycles"}), "measured without artifact is rejected")
check(not q_ok({"kind": "reference", "value": 1, "unit": "x"}), "reference without source is rejected")
check(not q_ok({"kind": "derived", "value": 1, "unit": "x"}), "derived without formula is rejected")
check(not q_ok({"kind": "estimated", "value": 1, "unit": "x"}), "estimated without basis is rejected")
hw = {"schema_version": "1.0.0", "generated_by": "t", "group": "this_project", "workload": "w",
      "entries": [{"id": "a", "metric": "cycles", "subject": "s", "quantity": {"kind": "reference", "value": 1, "unit": "cycles",
                  "source": {"repository": "https://example.org/r", "commit": "0" * 40, "document": "d"}}}]}
check(list(validator("hardware-benchmarks").iter_errors(hw)), "reference-kind value inside this_project group is rejected")
ver = {"schema_version": "1.0.0", "generated_by": "t", "checks": [{"id": "c", "level": 4, "description": "d", "model_id": "medium", "result": "pass",
       "vectors_checked": {"kind": "missing", "value": None, "unit": "vectors", "reason": "x"},
       "mismatches": {"kind": "missing", "value": None, "unit": "mismatches", "reason": "x"}}]}
check(list(validator("verification-results").iter_errors(ver)), "verification 'pass' without a measured zero mismatch count is rejected")
st = json.loads(json.dumps(status)); st["phases"][1]["status"] = "complete"; st["phases"][1]["evidence"] = []
check(list(validator("project-status").iter_errors(st)), "a phase marked complete without evidence is rejected")

print(f"\n{len(failures)} failure(s)")
sys.exit(1 if failures else 0)
