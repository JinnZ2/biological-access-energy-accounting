"""Register hygiene checks (work order §8, §10, §16).

Fails if: a register is not valid JSON; a source record lacks a §8 field;
an unknown or unmeasured quantity is stored as 0; a class or status is outside
its declared vocabulary; a cross-reference points at a missing id.
"""
import json, math, pathlib, re, sys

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
    if int(u["unknown_id"][2:]) >= 22:  # BAEA-003 onward (BAEA-003-R1 R13)
        for k in ("variable", "required_evidence", "applicable_boundary", "revalidation_condition"):
            if not str(u.get(k, "")).strip():
                errors.append(f"{u['unknown_id']}: {k} missing (BAEA-003-R1 R13)")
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

# Case-study registers (BAEA-003 §4, §13, §21; corrected under BAEA-003-R1).
# Mandatory registers, fields, vocabularies, correspondences and joint conditions come from the
# independently versioned contract, never from the register being validated (R1 R02, R10).
import datetime
CS = R.parent / "case_studies"
CONTRACT_PATH = R.parent / "contracts" / "BAEA-003_VALIDATION_CONTRACT_v1.json"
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
    if mp.exists():
        manifest = {s["source_id"]: s for s in json.loads(mp.read_text()).get("sources", [])}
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
    all_src = src_ids | set(manifest) | set(web_declared)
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

    def check_sources(where, v, loose=True):
        for part in as_list(v):
            for chunk in re.split(r"[;,]", part):
                tok = chunk.strip().split(" ")[0].strip("()")
                if not tok or tok == "UNKNOWN" or not SRC_TOKEN.match(tok):
                    continue
                if tok in all_src or tok in cs_ids:
                    continue
                errors.append(f"{where}: source reference {tok} does not resolve to a manifest, register or web source (R1 R04, R11)")

    def evidence_ok(ev):
        refs = as_list(ev)
        return bool(refs) and all(r in all_src for r in refs)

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
            for fld, allowed in typed.items():
                for ref in as_list(x.get(fld)):
                    r = resolves(ref, allowed)
                    if r is False:
                        errors.append(f"{xid}: {fld} reference {ref} is dangling or of the wrong type (allowed {allowed}) (R1 R04)")
            for fld in spec.get("source_reference_fields", []):
                if fld in x:
                    check_sources(xid, x[fld])
            if "forecast_id" in x and SRC_TOKEN.match(str(x["forecast_id"])) and not any(m.startswith(x["forecast_id"] + "-") for m in manifest):
                errors.append(f"{xid}: forecast_id {x['forecast_id']} matches no manifest edition")
            # Established physical capability needs evidence and operating conditions (R05)
            cap = x.get("capacity_status") if "capacity_status" in x else (x.get("operating_status") if fname == "SPATIOTEMPORAL_CAPABILITY_REGISTER.json" else None)
            if cap in ("OPERATIONAL", "PARTIALLY_OPERATIONAL"):
                if not [s_ for s_ in as_list(x.get("source_references")) if s_ in all_src]:
                    errors.append(f"{xid}: capacity {cap} without a resolvable source (R1 R05)")
                if str(x.get("last_verified_conditions", "UNKNOWN")).startswith("UNKNOWN"):
                    errors.append(f"{xid}: capacity {cap} without last_verified_conditions (R1 R05)")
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
        # Service completion (R05, R06)
        if fname == "SERVICE_COMPLETION_REGISTER.json":
            req = spec["required_joint_conditions"]["items"]
            jv = CV.get("joint_condition_status_vocabulary", [])
            for x in coll:
                xid, jc = x.get("record_id"), x.get("joint_conditions", {})
                ivs, ok_all = [], True
                for k in req:
                    c = jc.get(k)
                    if not isinstance(c, dict):
                        errors.append(f"{xid}: joint condition {k} missing (R1 R02, R06)"); ok_all = False; continue
                    if c.get("status") not in jv:
                        errors.append(f"{xid}: joint condition {k} status {c.get('status')} not in vocabulary")
                    if c.get("status") == "SATISFIED":
                        iv = interval(c.get("interval"))
                        if not iv or not c.get("geographic_boundary") or not c.get("functional_boundary") or not evidence_ok(c.get("evidence")):
                            errors.append(f"{xid}: joint condition {k} SATISFIED without interval, boundaries and resolvable evidence (R1 R05, R06)")
                            ok_all = False
                        else:
                            ivs.append((k, iv, c["geographic_boundary"], c["functional_boundary"]))
                    else:
                        ok_all = False
                extra = set(jc) - set(req)
                if extra:
                    errors.append(f"{xid}: joint conditions {sorted(extra)} not in contract")
                if x.get("joint_compatibility") == "JOINTLY_COMPATIBLE":
                    if not ok_all:
                        errors.append(f"{xid}: JOINTLY_COMPATIBLE while a joint condition is not SATISFIED with evidence (R1 R06)")
                    elif max(i[1][0] for i in ivs) > min(i[1][1] for i in ivs):
                        errors.append(f"{xid}: JOINTLY_COMPATIBLE but joint-condition intervals do not overlap (R1 R06)")
                    elif any(g != x.get("aggregate_geographic_boundary") for _, _, g, _ in ivs) or any(fb != x.get("functional_requirement") for _, _, _, fb in ivs):
                        errors.append(f"{xid}: JOINTLY_COMPATIBLE but geographic or functional boundaries differ (R1 R06)")
                if x.get("completion_status") == "FUNCTIONAL_OPERATION_VERIFIED":
                    if x.get("joint_compatibility") != "JOINTLY_COMPATIBLE":
                        errors.append(f"{xid}: completion verified without JOINTLY_COMPATIBLE joint conditions (BAEA-003-E §5, R1 R06)")
                    if x.get("verification_outcome") != "VERIFIED_WITHIN_SCOPE":
                        errors.append(f"{xid}: completion verified without verification_outcome VERIFIED_WITHIN_SCOPE (R1 R05)")
                if x.get("verification_outcome") == "VERIFIED_WITHIN_SCOPE" and not evidence_ok((jc.get("successful_verification") or {}).get("evidence")):
                    errors.append(f"{xid}: verification_outcome VERIFIED_WITHIN_SCOPE without verification evidence (R1 R05)")
        # Spatiotemporal capability (R02, R05)
        if fname == "SPATIOTEMPORAL_CAPABILITY_REGISTER.json":
            req = spec["required_correspondences"]["items"]
            for x in coll:
                xid, ce = x.get("capability_id"), x.get("correspondence_evidence", {})
                ivs, full = [], True
                for k in req:
                    lab, e = x.get(k), ce.get(k)
                    if lab is None:
                        errors.append(f"{xid}: required correspondence {k} missing (R1 R02)"); full = False; continue
                    if lab in ("SATISFIED", "PARTIALLY_SATISFIED"):
                        if not isinstance(e, dict) or not evidence_ok(e.get("evidence")) or not interval(e.get("interval")):
                            errors.append(f"{xid}: {k} {lab} without resolvable evidence and interval (R1 R05)")
                            full = False; continue
                    if lab != "SATISFIED":
                        full = False; continue
                    if not e.get("operating_conditions") or not e.get("geographic_boundary"):
                        full = False
                    ivs.append(interval(e.get("interval")))
                fa = x.get("functional_availability")
                if fa == "ESTABLISHED":
                    if not full:
                        errors.append(f"{xid}: functional availability ESTABLISHED without five SATISFIED correspondences carrying evidence, interval, boundary and operating conditions (BAEA-003-D §7, R1 R05)")
                    elif max(i[0] for i in ivs) > min(i[1] for i in ivs):
                        errors.append(f"{xid}: ESTABLISHED but correspondence intervals do not overlap (R1 R06)")
                    if str(x.get("evidence_basis", "")).startswith("NOT_ACQUIRED"):
                        errors.append(f"{xid}: ESTABLISHED with evidence_basis NOT_ACQUIRED (R1 R05)")
                    if x.get("verification_outcome") != "VERIFIED_WITHIN_SCOPE":
                        errors.append(f"{xid}: ESTABLISHED without verification_outcome VERIFIED_WITHIN_SCOPE (R1 R05)")
                if fa == "CONDITIONALLY_ESTABLISHED" and not x.get("availability_scope"):
                    errors.append(f"{xid}: CONDITIONALLY_ESTABLISHED without availability_scope (R1 R06)")
    top_text = "".join(p_.read_text() for p_ in sorted(R.glob("*.json")))
    for ref in set(re.findall(r"\b(?:" + "|".join(sorted(prefixes)) + r")-\d{3}\b", cs_text + top_text)) - cs_ids:
        errors.append(f"dangling case-study reference {ref}")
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
print(f"{len(errors)} problem(s); {len(src)} sources, {len(uids)} unknowns, {len(tids)} transformations")
sys.exit(1 if errors else 0)
