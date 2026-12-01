"""BAEA-003-R2 synthetic fixtures (not a test module).

Each validator fixture states the defect it exercises, a mutation in the baseline schema (482a87e, contract
v1) and a mutation in the corrected schema (contract v2), and the expected outcome of each. The baseline
expectation describes the defect: what the reviewed commit did. All values are synthetic test inputs, not
claims about real capacity, facilities or sources; source ids are existing ids used only so references resolve.
tests/test_r2_regressions.py asserts the corrected expectations; scripts/run_fixture_matrix.py runs both.
"""
import copy

SYN_SRC = "STEO-2026-11-PDF"
SC_F, ST_F, II_F = "SERVICE_COMPLETION_REGISTER.json", "SPATIOTEMPORAL_CAPABILITY_REGISTER.json", "INDUSTRIAL_INTERRUPTION_REGISTER.json"
IV = {"start": "2027-01-01", "end": "2027-12-31"}


def ev(corr="SUPPORTS", status="INDEPENDENTLY_VERIFIED", locator="Synthetic locator, page 1", acc="ACCESSIBLE_AT_RETRIEVAL", src=SYN_SRC):
    return {"source_ref": src, "accessibility": acc, "locator": locator, "supported_claim": "Synthetic claim",
            "applicable_boundary": "Synthetic region A", "correspondence": corr,
            "verification": {"status": status, "verified_by": "Synthetic reviewer", "date": "2026-11-30", "method": "Synthetic method"}}


def comp(status, op="Synthetic documented correspondence operation", evidence=None):
    return {"status": status, "operation": op, "evidence": [ev()] if evidence is None else evidence}


def jc_all(b="ESTABLISHED", o="COMPATIBLE", t="OVERLAPPING", f="COMPATIBLE"):
    return {"boundary_correspondence": comp(b), "operating_condition_compatibility": comp(o),
            "temporal_overlap": comp(t), "joint_functional_compatibility": comp(f)}


# Service completion builders -------------------------------------------------------------------
def sc_full(o, evidence, geo="Synthetic region A", func="Synthetic function", agg="Synthetic region A", req="Synthetic function", jc=None, claim=True):
    x = o["records"][0]
    x.update(aggregate_geographic_boundary=agg, functional_requirement=req)
    for k in o["joint_conditions_required"]:
        x["joint_conditions"][k] = {"status": "SATISFIED", "interval": dict(IV), "geographic_boundary": geo,
                                    "functional_boundary": func, "evidence": copy.deepcopy(evidence)}
    if claim:
        x.update(joint_compatibility="JOINTLY_COMPATIBLE", completion_status="FUNCTIONAL_OPERATION_VERIFIED", verification_outcome="VERIFIED_WITHIN_SCOPE")
    if jc is not None:
        x["joint_correspondence"] = jc
    return x


def st_full(o, evidence, opcond="Synthetic conditions", jc=None, ivs=None):
    x = o["records"][0]
    for k in o["correspondences_required"]:
        x[k] = "SATISFIED"
        x["correspondence_evidence"][k] = {"evidence": copy.deepcopy(evidence), "interval": (ivs or {}).get(k, dict(IV)),
                                           "geographic_boundary": "Synthetic region A", "operating_conditions": opcond}
    x.update(functional_availability="ESTABLISHED", verification_outcome="VERIFIED_WITHIN_SCOPE", evidence_basis="SYNTHETIC")
    if jc is not None:
        x["joint_correspondence"] = jc
    return x


def rec(reg, coll, rid, key):
    def get(o):
        return next(x for x in o[coll] if x[key] == rid)
    return get


def set_field(file_coll_key_id, field, value):
    coll, key, rid = file_coll_key_id
    def m(o):
        next(x for x in o[coll] if x[key] == rid)[field] = value
    return m


def unk0(**kw):
    def m(o):
        o["unknowns"][0].update(kw)
    return m


F = []


def fx(fid, req, desc, file, baseline, corrected, expect_baseline, expect_corrected, text=None):
    F.append(dict(id=fid, requirement=req, description=desc, file=file, baseline=baseline, corrected=corrected,
                  expect_baseline=expect_baseline, expect_corrected=expect_corrected, text=text))


# R15 boundary and operating-condition compatibility ----------------------------------------------
fx("F15-01", "R15", "Identical boundary labels with no documented correspondence operation claim JOINTLY_COMPATIBLE",
   SC_F, lambda o: sc_full(o, [SYN_SRC]),
   lambda o: sc_full(o, [ev()], jc={k: comp("UNRESOLVED", None, []) for k in jc_all()}),
   "PASS", "FAIL", "needs boundary_correspondence ESTABLISHED")
fx("F15-02", "R15", "Different boundary labels with a documented, independently verified correspondence operation",
   SC_F, lambda o: sc_full(o, [SYN_SRC], geo="Synthetic region B"),
   lambda o: sc_full(o, [ev()], geo="Synthetic region B", jc=jc_all()),
   "FAIL", "PASS")
fx("F15-03", "R15", "Operating conditions present but incompatible; capability claimed ESTABLISHED",
   ST_F, lambda o: st_full(o, [SYN_SRC], opcond="Synthetic conditions incompatible with the requirement"),
   lambda o: st_full(o, [ev()], opcond="Synthetic conditions incompatible with the requirement", jc=jc_all(o="INCOMPATIBLE")),
   "PASS", "FAIL", "are negative")
fx("F15-04", "R15", "Acceptance: all components established with operations and independently verified evidence",
   ST_F, None, lambda o: st_full(o, [ev()], jc=jc_all()), None, "PASS")
fx("F15-05", "R15", "Boundary correspondence ESTABLISHED with neither an operation nor evidence",
   ST_F, None, lambda o: st_full(o, [ev()], jc={**jc_all(), "boundary_correspondence": comp("ESTABLISHED", None, [])}),
   None, "FAIL", "without a documented operation or evidence")
fx("F15-06", "R15", "temporal_overlap declared OVERLAPPING while component intervals are disjoint",
   ST_F, None, lambda o: st_full(o, [ev()], jc=jc_all(), ivs={"temporal_correspondence": {"start": "2029-01-01", "end": "2029-12-31"}}),
   None, "FAIL", "do not overlap")
fx("F15-07", "R15", "Acceptance: different labels, nothing claimed, all components UNRESOLVED",
   SC_F, None, lambda o: sc_full(o, [ev()], geo="Synthetic region B", claim=False), None, "PASS")

# R16 evidence-to-claim correspondence --------------------------------------------------------------
fx("F16-01", "R16", "Conditions SATISFIED and outcome VERIFIED_WITHIN_SCOPE on bare resolvable identifiers",
   SC_F, lambda o: sc_full(o, [SYN_SRC]), lambda o: sc_full(o, [SYN_SRC], jc=jc_all()),
   "PASS", "FAIL", "a bare identifier is not an evidence record")
fx("F16-02", "R16", "Evidence record resolves but DOES_NOT_SUPPORT the condition marked SATISFIED",
   SC_F, None, lambda o: sc_full(o, [ev(corr="DOES_NOT_SUPPORT")], claim=False), None, "FAIL", "without interval, boundaries and resolvable evidence")
fx("F16-03", "R16", "SUPPORTS with locator NOT_RECORDED",
   SC_F, None, lambda o: sc_full(o, [ev(locator="NOT_RECORDED")], claim=False), None, "FAIL", "SUPPORTS without locator")
fx("F16-04", "R16", "ESTABLISHED on evidence checked only by the implementer",
   ST_F, None, lambda o: st_full(o, [ev(status="CHECKED_BY_IMPLEMENTER")], jc=jc_all()), None, "FAIL", "independently verified")
fx("F16-05", "R16", "OPERATIONAL capacity on a resolvable source identifier only",
   II_F, lambda o: o["records"][0].update(capacity_status="OPERATIONAL"),
   lambda o: (o["records"][0].update(capacity_status="OPERATIONAL"), o["records"][0].pop("capacity_status_evidence", None)),
   "PASS", "FAIL", "a resolvable identifier alone is not evidence")
fx("F16-06", "R16", "capacity_status_verification INDEPENDENTLY_VERIFIED without an independently verified record",
   II_F, None, lambda o: o["records"][0].update(capacity_status_verification="INDEPENDENTLY_VERIFIED"), None, "FAIL", "without an independently verified SUPPORTS record")
fx("F16-07", "R16", "Acceptance: INDEPENDENTLY_VERIFIED capacity with a supporting, independently verified record",
   II_F, None, lambda o: o["records"][0].update(capacity_status_verification="INDEPENDENTLY_VERIFIED", capacity_status_evidence=[ev()]), None, "PASS")
fx("F16-08", "R16", "SUPPORTS from a source recorded as INACCESSIBLE",
   SC_F, None, lambda o: sc_full(o, [ev(acc="INACCESSIBLE")], claim=False), None, "FAIL", "SUPPORTS without locator")

# R17 reference integrity ---------------------------------------------------------------------------
ST0 = ("records", "capability_id", "ST-001")
fx("F17-01", "R17", "Malformed identifier U-05 in a structured field", ST_F,
   lambda o: o["records"][0]["unknowns"].append("U-05"), lambda o: o["records"][0]["unknowns"].append("U-05"), "PASS", "FAIL", "is malformed")
fx("F17-02", "R17", "Lower-case identifier u-054", ST_F,
   lambda o: o["records"][0]["unknowns"].append("u-054"), lambda o: o["records"][0]["unknowns"].append("u-054"), "PASS", "FAIL", "is malformed")
fx("F17-03", "R17", "Object in place of a reference list", ST_F,
   lambda o: o["records"][0].update(dependency_references={"ref": "II-014"}), lambda o: o["records"][0].update(dependency_references={"ref": "II-014"}), "PASS", "FAIL", "has type dict")
fx("F17-04", "R17", "Number in place of a reference (baseline rejects it only through the unrelated R01 number check, not as a reference error)", ST_F,
   lambda o: o["records"][0].update(dependency_references=14), lambda o: o["records"][0].update(dependency_references=14), "FAIL", "FAIL", "has type int")
fx("F17-04b", "R17", "Boolean in place of a reference", ST_F,
   lambda o: o["records"][0].update(dependency_references=True), lambda o: o["records"][0].update(dependency_references=True), "PASS", "FAIL", "has type bool")
fx("F17-05", "R17", "Comma-joined string with a wrong-class reference (CC in a field typed IS)", "RECOVERY_CONDITION_REGISTER.json",
   lambda o: o["conditions"][0].update(constraint_addressed="IS-001, CC-001"), lambda o: o["conditions"][0].update(constraint_addressed="IS-001, CC-001"), "PASS", "FAIL", "CC-001 is dangling or of the wrong type")
fx("F17-06", "R17", "Empty source_references on a record that reports sources", SC_F,
   lambda o: o["records"][0].update(source_references=[]), lambda o: o["records"][0].update(source_references=[]), "PASS", "FAIL", "does not declare that no evidence was acquired")
fx("F17-07", "R17", "Record id given as a source where indirection is not permitted", "FORECAST_ASSUMPTION_REGISTER.json",
   lambda o: o["assumptions"][0].update(source_reference="CC-001"), lambda o: o["assumptions"][0].update(source_reference="CC-001"), "PASS", "FAIL", "indirection is not permitted here")
fx("F17-08", "R17", "Lower-case source id in source_references", SC_F,
   lambda o: o["records"][0]["source_references"].append("argus-2026-11-16"), lambda o: o["records"][0]["source_references"].append("argus-2026-11-16"), "PASS", "FAIL", "not a well-formed source id")
fx("F17-09", "R17", "Prose forecast_id that is neither an edition nor a declared label", "FORECAST_ASSUMPTION_REGISTER.json",
   lambda o: o["assumptions"][0].update(forecast_id="STEO November"), lambda o: o["assumptions"][0].update(forecast_id="STEO November"), "PASS", "FAIL", "matches no manifest edition")
fx("F17-10", "R17", "Empty element in a comma-joined structured string", "RECOVERY_CONDITION_REGISTER.json",
   lambda o: o["conditions"][0].update(constraint_addressed="IS-001, "), lambda o: o["conditions"][0].update(constraint_addressed="IS-001, "), "PASS", "FAIL", "empty reference")
fx("F17-11", "R17", "Bare string in place of an evidence list", ST_F,
   None, lambda o: o["records"][0]["correspondence_evidence"]["resource_correspondence"].update(evidence=SYN_SRC), None, "FAIL", "has type str")
fx("F17-12", "R17", "Acceptance: valid comma-joined references, prose with valid ids, permitted FA indirection (current registers)", SC_F,
   lambda o: None, lambda o: None, "PASS", "PASS")

# R19 top-level zero and unknown semantics ----------------------------------------------------------
U = "registers/UNKNOWN_REGISTER.json"
fx("F19-01", "R19", "Legitimate zero bound with ESTABLISHED_ZERO_BOUND and a basis", U,
   unk0(known_lower_bound=0, known_lower_bound_status="ESTABLISHED_ZERO_BOUND", known_lower_bound_basis="Synthetic: a count cannot be negative"),
   unk0(known_lower_bound=0, known_lower_bound_status="ESTABLISHED_ZERO_BOUND", known_lower_bound_basis="Synthetic: a count cannot be negative"), "FAIL", "PASS")
fx("F19-02", "R19", "Unlabelled 0 bound", U, unk0(known_lower_bound=0), unk0(known_lower_bound=0), "FAIL", "FAIL", "without a zero status")
fx("F19-03", "R19", "Zero status with a null value (legitimate zero converted to null)", U,
   unk0(known_lower_bound_status="MEASURED_ZERO", known_lower_bound_basis="Synthetic"), unk0(known_lower_bound_status="MEASURED_ZERO", known_lower_bound_basis="Synthetic"), "PASS", "FAIL", "must not become null")
fx("F19-04", "R19", "Number with UNKNOWN_BOUND", U,
   unk0(known_upper_bound=5, known_upper_bound_status="UNKNOWN_BOUND"), unk0(known_upper_bound=5, known_upper_bound_status="UNKNOWN_BOUND"), "PASS", "FAIL", "must not become a number")
fx("F19-05", "R19", "Unlabelled nonzero bound", U, unk0(known_upper_bound=5), unk0(known_upper_bound=5), "PASS", "FAIL", "must not become a number")
fx("F19-06", "R19", "BELOW_DETECTION_FLOOR without a detection floor", U,
   unk0(known_upper_bound_status="BELOW_DETECTION_FLOOR"), unk0(known_upper_bound_status="BELOW_DETECTION_FLOOR"), "PASS", "FAIL", "detection_floor")
fx("F19-07", "R19", "Acceptance: BELOW_DETECTION_FLOOR with a positive floor", U, None,
   unk0(known_upper_bound_status="BELOW_DETECTION_FLOOR", known_upper_bound_detection_floor=0.01), None, "PASS")
fx("F19-08", "R19", "Acceptance: measured nonzero bound with basis", U, None,
   unk0(known_upper_bound=5, known_upper_bound_status="MEASURED_BOUND", known_upper_bound_basis="Synthetic"), None, "PASS")
fx("F19-09", "R19", "Dependency edge with a number and quantity_status NOT_MEASURED", "registers/ENERGY_DEPENDENCY_REGISTER.json",
   lambda o: o["edges"][0].update(quantity=5), lambda o: o["edges"][0].update(quantity=5), "PASS", "FAIL", "NOT_MEASURED")
fx("F19-10", "R19", "Acceptance: baseline unknowns with null bounds and no status", U, lambda o: None, lambda o: None, "PASS", "PASS")


# R18 duplicate series (steo_common.select_rows) ---------------------------------------------------
HDR = (None, "Synthetic section (million barrels per day) (a)")
def rows(*extra):
    return [HDR, ("x_a", "World total", 1.0, 2.0), ("x_b", "Other", 3.0, 4.0)] + list(extra)

EXTRACTION = [
    dict(id="F18-01", requirement="R18", description="Selected code repeated with identical values but a different description",
         rows=rows(("x_a", "World total excluding X", 1.0, 2.0)), codes={"x_a", "x_b"}, expect_baseline="ACCEPT", expect_corrected="RAISE", classification="NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED"),
    dict(id="F18-02", requirement="R18", description="Selected code repeated under a different section heading",
         rows=rows((None, "Another section (million barrels per day)"), ("x_a", "World total", 1.0, 2.0)), codes={"x_a", "x_b"}, expect_baseline="ACCEPT", expect_corrected="RAISE", classification="NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED"),
    dict(id="F18-03", requirement="R18", description="Selected code repeated with a different footnote marker",
         rows=rows(("x_a", "World total (b)", 1.0, 2.0)), codes={"x_a", "x_b"}, expect_baseline="ACCEPT", expect_corrected="RAISE", classification="NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED"),
    dict(id="F18-04", requirement="R18", description="Selected code repeated with a missing description",
         rows=rows(("x_a", None, 1.0, 2.0)), codes={"x_a", "x_b"}, expect_baseline="ACCEPT", expect_corrected="RAISE", classification="NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED"),
    dict(id="F18-05", requirement="R18", description="Acceptance: identical values and identical metadata",
         rows=rows(("x_a", "World total", 1.0, 2.0)), codes={"x_a", "x_b"}, expect_baseline="ACCEPT", expect_corrected="ACCEPT", classification="VERIFIED_DUPLICATE"),
    dict(id="F18-06", requirement="R18", description="Selected code repeated with different values",
         rows=rows(("x_a", "World total", 1.0, 9.9)), codes={"x_a", "x_b"}, expect_baseline="RAISE", expect_corrected="RAISE", classification="CONFLICTING"),
    dict(id="F18-07", requirement="R18", description="Unselected code repeated with different values is recorded, not failed",
         rows=rows(("x_c", "C", 5.0, 6.0), ("x_c", "C", 5.0, 7.0)), codes={"x_a", "x_b"}, expect_baseline="ACCEPT_UNRECORDED", expect_corrected="ACCEPT", classification="CONFLICTING"),
]
