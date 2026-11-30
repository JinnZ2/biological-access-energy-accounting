"""Register hygiene checks (work order §8, §10, §16).

Fails if: a register is not valid JSON; a source record lacks a §8 field;
an unknown or unmeasured quantity is stored as 0; a class or status is outside
its declared vocabulary; a cross-reference points at a missing id.
"""
import json, pathlib, re, sys

R = pathlib.Path(__file__).resolve().parents[1] / "registers"
SRC_FIELDS = ["source_id", "source_title", "source_url", "publisher", "authors", "publication_date",
              "dataset_version", "retrieval_date", "original_units", "measurement_method", "measurement_period",
              "geographic_coverage", "population_coverage", "system_boundary", "functional_unit",
              "included_processes", "excluded_processes", "funding_provenance", "data_availability",
              "known_limitations", "uncertainty", "licensing", "independent_verification_status"]
errors = []

def load(name):
    try:
        return json.loads((R / name).read_text())
    except Exception as e:  # noqa: BLE001
        errors.append(f"{name}: {e}")
        return None

src = load("SOURCE_REGISTER.json") or []
for s in src:
    miss = [f for f in SRC_FIELDS if f not in s]
    if miss:
        errors.append(f"{s.get('source_id')}: missing {miss}")

unk = load("UNKNOWN_REGISTER.json") or {}
vocab = set(unk.get("status_vocabulary", []))
uids = set()
for u in unk.get("unknowns", []):
    uids.add(u["unknown_id"])
    if u["resolution_status"] not in vocab:
        errors.append(f"{u['unknown_id']}: status {u['resolution_status']} not in vocabulary")
    for b in ("known_lower_bound", "known_upper_bound"):
        if u[b] == 0:
            errors.append(f"{u['unknown_id']}: {b} is 0; unknown must be null unless 0 is a measured bound")

dep = load("ENERGY_DEPENDENCY_REGISTER.json") or {}
for e in dep.get("edges", []):
    if e["quantity"] == 0 and e["quantity_status"] != "OBSERVED":
        errors.append(f"{e['edge_id']}: unmeasured quantity stored as 0")

den = load("DENOMINATOR_REGISTER.json") or {}
classes = set(den.get("classes", {}))
for p in den.get("pairs", []):
    for k in ("unit_class", "boundary_class"):
        if p[k] not in classes:
            errors.append(f"{p['pair_id']}: {k} {p[k]} not a declared class")

tr = load("TRANSFORMATION_REGISTER.json") or []
tids = {t["transformation_id"] for t in tr}
for t in tr:
    if t["class"] not in classes:
        errors.append(f"{t['transformation_id']}: class {t['class']} not declared")

text = "".join((R / f).read_text() for f in sorted(p.name for p in R.glob("*.json")))
for ref in set(re.findall(r"\bU-\d{3}\b", text)) - uids:
    errors.append(f"dangling unknown reference {ref}")
for ref in set(re.findall(r"\bT-\d{3}\b", text)) - tids:
    errors.append(f"dangling transformation reference {ref}")

for e in errors:
    print("FAIL", e)
print(f"{len(errors)} problem(s); {len(src)} sources, {len(uids)} unknowns, {len(tids)} transformations")
sys.exit(1 if errors else 0)
