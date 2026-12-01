"""Register hygiene checks (work order §8, §10, §16).

Fails if: a register is not valid JSON; a source record lacks a §8 field;
an unknown or unmeasured quantity is stored as 0; a class or status is outside
its declared vocabulary; a cross-reference points at a missing id.
"""
import hashlib, json, math, pathlib, re, sys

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

# Top-level zero and unknown semantics (BAEA-003-R2 R19), from an independently versioned contract
BOUND_CONTRACT_PATH = R.parent / "contracts" / "UNKNOWN_BOUND_SEMANTICS_v1.json"
try:
    BC = json.loads(BOUND_CONTRACT_PATH.read_text())
except Exception as e:  # noqa: BLE001
    errors.append(f"bound contract {BOUND_CONTRACT_PATH.name}: {e}")
    BC = {}
BZERO, BNONZERO, BNULL = set(BC.get("zero_statuses", [])), set(BC.get("nonzero_statuses", [])), set(BC.get("null_statuses", []))

def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)

def check_bounds(u):
    uid = u.get("unknown_id")
    for b in ("known_lower_bound", "known_upper_bound"):
        v, st = u.get(b), u.get(f"{b}_status", BC.get("default_when_status_absent", "UNKNOWN_BOUND"))
        basis = str(u.get(f"{b}_basis") or "").strip()
        if st not in BZERO | BNONZERO | BNULL:
            errors.append(f"{uid}: {b}_status {st} not in bound contract (R2 R19)"); continue
        if v is not None and not (_num(v) and math.isfinite(v)):
            errors.append(f"{uid}: {b} is not a finite number or null (R2 R19)"); continue
        if v == 0 and st not in BZERO:
            errors.append(f"{uid}: {b} is 0 without a zero status; unknown must be null unless 0 is a measured or established bound (R2 R19)")
        elif st in BZERO and v != 0:
            errors.append(f"{uid}: {b}_status {st} but value is {v}; a legitimate zero must not become null or another number (R2 R19)")
        elif st in BZERO and not basis:
            errors.append(f"{uid}: {b}_status {st} without {b}_basis (R2 R19)")
        elif st in ("UNKNOWN_BOUND", "NOT_MEASURED") and v is not None:
            errors.append(f"{uid}: {b} is {v} with status {st}; an unknown must not become a number (R2 R19)")
        elif st == "BELOW_DETECTION_FLOOR":
            fl = u.get(f"{b}_detection_floor")
            if v is not None or not (_num(fl) and math.isfinite(fl) and fl > 0):
                errors.append(f"{uid}: {b} BELOW_DETECTION_FLOOR needs a null value and a positive {b}_detection_floor (R2 R19)")
        elif st in BNONZERO and (v is None or v == 0 or not basis):
            errors.append(f"{uid}: {b}_status {st} needs a nonzero value and {b}_basis (R2 R19)")

unk = load("UNKNOWN_REGISTER.json") or {}
vocab = set(unk.get("status_vocabulary", []))
uids = set()
for u in unk.get("unknowns", []):
    uids.add(u["unknown_id"])
    if u["resolution_status"] not in vocab:
        errors.append(f"{u['unknown_id']}: status {u['resolution_status']} not in vocabulary")
    if int(u["unknown_id"][2:]) >= 22:  # BAEA-003 onward (BAEA-003-R1 R13)
        for k in ("variable", "required_evidence", "applicable_boundary", "revalidation_condition"):
            if not str(u.get(k, "")).strip():
                errors.append(f"{u['unknown_id']}: {k} missing (BAEA-003-R1 R13)")
    check_bounds(u)

dep = load("ENERGY_DEPENDENCY_REGISTER.json") or {}
for e in dep.get("edges", []):
    q, qs = e.get("quantity"), e.get("quantity_status")
    if q == 0 and qs != "OBSERVED" and qs not in BZERO:
        errors.append(f"{e['edge_id']}: unmeasured quantity stored as 0")
    if q is not None and qs == "NOT_MEASURED":
        errors.append(f"{e['edge_id']}: quantity {q} with quantity_status NOT_MEASURED; an unknown must not become a number (BAEA-003-R2 R19)")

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

# Case-study registers (BAEA-003 §4, §13, §21; corrected under BAEA-003-R1).
# Mandatory registers, fields, vocabularies, correspondences and joint conditions come from the
# independently versioned contract, never from the register being validated (R1 R02, R10).
import datetime
CS = R.parent / "case_studies"
CONTRACT_PATH = R.parent / "contracts" / "BAEA-003_VALIDATION_CONTRACT_v3.json"  # v2 until BAEA-003-R3
gids = {e["edge_id"] for e in dep.get("edges", [])}
cs_text = ""
ID_RE = re.compile(r"^([A-Z]{1,2})-\d{3}$")
SRC_TOKEN = re.compile(r"^[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+$")
try:
    contract = json.loads(CONTRACT_PATH.read_text())
except Exception as e:  # noqa: BLE001
    errors.append(f"validation contract {CONTRACT_PATH.name}: {e}")
    contract = {"case_studies": {}, "vocabularies": {}, "zero_semantics": {}}
CV = contract.get("vocabularies", {})
ZS = contract.get("zero_semantics", {})
ZERO_ST, NULL_ST = set(ZS.get("zero_statuses", [])), set(ZS.get("null_statuses", []))
QSV = set(CV.get("quantity_status_vocabulary", []))

# Verification events (BAEA-003-R3 R21). An evidence record may claim INDEPENDENTLY_VERIFIED only by pointing to
# an event record whose declared relationship to the implementation meets the contract's independence rule. The
# rule reads declared dimensions only; it never looks at a reviewer's name or model label. A structurally valid
# event does not prove that its declarations are true: they are recorded as DECLARED_NOT_AUDITED.
VES = contract.get("verification_event_schema", {})
ve_events, ve_used_sources = {}, []
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
if VES:
    vp = R.parent / VES.get("register", "registers/VERIFICATION_EVENT_REGISTER.json")
    try:
        vreg = json.loads(vp.read_text())
    except Exception as e:  # noqa: BLE001
        errors.append(f"verification event register {vp.name}: {e} (R3 R21)"); vreg = {}
    dims = VES.get("relationship_dimensions", {})
    for i, ev_ in enumerate(vreg.get("events", []) if isinstance(vreg.get("events", []), list) else []):
        eid = ev_.get("event_id") if isinstance(ev_, dict) else None
        where = f"verification event {eid or i}"
        if not isinstance(ev_, dict) or not re.fullmatch(r"VE-\d{3}", str(eid)):
            errors.append(f"{where}: needs an event_id VE-NNN (R3 R21)"); continue
        if eid in ve_events:
            errors.append(f"{where}: duplicate event_id (R3 R21)"); continue
        miss = [k for k in VES.get("required_keys", []) if k not in ev_]
        if miss:
            errors.append(f"{where}: missing {miss} (R3 R21)"); continue
        rel = ev_.get("relationship_to_implementation")
        if not isinstance(rel, dict):
            errors.append(f"{where}: relationship_to_implementation must be an object of declared dimensions (R3 R21)"); continue
        for dk in dims:
            if rel.get(dk) not in VES.get("dimension_values", []):
                errors.append(f"{where}: relationship dimension {dk} is {rel.get(dk)!r}, not one of {VES.get('dimension_values')} (R3 R21)")
        if ev_.get("result") not in VES.get("result_vocabulary", []):
            errors.append(f"{where}: result {ev_.get('result')!r} not in result_vocabulary (R3 R21)")
        if not (isinstance(ev_.get("date"), str) and ISO_DATE.match(ev_["date"])):
            errors.append(f"{where}: date must be YYYY-MM-DD (R3 R21)")
        for k in ("reviewer_or_instrument", "claim_examined", "method", "scope"):
            if not (isinstance(ev_.get(k), str) and ev_[k].strip()):
                errors.append(f"{where}: {k} must be non-empty text (R3 R21)")
        for k in ("exclusions", "unresolved_conditions"):
            if not isinstance(ev_.get(k), list):
                errors.append(f"{where}: {k} must be a list (may be empty) (R3 R21)")
        sv = ev_.get("source_version")
        if not isinstance(sv, dict) or not isinstance(sv.get("source_ref"), str) or "sha256" not in sv:
            errors.append(f"{where}: source_version needs source_ref and sha256 (null only with sha256_status NOT_AVAILABLE) (R3 R21)")
        elif sv.get("sha256") is None and sv.get("sha256_status") != "NOT_AVAILABLE":
            errors.append(f"{where}: source_version sha256 null without sha256_status NOT_AVAILABLE (R3 R21)")
        else:
            ve_used_sources.append((eid, sv))
        vr = ev_.get("verification_record")
        if not isinstance(vr, dict) or not isinstance(vr.get("path"), str) or not isinstance(vr.get("sha256"), str):
            errors.append(f"{where}: verification_record needs path and sha256 of the preserved record (R3 R21)")
        else:
            fp_ = (R.parent / vr["path"])
            if not fp_.is_file():
                errors.append(f"{where}: preserved verification record {vr['path']} not found (R3 R21)")
            elif hashlib.sha256(fp_.read_bytes()).hexdigest() != vr["sha256"]:
                errors.append(f"{where}: preserved verification record {vr['path']} does not match its sha256 (R3 R21)")
        ve_events[eid] = ev_

def event_independent(ev_):
    """Declared independence per the contract rule; (True, '') or (False, reason). Names are never read."""
    rel = ev_.get("relationship_to_implementation") or {}
    bad = [f"{k}={rel.get(k)}" for k, want in VES.get("independence_rule", {}).items() if rel.get(k) != want]
    return (not bad, "declared relationship does not meet the independence rule: " + ", ".join(bad) if bad else "")

def event_supports(r):
    """Does the evidence record's INDEPENDENTLY_VERIFIED rest on a resolvable, matching, independent event? (R3 R21)"""
    v = r.get("verification") or {}
    ref = v.get("event_ref")
    if not VES:
        return True, ""
    if not isinstance(ref, str) or ref not in ve_events:
        return False, f"event_ref {ref!r} does not resolve to a verification event"
    ev_ = ve_events[ref]
    ok, why = event_independent(ev_)
    if not ok:
        return False, f"{ref}: {why}"
    if ev_.get("result") != "CONFIRMED":
        return False, f"{ref}: result {ev_.get('result')}, not CONFIRMED"
    for a, b, lab in ((ev_.get("claim_examined"), r.get("supported_claim"), "claim_examined differs from supported_claim"),
                      ((ev_.get("source_version") or {}).get("source_ref"), r.get("source_ref"), "source_version.source_ref differs from source_ref"),
                      (ev_.get("reviewer_or_instrument"), v.get("verified_by"), "reviewer_or_instrument differs from verified_by"),
                      (ev_.get("date"), v.get("date"), "date differs from verification date")):
        if a != b:
            return False, f"{ref}: {lab}"
    return True, ""

def walk(o, path, f):
    """Probability fields and zero/unknown semantics (R01)."""
    if isinstance(o, dict):
        qs = o.get("quantity_status") if isinstance(o.get("quantity_status"), dict) else {}
        for k, v in o.items():
            if "probab" in k.lower():
                errors.append(f"{f}: field {path}/{k} assigns a probability (BAEA-003 §13)")
            st = o.get(f"{k}_status") if isinstance(o.get(f"{k}_status"), str) else qs.get(k)
            is_num = isinstance(v, (int, float)) and not isinstance(v, bool)
            if is_num:
                if not math.isfinite(v):
                    errors.append(f"{f}: {path}/{k} is not finite")
                elif st is None:
                    errors.append(f"{f}: {path}/{k} is a number without a quantity status (R1 R01)")
                elif st not in QSV:
                    errors.append(f"{f}: {path}/{k} status {st} not in quantity_status_vocabulary")
                elif st in NULL_ST:
                    errors.append(f"{f}: {path}/{k} has status {st} but a numeric value {v}; an unknown must not become a number or 0 (R1 R01)")
                elif v == 0 and st not in ZERO_ST:
                    errors.append(f"{f}: {path}/{k} is numeric 0 without MEASURED_ZERO, DERIVED_ZERO or ESTIMATED_ZERO (R1 R01)")
                elif v != 0 and st in ZERO_ST:
                    errors.append(f"{f}: {path}/{k} status {st} but value {v} is not 0")
            elif v is None and st in ZERO_ST:
                errors.append(f"{f}: {path}/{k} status {st} but value is null")
            elif v is None and st == "BELOW_DETECTION_FLOOR":
                fl = o.get(f"{k}_detection_floor")
                if not (isinstance(fl, (int, float)) and not isinstance(fl, bool) and math.isfinite(fl) and fl > 0):
                    errors.append(f"{f}: {path}/{k} BELOW_DETECTION_FLOOR needs a positive {k}_detection_floor")
            walk(v, f"{path}/{k}", f)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                errors.append(f"{f}: {path}[{i}] is a number in a list without a quantity status (R1 R01)")
            walk(v, f"{path}[{i}]", f)

def first_date(s):
    m = re.search(r"\b(\d{4})-(\d{2})(?:-(\d{2}))?\b", s or "")
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3) or 1))
    except ValueError:
        return None

def all_dates(s):
    out = []
    for m in re.finditer(r"\b(\d{4})-(\d{2})(?:-(\d{2}))?\b", s or ""):
        try:
            out.append(datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3) or 1)))
        except ValueError:
            pass
    return out

def interval(x):
    """{'start': ISO date, 'end': ISO date} -> (start, end) or None."""
    if not isinstance(x, dict):
        return None
    try:
        a, b = datetime.date.fromisoformat(x["start"]), datetime.date.fromisoformat(x["end"])
    except Exception:  # noqa: BLE001
        return None
    return (a, b) if a <= b else None

def as_list(v):
    return v if isinstance(v, list) else [v] if isinstance(v, str) else []

src_ids = {s.get("source_id") for s in src}
all_sources_seen, manifest_sha = set(src_ids), {}

# Acquisition checklist (BAEA-003-R3 R22). The original free-text status is kept and never rewritten. Status
# events, acquisition scope, outstanding requirements and an effective status at a declared time sit beside it.
ACS = contract.get("acquisition_checklist_schema", {})

def computed_effective(statuses):
    s_ = set(statuses)
    if not s_:
        return None
    for cond, out in ACS.get("effective_status_derivation", []):
        if cond == "ANY_CONFLICTING" and "CONFLICTING" in s_: return out
        if cond == "ALL_ACQUIRED_PRESERVED" and s_ == {"ACQUIRED_PRESERVED"}: return out
        if cond == "ANY_ACQUIRED_PRESERVED" and "ACQUIRED_PRESERVED" in s_: return out
        if cond == "ANY_ACCESSED_NOT_PRESERVED" and "ACCESSED_NOT_PRESERVED" in s_: return out
        if cond == "ALL_NOT_FOUND_IN_SEARCHED_SOURCES" and s_ == {"NOT_FOUND_IN_SEARCHED_SOURCES"}: return out
        if cond == "ANY_UNRESOLVED" and "UNRESOLVED" in s_: return out
        if cond == "OTHERWISE": return out
    return None

def check_checklist(cs_name, raw, manifest, web_declared, key):
    items = raw.get(key)
    if not isinstance(items, list) or not items:
        errors.append(f"{cs_name}: manifest {key} missing or empty (R3 R22)"); return
    EVS, CPS = set(CV.get("acquisition_effective_status_vocabulary", [])), set(CV.get("acquisition_component_status_vocabulary", []))
    seen_ids = set()
    for n, it in enumerate(items):
        iid = it.get("item_id") if isinstance(it, dict) else None
        w = f"{cs_name} checklist {iid or n}"
        if not isinstance(it, dict):
            errors.append(f"{w}: not an object (R3 R22)"); continue
        miss = [k for k in ACS.get("required_keys", []) if k not in it]
        if miss:
            errors.append(f"{w}: missing {miss}; the effective status is not retrievable (R3 R22)"); continue
        if iid in seen_ids:
            errors.append(f"{w}: duplicate item_id (R3 R22)")
        seen_ids.add(iid)
        evs = it["status_events"]
        if not isinstance(evs, list) or not evs or not all(isinstance(e, dict) for e in evs):
            errors.append(f"{w}: status_events must be a non-empty list of objects (R3 R22)"); continue
        first = evs[0]
        if first.get("kind") != "ORIGINAL_RECORD" or first.get("recorded_status_text") != it.get("status"):
            errors.append(f"{w}: first status event must be ORIGINAL_RECORD with recorded_status_text equal to the preserved status; the original status must not be overwritten (R3 R22)")
        prev, prev_at, conflict = None, None, False
        for e in evs:
            st, at = e.get("status"), e.get("at")
            if st not in EVS:
                errors.append(f"{w}: event {e.get('event_seq')} status {st!r} not in acquisition_effective_status_vocabulary (R3 R22)")
            if e.get("kind") not in CV.get("acquisition_event_kind_vocabulary", []):
                errors.append(f"{w}: event {e.get('event_seq')} kind {e.get('kind')!r} not in acquisition_event_kind_vocabulary (R3 R22)")
            try:
                t = datetime.datetime.fromisoformat(str(at).replace("Z", "+00:00"))
            except ValueError:
                errors.append(f"{w}: event {e.get('event_seq')} at {at!r} is not an ISO timestamp (R3 R22)"); t = None
            if t and prev_at:
                if t < prev_at:
                    errors.append(f"{w}: status events out of time order at event {e.get('event_seq')} (R3 R22)")
                elif t == prev_at and st != prev and e.get("kind") != "RECLASSIFICATION":
                    conflict = True
            if e.get("kind") == "RECLASSIFICATION" and not str(e.get("basis") or "").strip():
                errors.append(f"{w}: RECLASSIFICATION event {e.get('event_seq')} without a basis (R3 R22)")
            if prev is not None and st != prev:
                te = e.get("transition_evidence")
                if not isinstance(te, list) or not te:
                    errors.append(f"{w}: transition {prev} -> {st} at event {e.get('event_seq')} without transition_evidence (R3 R22)")
                else:
                    for x in te:
                        if x not in manifest and x not in web_declared and x not in src_ids:
                            errors.append(f"{w}: transition_evidence {x!r} does not resolve to a source (R3 R22)")
            prev, prev_at = st, t or prev_at
        last = evs[-1]
        eff = it["effective_status"]
        if not isinstance(eff, dict) or eff.get("status") != last.get("status") or eff.get("as_of") != last.get("at") or eff.get("as_of_event_seq") != last.get("event_seq"):
            errors.append(f"{w}: effective_status must equal the last status event (status, as_of, as_of_event_seq) (R3 R22)")
        if conflict and (eff or {}).get("status") != "CONFLICTING_UNRESOLVED":
            errors.append(f"{w}: status events at the same time disagree; effective status must be CONFLICTING_UNRESOLVED (R3 R22)")
        comps = (it["acquisition_scope"] or {}).get("components") if isinstance(it["acquisition_scope"], dict) else None
        if not isinstance(comps, list) or not comps:
            errors.append(f"{w}: acquisition_scope.components must be a non-empty list (R3 R22)"); continue
        named = set()
        for c in comps:
            cst, cn = c.get("status"), c.get("component")
            if cst not in CPS:
                errors.append(f"{w}: component {cn!r} status {cst!r} not in acquisition_component_status_vocabulary (R3 R22)"); continue
            srcs = c.get("sources", [])
            if not isinstance(srcs, list):
                errors.append(f"{w}: component {cn!r} sources must be a list (R3 R22)"); srcs = []
            named.update(x for x in srcs if isinstance(x, str))
            ss = c.get("sources_searched")
            if isinstance(ss, list):
                named.update(x for x in ss if isinstance(x, str))
            if cst == "ACQUIRED_PRESERVED":
                if not srcs or any(not (manifest.get(x) or {}).get("preserved_file") for x in srcs):
                    errors.append(f"{w}: component {cn!r} ACQUIRED_PRESERVED needs manifest sources with a preserved file (R3 R22)")
            elif cst == "ACCESSED_NOT_PRESERVED":
                if not srcs or any(x not in web_declared for x in srcs):
                    errors.append(f"{w}: component {cn!r} ACCESSED_NOT_PRESERVED needs declared web sources (R3 R22)")
            elif cst == "NOT_FOUND_IN_SEARCHED_SOURCES":
                if not ((isinstance(ss, list) and ss) or ss == "NOT_RECORDED"):
                    errors.append(f"{w}: component {cn!r} NOT_FOUND_IN_SEARCHED_SOURCES needs sources_searched (a list, or NOT_RECORDED) (R3 R22)")
                elif isinstance(ss, list) and any(x not in manifest and x not in web_declared for x in ss):
                    errors.append(f"{w}: component {cn!r} sources_searched does not resolve (R3 R22)")
                if srcs:
                    errors.append(f"{w}: component {cn!r} is not found but lists acquired sources (R3 R22)")
            elif cst in ("NOT_ACQUIRED", "INACCESSIBLE") and srcs:
                errors.append(f"{w}: component {cn!r} {cst} lists acquired sources (R3 R22)")
            if cst == "INACCESSIBLE" and not str(c.get("access_attempt") or "").strip():
                errors.append(f"{w}: component {cn!r} INACCESSIBLE without access_attempt (R3 R22)")
            if cst in ("UNRESOLVED", "CONFLICTING") and not str(c.get("note") or "").strip():
                errors.append(f"{w}: component {cn!r} {cst} without a note stating what is unresolved (R3 R22)")
        want = computed_effective([c.get("status") for c in comps])
        if conflict:
            want = "CONFLICTING_UNRESOLVED"
        if (eff or {}).get("status") != want:
            errors.append(f"{w}: effective status {(eff or {}).get('status')} but components give {want}; partial acquisition must not be promoted (R3 R22)")
        outst = [c.get("component") for c in comps if c.get("status") != "ACQUIRED_PRESERVED"]
        if it["outstanding_requirements"] != outst:
            errors.append(f"{w}: outstanding_requirements must list every component not ACQUIRED_PRESERVED, in order: {outst} (R3 R22)")
        lost = [x for x in it.get("sources", []) if x not in named]
        if lost:
            errors.append(f"{w}: original sources {lost} are not placed in any component (R3 R22)")

for cs_name, spec in contract.get("case_studies", {}).items():
    cdir = CS / cs_name
    if not cdir.exists():
        if spec.get("required"):
            errors.append(f"case study {cs_name}: directory missing but required by contract (R1 R10)")
        continue
    regs = {}
    for fname, rs in spec.get("registers", {}).items():
        fp = cdir / "registers" / fname
        if not fp.exists():
            errors.append(f"{cs_name}: required register {fname} missing ({rs.get('introduced_by')}) (R1 R10)")
            continue
        try:
            regs[fname] = json.loads(fp.read_text())
        except Exception as e:  # noqa: BLE001
            errors.append(f"{cs_name}/{fname}: {e}")
    for fp in sorted((cdir / "registers").glob("*.json")):
        if fp.name not in spec.get("registers", {}):
            errors.append(f"{cs_name}: register {fp.name} is not in the validation contract")
        cs_text += fp.read_text()
    manifest = {}
    mp = cdir / "SOURCE_MANIFEST.json"
    manifest_raw = {}
    if mp.exists():
        manifest_raw = json.loads(mp.read_text())
        manifest = {s["source_id"]: s for s in manifest_raw.get("sources", [])}
    sums = cdir / spec.get("manifest_checksums", "evidence/original/SHA256SUMS")
    if manifest and sums.exists():
        listed = {}
        for line in sums.read_text().splitlines():
            if line.strip():
                h, pth = line.split(None, 1)
                listed["evidence/original/" + pth.strip()] = h
        for sid, m in manifest.items():
            pf = m.get("preserved_file")
            if pf and listed.get(pf) != m.get("sha256"):
                errors.append(f"{cs_name}: manifest {sid} checksum does not match {sums.name} entry for {pf} (R1 R11)")
    # Declarations (R04): records and web sources
    declared, web_declared, by_prefix = {}, {}, {}
    for fname, d in regs.items():
        rs = spec["registers"][fname]
        coll = d.get(rs["collection"])
        if not isinstance(coll, list) or len(coll) < rs.get("min_records", 1):
            errors.append(f"{fname}: collection '{rs['collection']}' missing or empty (R1 R10)")
            coll = coll if isinstance(coll, list) else []
        for i, x in enumerate(coll):
            if not isinstance(x, dict):
                errors.append(f"{fname}: {rs['collection']}[{i}] is not an object"); continue
            miss = [k for k in rs["required_fields"] if k not in x]
            if miss:
                errors.append(f"{fname}: {rs['collection']}[{i}] missing required fields {miss} (R1 R10)")
            rid = x.get(rs["id_key"])
            if not isinstance(rid, str) or not rid:
                errors.append(f"{fname}: {rs['collection']}[{i}] has no {rs['id_key']} (R1 R04)"); continue
            if not re.fullmatch(rf"{rs['id_prefix']}-\d{{3}}", rid):
                errors.append(f"{fname}: {rid} is outside namespace {rs['id_prefix']}-NNN (R1 R04)")
            if rid in declared:
                prev_f, prev_x = declared[rid]
                kind = "identical" if prev_x == x else "conflicting"
                errors.append(f"duplicate declaration of {rid} ({kind}) in {prev_f} and {fname} (R1 R04)")
            else:
                declared[rid] = (fname, x)
                by_prefix.setdefault(rs["id_prefix"], set()).add(rid)
        for name, sec in rs.get("secondary_collections", {}).items():
            seen = set()
            for i, x in enumerate(d.get(name, [])):
                miss = [k for k in sec["required_fields"] if k not in x]
                if miss:
                    errors.append(f"{fname}: {name}[{i}] missing required fields {miss} (R1 R10)")
                k = x.get(sec["id_key"])
                if k in seen:
                    errors.append(f"{fname}: duplicate {name} entry {k} (R1 R04)")
                seen.add(k)
        for w in d.get("web_sources", []):
            sid = w.get("source_id")
            if not sid:
                errors.append(f"{fname}: web source without source_id"); continue
            if sid in web_declared:
                kind = "identical" if web_declared[sid][1] == w else "conflicting"
                errors.append(f"duplicate declaration of source {sid} ({kind}) in {web_declared[sid][0]} and {fname} (R1 R04)")
            else:
                web_declared[sid] = (fname, w)
            for wk, wv in spec.get("web_source_fields", {}).items():
                if wk not in w:
                    errors.append(f"{fname}: web source {sid} missing {wk} (R1 R11)")
                elif wv and w[wk] not in CV.get(wv, []):
                    errors.append(f"{fname}: web source {sid} {wk} {w[wk]} not in contract {wv} (R1 R11)")
            if sid in manifest or sid in src_ids:
                errors.append(f"{fname}: source {sid} also declared in a source manifest (R1 R04)")
    for fname, d in regs.items():
        for p in d.get("web_source_pointers", []):
            if web_declared.get(p.get("source_ref"), (None,))[0] != p.get("declared_in"):
                errors.append(f"{fname}: web_source_pointer {p.get('source_ref')} not declared in {p.get('declared_in')}")
    for sid, (fname_, w) in web_declared.items():
        ct = w.get("corresponds_to")
        if ct is None:
            continue
        if not isinstance(ct, dict) or web_declared.get(ct.get("source_ref"), (None,))[0] != ct.get("declared_in") or not str(ct.get("evidence") or "").strip():
            errors.append(f"{fname_}: web source {sid} corresponds_to must name a declared web source, where it is declared, and the evidence (R2 R11, R17)")
        elif (web_declared[ct["source_ref"]][1].get("corresponds_to") or {}).get("source_ref") != sid:
            errors.append(f"{fname_}: web source {sid} corresponds_to {ct['source_ref']}, which does not point back (R2 R11)")
    all_src = src_ids | set(manifest) | set(web_declared)
    all_sources_seen.update(all_src); manifest_sha.update({k: v.get("sha256") for k, v in manifest.items()})
    if spec.get("acquisition_checklist"):
        check_checklist(cs_name, manifest_raw, manifest, web_declared, spec["acquisition_checklist"])
    cs_ids = set(declared)
    prefixes = {rs["id_prefix"] for rs in spec.get("registers", {}).values()}

    def resolves(ref, allowed):
        m = ID_RE.match(ref)
        if not m:
            return None
        p = m.group(1)
        if p == "U":
            return "U" in allowed and ref in uids
        if p == "G":
            return "G" in allowed and ref in gids
        ok_prefix = p in allowed or ("CS" in allowed and p in prefixes)
        return ok_prefix and ref in by_prefix.get(p, set())

    EV = contract.get("evidence_record_schema", {})
    EV_KEYS, EV_VKEYS = EV.get("required_keys", []), EV.get("verification_required_keys", [])
    ACC_OK = {"PRESERVED_ORIGINAL", "ACCESSIBLE_AT_RETRIEVAL"}

    def ref_class_ok(ref, allowed):
        """True/False for a well-formed id; None if not an id (R17)."""
        m = ID_RE.fullmatch(ref)
        if not m:
            return None
        p = m.group(1)
        if p == "U":
            return "U" in allowed and ref in uids
        if p == "G":
            return "G" in allowed and ref in gids
        ok_prefix = p in allowed or ("CS" in allowed and p in prefixes)
        return ok_prefix and ref in by_prefix.get(p, set())

    def check_reference_field(where, fld, v, rule):
        """Structured references fail explicitly on wrong types, malformed ids and wrong classes (R2 R17)."""
        allowed, kind = rule.get("allowed", []), rule.get("kind")
        if v is None:
            return
        if isinstance(v, str):
            items = [v]
        elif isinstance(v, list):
            items = v
        else:
            errors.append(f"{where}: {fld} has type {type(v).__name__}; expected a string or list of strings (R2 R17)"); return
        for it in items:
            if not isinstance(it, str):
                errors.append(f"{where}: {fld} element {it!r} has type {type(it).__name__}; expected a string (R2 R17)"); continue
            if kind == "STRUCTURED":
                toks = [t.strip() for t in re.split(r"[;,]", it)]
                if any(not t for t in toks):
                    errors.append(f"{where}: {fld} contains an empty reference in {it!r} (R2 R17)")
                toks = [t for t in toks if t]
            else:
                toks = re.findall(r"\b[A-Za-z]{1,3}-\d{1,4}\b", it)
            for t in toks:
                r = ref_class_ok(t, allowed)
                if r is None:
                    errors.append(f"{where}: {fld} reference {t!r} is malformed (expected {ID_RE.pattern}) (R2 R17)")
                elif r is False:
                    errors.append(f"{where}: {fld} reference {t} is dangling or of the wrong type (record class; allowed {allowed}) (R1 R04, R2 R17)")

    def resolves_source(tok):
        return tok in all_src

    def check_sources(where, fld, v, x, fname):
        """Source references: explicit typing, exact ids, no record ids, empties per policy (R2 R17)."""
        rule = spec.get("source_reference_fields", {}).get(fld, {})
        pol = spec.get("empty_source_reference_policy", {})
        empty_ok = x.get("evidence_basis") in pol.get("permitted_empty_when_evidence_basis", []) or fname in pol.get("registers_with_undeclared_empty_sources", {})
        kind = rule.get("kind")
        if kind == "SOURCE_ID_LIST":
            if not isinstance(v, list):
                errors.append(f"{where}: {fld} has type {type(v).__name__}; expected a list of source ids (R2 R17)"); return
            if not v and not empty_ok:
                errors.append(f"{where}: {fld} is empty and the record does not declare that no evidence was acquired (R2 R17)")
            for it in v:
                if not isinstance(it, str):
                    errors.append(f"{where}: {fld} element {it!r} has type {type(it).__name__} (R2 R17)")
                elif not SRC_TOKEN.fullmatch(it):
                    errors.append(f"{where}: {fld} element {it!r} is not a well-formed source id (R2 R17)")
                elif it in cs_ids and it not in all_src:
                    errors.append(f"{where}: {fld} element {it} is a record id, not a source (R2 R17)")
                elif not resolves_source(it):
                    errors.append(f"{where}: source reference {it} does not resolve to a manifest, register or web source (R1 R04, R11)")
        elif kind == "LOCATED_SOURCE_STRING":
            if not isinstance(v, str):
                errors.append(f"{where}: {fld} has type {type(v).__name__}; expected a string (R2 R17)"); return
            if not v.strip():
                if not empty_ok:
                    errors.append(f"{where}: {fld} is empty and the record does not declare that no evidence was acquired (R2 R17)")
                return
            for entry in v.split(";"):
                tok = entry.strip().split(" ")[0].strip("(),")
                if not tok:
                    errors.append(f"{where}: {fld} has an empty entry in {v!r} (R2 R17)")
                elif not SRC_TOKEN.fullmatch(tok):
                    errors.append(f"{where}: {fld} entry {entry.strip()!r} does not start with a source id (R2 R17)")
                elif tok in cs_ids and tok not in all_src:
                    ind = spec.get("record_indirection_permitted", {}).get(fname, {}).get(fld, [])
                    m_ = ID_RE.fullmatch(tok)
                    if not (m_ and m_.group(1) in ind):
                        errors.append(f"{where}: {fld} entry starts with record id {tok}, not a source, and indirection is not permitted here (R2 R17)")
                    else:
                        tgt = declared[tok][1]
                        if not any(resolves_source(str(e).strip().split(" ")[0].strip("(),")) for e in str(tgt.get("source_reference", "")).split(";")) and not any(resolves_source(e) for e in tgt.get("source_references", []) if isinstance(e, str)):
                            errors.append(f"{where}: {fld} indirection to {tok}, which has no resolvable source (R2 R17)")
                elif not resolves_source(tok):
                    errors.append(f"{where}: source reference {tok} does not resolve to a manifest, register or web source (R1 R04, R11)")
        else:
            errors.append(f"{where}: {fld} has no source reference kind in the contract (R2 R17)")

    def evidence_records(where, ev):
        """Validate an evidence list; return the well-formed records (R2 R16, R17)."""
        if ev is None:
            return []
        if not isinstance(ev, list):
            errors.append(f"{where}: evidence has type {type(ev).__name__}; expected a list of evidence records (R2 R17)"); return []
        out = []
        for i, r in enumerate(ev):
            if not isinstance(r, dict):
                errors.append(f"{where}: evidence[{i}] is {type(r).__name__} {r!r}; a bare identifier is not an evidence record (R2 R16, R17)"); continue
            miss = [k for k in EV_KEYS if k not in r]
            if miss:
                errors.append(f"{where}: evidence[{i}] missing {miss} (R2 R16)"); continue
            sr = r.get("source_ref")
            if not isinstance(sr, str) or not resolves_source(sr):
                errors.append(f"{where}: evidence[{i}] source_ref {sr!r} does not resolve (R2 R16, R17)"); continue
            for k, vk in (("accessibility", "evidence_accessibility_vocabulary"), ("correspondence", "evidence_correspondence_vocabulary")):
                if r.get(k) not in CV.get(vk, []):
                    errors.append(f"{where}: evidence[{i}] {k} {r.get(k)} not in contract {vk} (R2 R16)")
            ver = r.get("verification")
            if not isinstance(ver, dict) or [k for k in EV_VKEYS if k not in ver]:
                errors.append(f"{where}: evidence[{i}] verification must be an object with {EV_VKEYS} (R2 R16)"); continue
            if ver.get("status") not in CV.get("evidence_verification_vocabulary", []):
                errors.append(f"{where}: evidence[{i}] verification status {ver.get('status')} not in vocabulary (R2 R16)")
            if ver.get("status") == "INDEPENDENTLY_VERIFIED":
                ok_, why_ = event_supports(r)
                if not ok_:
                    errors.append(f"{where}: evidence[{i}] INDEPENDENTLY_VERIFIED is not backed by an independent verification event: {why_} (R3 R21)")
            elif "event_ref" in ver and ver["event_ref"] not in ve_events:
                errors.append(f"{where}: evidence[{i}] event_ref {ver['event_ref']!r} does not resolve (R3 R21)")
            if r.get("correspondence") == "SUPPORTS" and not supports(r):
                errors.append(f"{where}: evidence[{i}] SUPPORTS without locator, supported_claim, applicable_boundary and an accessible source (R2 R16)")
            out.append(r)
        return out

    def supports(r):
        def filled(k):
            return isinstance(r.get(k), str) and r[k].strip() and r[k].strip() != "NOT_RECORDED"
        return (r.get("correspondence") == "SUPPORTS" and filled("locator") and filled("supported_claim")
                and filled("applicable_boundary") and r.get("accessibility") in ACC_OK)

    def independently_verified(r):
        v = r.get("verification") or {}
        return (supports(r) and v.get("status") == "INDEPENDENTLY_VERIFIED" and all(str(v.get(k) or "").strip() for k in ("verified_by", "date", "method"))
                and event_supports(r)[0])  # BAEA-003-R3 R21

    def has_support(recs):
        return any(supports(r) for r in recs)

    def has_verified_support(recs):
        return any(independently_verified(r) for r in recs)

    def check_joint(xid, x, comps, target_field, target_ok):
        """Joint boundary, operating-condition, temporal and functional correspondence (R2 R15).
        comps: list of (name, interval-or-None, boundary-info-present)."""
        sch = contract.get("joint_correspondence_schema", {})
        jc = x.get("joint_correspondence")
        if not isinstance(jc, dict):
            errors.append(f"{xid}: joint_correspondence missing or not an object (R2 R15)"); return False
        good = True
        statuses = {}
        for comp, vk in sch.get("components", {}).items():
            c = jc.get(comp)
            if not isinstance(c, dict):
                errors.append(f"{xid}: joint_correspondence.{comp} missing (R2 R15)"); good = False; continue
            st = c.get("status"); statuses[comp] = st
            if st not in CV.get(vk, []):
                errors.append(f"{xid}: joint_correspondence.{comp} status {st} not in {vk} (R2 R15)"); good = False
            recs = evidence_records(f"{xid}/joint_correspondence.{comp}", c.get("evidence", []))
            op = c.get("operation")
            if op is not None and not isinstance(op, str):
                errors.append(f"{xid}: joint_correspondence.{comp}.operation must be text or null (R2 R15)")
            documented = (isinstance(op, str) and op.strip()) or recs
            if st not in (None, "UNRESOLVED") and not documented:
                errors.append(f"{xid}: joint_correspondence.{comp} {st} without a documented operation or evidence; boundary labels alone decide nothing (R2 R15)")
                good = False
            if st in ("ESTABLISHED", "COMPATIBLE") and not all(pres for _, _, pres in comps):
                errors.append(f"{xid}: joint_correspondence.{comp} {st} while boundary information is absent from a component (R2 R15)")
                good = False
            c["_recs"] = recs
        ivs = [iv for _, iv, _ in comps]
        to = statuses.get("temporal_overlap")
        if ivs and all(ivs):
            computed = "OVERLAPPING" if max(i[0] for i in ivs) <= min(i[1] for i in ivs) else "NON_OVERLAPPING"
            if to not in ("UNRESOLVED", None) and to != computed:
                errors.append(f"{xid}: temporal_overlap {to} but component intervals are {computed} (R2 R15)"); good = False
            if computed == "NON_OVERLAPPING" and x.get(target_field) in target_ok:
                errors.append(f"{xid}: {target_field} {x.get(target_field)} but component intervals do not overlap (R1 R06, R2 R15)")
        elif to not in ("UNRESOLVED", None):
            errors.append(f"{xid}: temporal_overlap {to} while a component interval is missing; must be UNRESOLVED (R2 R15)"); good = False
        neg = [k for k, v in statuses.items() if v in ("INCOMPATIBLE", "NON_OVERLAPPING", "NOT_ESTABLISHED")]
        tgt = x.get(target_field)
        if tgt in target_ok:
            want = {"boundary_correspondence": "ESTABLISHED", "operating_condition_compatibility": "COMPATIBLE",
                    "temporal_overlap": "OVERLAPPING", "joint_functional_compatibility": "COMPATIBLE"}
            if neg:
                errors.append(f"{xid}: {target_field} {tgt} while {neg} are negative (R2 R15)")
            if tgt in ("ESTABLISHED", "JOINTLY_COMPATIBLE"):
                for k, w in want.items():
                    c = jc.get(k) if isinstance(jc.get(k), dict) else {}
                    if statuses.get(k) != w:
                        errors.append(f"{xid}: {target_field} {tgt} needs {k} {w}, found {statuses.get(k)} (R2 R15)")
                    elif k != "temporal_overlap" and not has_verified_support(c.get("_recs", [])):
                        errors.append(f"{xid}: {target_field} {tgt} needs independently verified evidence for {k} (R2 R15, R16)")
        for c in jc.values():
            if isinstance(c, dict):
                c.pop("_recs", None)
        return good

    typed = spec.get("typed_reference_fields", {})
    for fname, d in regs.items():
        rs = spec["registers"][fname]
        # Declared vocabularies and required lists must match the contract (R02, R10)
        alias = spec.get("declared_vocabulary_aliases", {}).get(fname, {})
        for vk in spec.get("declared_vocabularies", {}).get(fname, []):
            ck = alias.get(vk, vk)
            got = d.get(vk)
            got = sorted(got) if isinstance(got, dict) else got
            want = CV.get(ck)
            if got is None:
                errors.append(f"{fname}: vocabulary {vk} not declared (R1 R10)")
            elif got != want:
                errors.append(f"{fname}: vocabulary {vk} differs from contract {contract.get('contract_version')} (R1 R02)")
        for lk, ck in spec.get("required_lists_in_registers", {}).get(fname, {}).items():
            if d.get(lk) != spec[ck]["items"]:
                errors.append(f"{fname}: {lk} missing or differs from contract {ck} (R1 R02)")
        walk(d, "", f"{cs_name}/{fname}")
        coll = [x for x in d.get(rs["collection"], []) if isinstance(x, dict)]
        for reg, field, vk, is_list in spec.get("field_vocabularies", []):
            if reg != fname:
                continue
            for x in coll:
                for val in (x.get(field, []) if is_list else [x.get(field)]):
                    if val not in CV.get(vk, []):
                        errors.append(f"{x.get(rs['id_key'])}: {field} {val} not in contract {vk}")
        for x in coll:
            xid = x.get(rs["id_key"])
            if "public_detail_level" in x and x["public_detail_level"] != "AGGREGATE":
                errors.append(f"{xid}: public_detail_level must be AGGREGATE (BAEA-003 §13, BAEA-003-A §5)")
            for fld, rule in spec.get("reference_fields", {}).items():
                if fld in x:
                    check_reference_field(xid, fld, x[fld], rule)
            for fld in spec.get("source_reference_fields", {}):
                if fld in x:
                    check_sources(xid, fld, x[fld], x, fname)
            for fld, rule in spec.get("edition_reference_fields", {}).items():
                if fld in x:
                    fv = x[fld]
                    if not isinstance(fv, str) or not fv.strip():
                        errors.append(f"{xid}: {fld} must be a non-empty string (R2 R17)")
                    elif fv not in rule.get("declared_non_manifest_labels", []) and not any(m.startswith(fv + "-") for m in manifest):
                        errors.append(f"{xid}: {fld} {fv} matches no manifest edition and is not a declared label (R2 §4, R17)")
            # Reported capacity status: evidence records, not identifier resolution, carry the claim (R1 R05, R2 R16)
            csr = spec.get("capacity_status_rules", {})
            cap = x.get("capacity_status") if "capacity_status" in x else (x.get("operating_status") if fname == "SPATIOTEMPORAL_CAPABILITY_REGISTER.json" else None)
            cv_ = x.get(csr.get("verification_field", "capacity_status_verification"))
            if csr.get("verification_field") in x and cv_ not in CV.get(csr.get("verification_vocabulary", ""), []):
                errors.append(f"{xid}: capacity_status_verification {cv_} not in contract vocabulary (R2 R16)")
            if cap in csr.get("claim_statuses", ["OPERATIONAL", "PARTIALLY_OPERATIONAL"]):
                recs = evidence_records(f"{xid}/capacity_status_evidence", x.get(csr.get("evidence_field", "capacity_status_evidence")))
                if not recs:
                    errors.append(f"{xid}: capacity {cap} without capacity_status_evidence records; a resolvable identifier alone is not evidence (R1 R05, R2 R16)")
                if str(x.get("last_verified_conditions", "UNKNOWN")).startswith("UNKNOWN"):
                    errors.append(f"{xid}: capacity {cap} without last_verified_conditions (R1 R05)")
                if cv_ == "INDEPENDENTLY_VERIFIED" and not has_verified_support(recs):
                    errors.append(f"{xid}: capacity_status_verification INDEPENDENTLY_VERIFIED without an independently verified SUPPORTS record (R2 R16)")
            if "evidence" in x:
                evidence_records(f"{xid}/evidence", x["evidence"])
        if fname == "INDUSTRIAL_INTERRUPTION_REGISTER.json" and isinstance(d.get("summary"), dict):
            sm, n = d["summary"], len(coll)
            nid = sum(x.get("operating_status") == "NO_INTERRUPTION_DOCUMENTED" for x in coll)
            na = sum(x.get("evidence_basis") == "NONE_ACQUIRED" for x in coll)
            for k, v in (("records", n), ("no_interruption_documented", nid), ("not_acquired", na), ("with_documented_interruption", n - nid - na)):
                if sm.get(k) != v:
                    errors.append(f"{fname}: summary {k} {sm.get(k)} != counted {v}")
        # Temporal provenance (R03): semantic checks, no date-equality rule
        if fname == "TEMPORAL_PROVENANCE_REGISTER.json":
            for x in coll:
                xid, pmi, pub = x.get("measurement_id"), str(x.get("physical_measurement_interval", "")), str(x.get("publication_date", ""))
                bc = x.get("measurement_interval_basis_class")
                if pmi.startswith("n.a.") != (bc == "NOT_APPLICABLE"):
                    errors.append(f"{xid}: measurement interval '{pmi}' and basis class {bc} disagree (R1 R03)")
                if not str(x.get("measurement_interval_basis", "")).strip():
                    errors.append(f"{xid}: measurement_interval_basis empty (R1 R03)")
                start, pubs = first_date(pmi), all_dates(pub)
                if start and pubs and start > min(pubs):
                    errors.append(f"{xid}: measurement interval starts after publication (R1 R03)")
                if start and pubs and (pmi.strip() == pub.strip() or (re.fullmatch(r"\d{4}-\d{2}-\d{2}", pmi.strip() or "x") and start in pubs)):
                    if bc not in ("SOURCE_STATED_PRIMARY", "SOURCE_STATED_SECONDARY"):
                        errors.append(f"{xid}: measurement date equals publication date without a source-stated basis (R1 R03)")
        # Service completion (R05, R06; corrected under R2 R15, R16)
        if fname == "SERVICE_COMPLETION_REGISTER.json":
            req = spec["required_joint_conditions"]["items"]
            jv = CV.get("joint_condition_status_vocabulary", [])
            for x in coll:
                xid, jc = x.get("record_id"), x.get("joint_conditions", {})
                comps, ok_all, verified_all = [], True, True
                for k in req:
                    c = jc.get(k)
                    if not isinstance(c, dict):
                        errors.append(f"{xid}: joint condition {k} missing (R1 R02, R06)"); ok_all = False; continue
                    if c.get("status") not in jv:
                        errors.append(f"{xid}: joint condition {k} status {c.get('status')} not in vocabulary")
                    recs = evidence_records(f"{xid}/joint_conditions.{k}", c.get("evidence"))
                    iv = interval(c.get("interval"))
                    present = bool(c.get("geographic_boundary")) and bool(c.get("functional_boundary"))
                    comps.append((k, iv, present))
                    if c.get("status") == "SATISFIED":
                        if not iv or not present or not has_support(recs):
                            errors.append(f"{xid}: joint condition {k} SATISFIED without interval, boundaries and resolvable evidence (a supporting evidence record) (R1 R05, R06, R2 R16)")
                            ok_all = False
                        if not has_verified_support(recs):
                            verified_all = False
                    else:
                        ok_all = False
                extra = set(jc) - set(req)
                if extra:
                    errors.append(f"{xid}: joint conditions {sorted(extra)} not in contract")
                check_joint(xid, x, comps, "joint_compatibility", ("JOINTLY_COMPATIBLE",))
                if x.get("joint_compatibility") == "JOINTLY_COMPATIBLE":
                    if not ok_all:
                        errors.append(f"{xid}: JOINTLY_COMPATIBLE while a joint condition is not SATISFIED with evidence (R1 R06)")
                    elif not verified_all:
                        errors.append(f"{xid}: JOINTLY_COMPATIBLE while a joint condition lacks independently verified evidence (R2 R16)")
                if x.get("completion_status") == "FUNCTIONAL_OPERATION_VERIFIED":
                    if x.get("joint_compatibility") != "JOINTLY_COMPATIBLE":
                        errors.append(f"{xid}: completion verified without JOINTLY_COMPATIBLE joint conditions (BAEA-003-E §5, R1 R06)")
                    if x.get("verification_outcome") != "VERIFIED_WITHIN_SCOPE":
                        errors.append(f"{xid}: completion verified without verification_outcome VERIFIED_WITHIN_SCOPE (R1 R05)")
                if x.get("verification_outcome") == "VERIFIED_WITHIN_SCOPE":
                    sv = (jc.get("successful_verification") or {})
                    if not has_verified_support(evidence_records(f"{xid}/successful_verification", sv.get("evidence")) if isinstance(sv, dict) else []):
                        errors.append(f"{xid}: verification_outcome VERIFIED_WITHIN_SCOPE without verification evidence (independently verified and supporting) (R1 R05, R2 R16)")
        # Spatiotemporal capability (R02, R05; corrected under R2 R15, R16)
        if fname == "SPATIOTEMPORAL_CAPABILITY_REGISTER.json":
            req = spec["required_correspondences"]["items"]
            for x in coll:
                xid, ce = x.get("capability_id"), x.get("correspondence_evidence", {})
                comps, full = [], True
                for k in req:
                    lab, e = x.get(k), ce.get(k)
                    if lab is None:
                        errors.append(f"{xid}: required correspondence {k} missing (R1 R02)"); full = False; continue
                    e = e if isinstance(e, dict) else {}
                    recs = evidence_records(f"{xid}/correspondence_evidence.{k}", e.get("evidence"))
                    iv = interval(e.get("interval"))
                    present = bool(e.get("geographic_boundary")) and bool(e.get("operating_conditions"))
                    comps.append((k, iv, present))
                    if lab in ("SATISFIED", "PARTIALLY_SATISFIED"):
                        if not iv or not has_support(recs):
                            errors.append(f"{xid}: {k} {lab} without resolvable evidence: no supporting evidence record and interval (R1 R05, R2 R16)")
                            full = False; continue
                    if lab != "SATISFIED" or not present or not has_verified_support(recs):
                        full = False
                fa = x.get("functional_availability")
                check_joint(xid, x, comps, "functional_availability", ("ESTABLISHED", "CONDITIONALLY_ESTABLISHED"))
                if fa == "ESTABLISHED":
                    if not full:
                        errors.append(f"{xid}: functional availability ESTABLISHED without five SATISFIED correspondences carrying independently verified evidence, interval, boundary and operating conditions (BAEA-003-D §7, R1 R05, R2 R16)")
                    if str(x.get("evidence_basis", "")).startswith("NOT_ACQUIRED"):
                        errors.append(f"{xid}: ESTABLISHED with evidence_basis NOT_ACQUIRED (R1 R05)")
                    if x.get("verification_outcome") != "VERIFIED_WITHIN_SCOPE":
                        errors.append(f"{xid}: ESTABLISHED without verification_outcome VERIFIED_WITHIN_SCOPE (R1 R05)")
                if fa == "CONDITIONALLY_ESTABLISHED" and not x.get("availability_scope"):
                    errors.append(f"{xid}: CONDITIONALLY_ESTABLISHED without availability_scope (R1 R06)")
    top_text = "".join(p_.read_text() for p_ in sorted(R.glob("*.json")))
    for ref in set(re.findall(r"\b(?:" + "|".join(sorted(prefixes)) + r")-\d{3}\b", cs_text + top_text)) - cs_ids:
        errors.append(f"dangling case-study reference {ref}")
for eid, sv in ve_used_sources:  # BAEA-003-R3 R21: the event's source and version must resolve
    if sv["source_ref"] not in all_sources_seen:
        errors.append(f"verification event {eid}: source_version.source_ref {sv['source_ref']} does not resolve (R3 R21)")
    elif manifest_sha.get(sv["source_ref"]) and sv.get("sha256") != manifest_sha[sv["source_ref"]]:
        errors.append(f"verification event {eid}: source_version.sha256 differs from the manifest checksum of {sv['source_ref']} (R3 R21)")
n_declared = sum(1 for e in ve_events.values() if event_independent(e)[0])
for d_ in sorted(p for p in CS.glob("*") if p.is_dir()) if CS.exists() else []:
    if d_.name not in contract.get("case_studies", {}):
        errors.append(f"case study {d_.name} is not in the validation contract (R1 R10)")
for ref in set(re.findall(r"\bG-\d{3}\b", cs_text)) - gids:
    errors.append(f"dangling dependency edge reference {ref}")

text = "".join((R / f).read_text() for f in sorted(p.name for p in R.glob("*.json")))
for ref in set(re.findall(r"\bU-\d{3}\b", text + cs_text)) - uids:
    errors.append(f"dangling unknown reference {ref}")
for ref in set(re.findall(r"\bT-\d{3}\b", text)) - tids:
    errors.append(f"dangling transformation reference {ref}")

for e in errors:
    print("FAIL", e)
print(f"{len(errors)} problem(s); {len(src)} sources, {len(uids)} unknowns, {len(tids)} transformations; "
      f"{len(ve_events)} verification events, {n_declared} declaring independence (declarations not audited, R3 R21)")
sys.exit(1 if errors else 0)
