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
    if t.get("conversion_basis") not in {"EXACT", "EMPIRICAL", "MODEL_DERIVED", "UNRESOLVED"}:
        errors.append(f"{t['transformation_id']}: conversion_basis {t.get('conversion_basis')} invalid")
    if t.get("conversion_basis") == "EXACT" and not t.get("nist_reference"):
        errors.append(f"{t['transformation_id']}: EXACT conversion needs a cited reference with version/date")
    O9 = ["conversion_constant_provenance", "conversion_constant_classification", "application_classification",
          "accounting_convention_provenance", "applicable_energy_source", "convention_version_and_effective_dates",
          "physical_quantities_represented", "physical_quantities_excluded", "rounding_uncertainty", "revalidation_conditions"]
    miss = [f for f in O9 if f not in t]
    if miss:
        errors.append(f"{t['transformation_id']}: missing Decision O-9 fields {miss}")
    CLS = {"T01_EXACT", "T02_EMPIRICAL", "T03_MODEL_DERIVED", "T04_CONVENTION"}
    if t.get("conversion_constant_classification") not in CLS:
        errors.append(f"{t['transformation_id']}: constant classification invalid")
    if t.get("application_classification") not in CLS | {"NONE"}:
        errors.append(f"{t['transformation_id']}: application classification invalid")
    if t.get("application_classification") == "T04_CONVENTION":
        for f in ("accounting_convention_provenance", "convention_version_and_effective_dates", "physical_quantities_excluded"):
            if str(t.get(f, "n.a.")).startswith("n.a."):
                errors.append(f"{t['transformation_id']}: T04 application needs {f} (Decision O-9)")
    if t["class"] not in classes:
        errors.append(f"{t['transformation_id']}: class {t['class']} not declared")

# BAEA-002 checks
for x in src:
    cats = x.get("evidence_categories", [])
    if not cats or not set(cats) <= {"A", "B", "C", "NOT_CLASSIFIED"}:
        errors.append(f"{x['source_id']}: evidence_categories {cats} invalid")

cor = load("ENERGY_CHANNEL_LAYER_CORRESPONDENCE_REGISTER.json") or {}
px = load("PHYSICAL_EXPENDITURE_REGISTER.json") or {}
pxids = {e["expenditure_id"] for e in px.get("expenditures", [])}
structs = cor.get("structures", {})
channels = set(structs.get("EC-v1", {}).get("items", {}))
for c in cor.get("correspondences", []):
    cid = c["correspondence_id"]
    if c.get("physical_quantity") is not None:
        errors.append(f"{cid}: correspondence records must not hold quantities (BAEA-002 §6, §8)")
    if c["energy_channel"] not in channels:
        errors.append(f"{cid}: unknown channel {c['energy_channel']}")
    for l in c["layers"]:
        if l["layer"] not in structs.get(l["version"], {}).get("items", {}):
            errors.append(f"{cid}: layer {l} not in structure {l['version']}")
    for r in c["physical_expenditure_refs"]:
        if r not in pxids:
            errors.append(f"{cid}: dangling expenditure {r}")
    if "monetary" in c["allocation_method"].lower() and c["evidence_basis"] == "OBSERVED":
        errors.append(f"{cid}: monetary allocation cannot carry evidence_basis OBSERVED (BAEA-002 §13)")
for e in px.get("expenditures", []):
    refs = {c["correspondence_id"] for c in cor.get("correspondences", []) if e["expenditure_id"] in c["physical_expenditure_refs"]}
    if refs != set(e["referenced_by"]):
        errors.append(f"{e['expenditure_id']}: referenced_by {sorted(e['referenced_by'])} != actual {sorted(refs)}")

reg = load("MEASUREMENT_REGIME_REGISTER.json") or {}
for g in reg.get("regimes", []):
    for t in g["applicable_transformations"]:
        if t not in tids:
            errors.append(f"{g['regime_id']}: dangling transformation {t}")
for v in reg.get("verification_obligations", []):
    vid = v["obligation_id"]
    if v["status"] == "CLOSED" and not v.get("closure_evidence"):
        errors.append(f"{vid}: CLOSED without closure_evidence (primary-source rule, MC-004)")
    for c in v.get("per_institution_checks", []):
        if c["status"] == "CLOSED" and not c.get("evidence"):
            errors.append(f"{vid}/{c['institution']}: CLOSED without evidence")
    if v.get("per_institution_checks") and v["status"] == "CLOSED" and any(c["status"] != "CLOSED" for c in v["per_institution_checks"]):
        errors.append(f"{vid}: CLOSED while a per-institution check is open (MC-004)")

# Case-study registers (BAEA-003 §4, §13, §21). Missing directory is allowed.
CS = R.parent / "case_studies"
gids = {e["edge_id"] for e in dep.get("edges", [])}
cs_text, cs_ids = "", set()
ID_KEYS = ("assumption_id", "relationship_id", "mechanism_id", "condition_id", "revision_id",
           "measurement_id", "change_id", "revalidation_id")
def walk(o, path, f):
    if isinstance(o, dict):
        for k, v in o.items():
            if "probab" in k.lower():
                errors.append(f"{f}: field {path}/{k} assigns a probability (BAEA-003 §13)")
            walk(v, f"{path}/{k}", f)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            walk(v, f"{path}[{i}]", f)
    elif o == 0 and not isinstance(o, bool):
        errors.append(f"{f}: {path} is numeric 0; unknown or unmeasured quantities must not be 0")
for f in sorted(CS.glob("*/registers/*.json")) if CS.exists() else []:
    rel = f.relative_to(R.parent)
    try:
        d = json.loads(f.read_text())
    except Exception as e:  # noqa: BLE001
        errors.append(f"{rel}: {e}"); continue
    cs_text += f.read_text()
    walk(d, "", rel)
    for recs in (v for v in d.values() if isinstance(v, list)):
        for x in recs:
            if isinstance(x, dict):
                for k in ID_KEYS:
                    if k in x:
                        cs_ids.add(x[k])
    for a in d.get("assumptions", []):
        if a["assumption_class"] not in d.get("assumption_classes", {}):
            errors.append(f"{a['assumption_id']}: class {a['assumption_class']} not declared")
    for m in d.get("mechanisms", []):
        if m["evidence_basis"] not in d.get("evidence_basis_vocabulary", []):
            errors.append(f"{m['mechanism_id']}: evidence_basis {m['evidence_basis']} not in vocabulary")
        if m.get("public_detail_level") != "AGGREGATE":
            errors.append(f"{m['mechanism_id']}: public_detail_level must be AGGREGATE (BAEA-003 §13)")
    tv = set(d.get("temporal_compatibility_vocabulary", []))
    for x in d.get("measurements", []) + d.get("revalidations", []):
        st = x.get("temporal_compatibility_status")
        if st is not None and st not in tv:
            errors.append(f"{rel}: status {st} not in temporal_compatibility_vocabulary")
    for x in d.get("measurements", []):
        if x.get("physical_measurement_interval") is not None and x.get("physical_measurement_interval") == x.get("publication_date"):
            errors.append(f"{x['measurement_id']}: publication date substituted for measurement interval (BAEA-003-A §2)")
for ref in set(re.findall(r"\bG-\d{3}\b", cs_text)) - gids:
    errors.append(f"dangling dependency edge reference {ref}")
for ref in set(re.findall(r"\b(?:FA|CD|IS|RC|FR|TP|CC|AR)-\d{3}\b", cs_text)) - cs_ids:
    errors.append(f"dangling case-study reference {ref}")

text = "".join((R / f).read_text() for f in sorted(p.name for p in R.glob("*.json")))
for ref in set(re.findall(r"\bU-\d{3}\b", text + cs_text)) - uids:
    errors.append(f"dangling unknown reference {ref}")
for ref in set(re.findall(r"\bT-\d{3}\b", text)) - tids:
    errors.append(f"dangling transformation reference {ref}")

for e in errors:
    print("FAIL", e)
print(f"{len(errors)} problem(s); {len(src)} sources, {len(uids)} unknowns, {len(tids)} transformations")
sys.exit(1 if errors else 0)
