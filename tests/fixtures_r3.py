"""BAEA-003-R3 synthetic fixtures (R20, R21, R22), with baseline and corrected expectations (not a test module).

Baseline is 59238d5 (the reviewed R2 commit). Each must-reject fixture is given the same input at the baseline
and on the corrected tree, so the baseline column shows the defect the work order reports and the corrected
column shows it closed. Must-accept fixtures ("Acceptance: ...") guard against over-correction.

Expectations were written from the R3 work order and the validator rules before the matrix was run. Synthetic
values only; nothing here describes a real facility, review or reviewer.
"""
import copy, hashlib, json, pathlib

import fixtures_r2 as R2

ROOT = pathlib.Path(__file__).resolve().parents[1]
MANIFEST = "../SOURCE_MANIFEST.json"   # harness path, relative to the case-study registers directory
SC_F = R2.SC_F
_M = json.loads((ROOT / "case_studies/petroleum_forecast_2027/SOURCE_MANIFEST.json").read_text())
SHA = {s["source_id"]: s.get("sha256") for s in _M["sources"]}
SYN_SRC = R2.SYN_SRC
REC_PATH = "reports/synthetic_verification_records/VE-001.md"
REC_TEXT = b"Synthetic verification record for fixture use only. No review took place.\n"

# R21 ---------------------------------------------------------------------------------------------
INDEPENDENT = {"implemented_or_modified_the_examined_code_or_records": "NO", "authored_the_examined_claim": "NO",
               "operated_by_or_instructed_by_the_implementer": "NO", "relied_on_a_summary_instead_of_the_source": "NO",
               "examined_the_declared_source_version": "YES"}


def event(eid="VE-001", who="Synthetic reviewer", claim="Synthetic claim", src=SYN_SRC, sha=None, result="CONFIRMED",
          rel=None, rec_sha=None, date="2026-11-30"):
    return {"event_id": eid, "reviewer_or_instrument": who, "relationship_to_implementation": dict(INDEPENDENT, **(rel or {})),
            "declaration_status": "DECLARED_NOT_AUDITED",
            "source_version": {"source_ref": src, "version": "Synthetic version", "sha256": SHA.get(src) if sha is None else sha},
            "claim_examined": claim, "method": "Synthetic method", "scope": "Synthetic scope", "exclusions": [],
            "date": date, "result": result, "unresolved_conditions": [],
            "verification_record": {"path": REC_PATH, "sha256": rec_sha or hashlib.sha256(REC_TEXT).hexdigest()}}


def ev3(ref="VE-001", by="Synthetic reviewer", status="INDEPENDENTLY_VERIFIED", date="2026-11-30"):
    e = R2.ev(status=status)
    e["verification"].update(verified_by=by, date=date)
    if ref is not None:
        e["verification"]["event_ref"] = ref
    return e


def comp3(status, e=None):
    return {"status": status, "operation": "Synthetic documented correspondence operation", "evidence": [e or ev3()]}


def jc3(e=None):
    return {"boundary_correspondence": comp3("ESTABLISHED", e), "operating_condition_compatibility": comp3("COMPATIBLE", e),
            "temporal_overlap": comp3("OVERLAPPING", e), "joint_functional_compatibility": comp3("COMPATIBLE", e)}


def sc_claim(e=None):
    """A service-completion record claiming JOINTLY_COMPATIBLE / VERIFIED_WITHIN_SCOPE on evidence record e."""
    e = e or ev3()
    return lambda o: R2.sc_full(o, [copy.deepcopy(e)], jc=jc3(e))


def tree_events(*events, write_record=True, drop_register=False):
    def t(d):
        p = d / "registers/VERIFICATION_EVENT_REGISTER.json"
        if drop_register:
            p.unlink(); return
        reg = json.loads(p.read_text()); reg["events"] = [copy.deepcopy(e) for e in events]
        p.write_text(json.dumps(reg))
        if write_record:
            (d / REC_PATH).parent.mkdir(parents=True, exist_ok=True); (d / REC_PATH).write_bytes(REC_TEXT)
    return t


V = []


def vx(fid, req, desc, file, mutate, tree, expect_baseline, expect_corrected, text=None):
    V.append(dict(id=fid, requirement=req, description=desc, file=file, mutate=mutate, tree=tree,
                  expect_baseline=expect_baseline, expect_corrected=expect_corrected, text=text))


NB = "not backed by an independent verification event"
vx("F21-01", "R21", "INDEPENDENTLY_VERIFIED with verified_by 'Perplexity Computer' and no verification event",
   SC_F, sc_claim(ev3(ref=None, by="Perplexity Computer")), None, "PASS", "FAIL", NB)
vx("F21-02", "R21", "INDEPENDENTLY_VERIFIED with verified_by 'x' and no verification event",
   SC_F, sc_claim(ev3(ref=None, by="x")), None, "PASS", "FAIL", NB)
vx("F21-03", "R21", "Event declares the reviewer implemented the examined code",
   SC_F, sc_claim(), tree_events(event(rel={"implemented_or_modified_the_examined_code_or_records": "YES"})), "PASS", "FAIL", "independence rule")
vx("F21-04", "R21", "Event leaves a relationship dimension UNDECLARED",
   SC_F, sc_claim(), tree_events(event(rel={"relied_on_a_summary_instead_of_the_source": "UNDECLARED"})), "PASS", "FAIL", "independence rule")
vx("F21-05", "R21", "Event examined a different claim from the one the evidence record supports",
   SC_F, sc_claim(), tree_events(event(claim="A different synthetic claim")), "PASS", "FAIL", "claim_examined differs")
vx("F21-06", "R21", "Event's preserved verification record is missing",
   SC_F, sc_claim(), tree_events(event(), write_record=False), "PASS", "FAIL", "not found")
vx("F21-07", "R21", "Event's preserved verification record does not match its sha256",
   SC_F, sc_claim(), tree_events(event(rec_sha="0" * 64)), "PASS", "FAIL", "does not match its sha256")
vx("F21-08", "R21", "Event's source_version sha256 differs from the manifest checksum",
   SC_F, sc_claim(), tree_events(event(sha="1" * 64)), "PASS", "FAIL", "differs from the manifest checksum")
vx("F21-09", "R21", "Event result UNRESOLVED backing INDEPENDENTLY_VERIFIED",
   SC_F, sc_claim(), tree_events(event(result="UNRESOLVED")), "PASS", "FAIL", "not CONFIRMED")
vx("F21-10", "R21", "Evidence verified_by differs from the event's reviewer",
   SC_F, sc_claim(ev3(by="Another synthetic reviewer")), tree_events(event()), "PASS", "FAIL", "reviewer_or_instrument differs")
vx("F21-11", "R21", "Reviewer named 'Independent Reviewer' but declared as operated by the implementer",
   SC_F, sc_claim(ev3(by="Independent Reviewer")),
   tree_events(event(who="Independent Reviewer", rel={"operated_by_or_instructed_by_the_implementer": "YES"})), "PASS", "FAIL", "independence rule")
vx("F21-12", "R21", "Verification event register missing",
   None, None, tree_events(drop_register=True), "PASS", "FAIL", "verification event register")
vx("F21-13", "R21", "Acceptance: matching event with independent declarations and a preserved record",
   SC_F, sc_claim(), tree_events(event()), "PASS", "PASS")
vx("F21-14", "R21", "Acceptance: evidence UNRESOLVED, nothing claimed",
   SC_F, lambda o: R2.sc_full(o, [ev3(ref=None, status="UNRESOLVED")], claim=False), None, None, "PASS")
vx("F21-15", "R21", "Acceptance: evidence CHECKED_BY_IMPLEMENTER, nothing claimed",
   SC_F, lambda o: R2.sc_full(o, [ev3(ref=None, by="Perplexity Computer", status="CHECKED_BY_IMPLEMENTER")], claim=False), None, None, "PASS")
vx("F21-16", "R21", "Acceptance (limit of the check): event named 'Perplexity Computer' with independent declarations passes, "
   "because names are not read and declarations are not audited",
   SC_F, sc_claim(ev3(by="Perplexity Computer")), tree_events(event(who="Perplexity Computer")), "PASS", "PASS")

# R2 must-accepts restated with a backing event (R21 requires one for INDEPENDENTLY_VERIFIED) -------------
vx("F15-02-R3", "R15, R21", "Acceptance (F15-02 restated): different boundary labels with a documented operation and event-backed evidence",
   SC_F, lambda o: R2.sc_full(o, [ev3()], geo="Synthetic region B", jc=jc3()), tree_events(event()), "PASS", "PASS")
vx("F15-04-R3", "R15, R21", "Acceptance (F15-04 restated): spatiotemporal record, all components established on event-backed evidence",
   R2.ST_F, lambda o: R2.st_full(o, [ev3()], jc=jc3()), tree_events(event()), "PASS", "PASS")
vx("F15-07-R3", "R15, R21", "Acceptance (F15-07 restated): different labels, nothing claimed, event-backed evidence",
   SC_F, lambda o: R2.sc_full(o, [ev3()], geo="Synthetic region B", claim=False), tree_events(event()), "PASS", "PASS")
vx("F16-07-R3", "R16, R21", "Acceptance (F16-07 restated): INDEPENDENTLY_VERIFIED capacity on an event-backed record",
   R2.II_F, lambda o: o["records"][0].update(capacity_status_verification="INDEPENDENTLY_VERIFIED", capacity_status_evidence=[ev3()]),
   tree_events(event()), "PASS", "PASS")

# R22 ---------------------------------------------------------------------------------------------
T0, T1, T2 = "2026-11-30T23:41:33Z", "2026-11-30T23:58:20Z", "2026-12-01T01:20:36Z"


def e_(seq, kind, at, status, evidence=(), basis="Synthetic basis"):
    return {"event_seq": seq, "kind": kind, "at": at, "recorded_at": "synthetic", "status": status,
            "transition_evidence": list(evidence), "work_order": "SYNTHETIC", "basis": basis}


def c_(status, sources=(), **kw):
    d = {"component": f"Synthetic component {status} {len(sources)}", "status": status, "sources": list(sources)}
    d.update(kw)
    return d


def item(iid, text, events, comps, sources=(), effective=None):
    events = copy.deepcopy(events); events[0]["recorded_status_text"] = text
    last = events[-1]
    eff = effective or last["status"]
    return {"item": f"Synthetic item {iid}", "status": text, "sources": list(sources), "item_id": iid,
            "status_events": events,
            "effective_status": {"status": eff, "as_of": last["at"], "as_of_event_seq": last["event_seq"]},
            "acquisition_scope": {"declared_scope": "Synthetic scope", "components": comps},
            "outstanding_requirements": [c["component"] for c in comps if c["status"] != "ACQUIRED_PRESERVED"]}


def add(*items):
    return lambda m: m["acquisition_checklist_section_2"].extend(copy.deepcopy(list(items)))


def edit(iid, f):
    def g(m):
        f(next(i for i in m["acquisition_checklist_section_2"] if i.get("item_id") == iid))
    return g


X = "STEO-2026-11-XLSX"
OA = e_(1, "ORIGINAL_RECORD", T0, "NOT_ACQUIRED")
ACQ_P = e_(2, "ACQUISITION", T1, "PARTIALLY_ACQUIRED", [X])
PARTIAL = [c_("ACQUIRED_PRESERVED", [X]), c_("NOT_ACQUIRED")]
PC = "partial acquisition must not be promoted"

vx("F22-01", "R22", "Acceptance: historical-only item (original record, no later event)",
   MANIFEST, add(item("ACQ-91", "NOT_YET_ACQUIRED", [OA], [c_("NOT_ACQUIRED")])), None, "PASS", "PASS")
vx("F22-02", "R22", "Acceptance: partial acquisition recorded as PARTIALLY_ACQUIRED",
   MANIFEST, add(item("ACQ-91", "NOT_YET_ACQUIRED", [OA, ACQ_P], PARTIAL)), None, "PASS", "PASS")
vx("F22-03", "R22", "One component acquired, another outstanding, effective status ACQUIRED",
   MANIFEST, add(item("ACQ-91", "NOT_YET_ACQUIRED", [OA, dict(ACQ_P, status="ACQUIRED")], PARTIAL)), None, "PASS", "FAIL", PC)
vx("F22-04", "R22", "Acceptance: complete acquisition, every component preserved",
   MANIFEST, add(item("ACQ-91", "NOT_YET_ACQUIRED", [OA, dict(ACQ_P, status="ACQUIRED")], [c_("ACQUIRED_PRESERVED", [X])])), None, "PASS", "PASS")
vx("F22-05", "R22", "Two same-time events disagree and the effective status is not CONFLICTING_UNRESOLVED",
   MANIFEST, add(item("ACQ-91", "NOT_YET_ACQUIRED", [OA, ACQ_P, e_(3, "ACCESS", T1, "ACCESSED_NOT_PRESERVED", ["IEA-OMR-2026-11"])],
                      PARTIAL, effective="PARTIALLY_ACQUIRED")), None, "PASS", "FAIL", "must be CONFLICTING_UNRESOLVED")
vx("F22-06", "R22", "Acceptance: conflicting component recorded as CONFLICTING_UNRESOLVED",
   MANIFEST, add(item("ACQ-91", "NOT_YET_ACQUIRED", [OA, e_(2, "CONFLICT_RECORDED", T1, "CONFLICTING_UNRESOLVED", [X])],
                      [c_("CONFLICTING", [X], note="Synthetic: two sources disagree on whether this is the table needed")])), None, "PASS", "PASS")
vx("F22-07", "R22", "Acceptance: unresolved item recorded as UNRESOLVED",
   MANIFEST, add(item("ACQ-91", "UNCLEAR", [e_(1, "ORIGINAL_RECORD", T0, "UNRESOLVED")], [c_("UNRESOLVED", note="Synthetic: not traced")])), None, "PASS", "PASS")
vx("F22-08", "R22", "Unresolved component with effective status NOT_ACQUIRED",
   MANIFEST, add(item("ACQ-91", "UNCLEAR", [e_(1, "ORIGINAL_RECORD", T0, "NOT_ACQUIRED")], [c_("UNRESOLVED", note="Synthetic: not traced")])), None, "PASS", "FAIL", PC)
vx("F22-09", "R22", "Original status text overwritten with the current status",
   MANIFEST, edit("ACQ-16", lambda i: i.update(status="PARTIALLY_ACQUIRED")), None, "PASS", "FAIL", "recorded_status_text")
vx("F22-10", "R22", "Status change with no transition evidence",
   MANIFEST, add(item("ACQ-91", "NOT_YET_ACQUIRED", [OA, dict(ACQ_P, transition_evidence=[])], PARTIAL)), None, "PASS", "FAIL", "transition_evidence")
vx("F22-11", "R22", "ACQUIRED_PRESERVED component citing a web source that was not preserved",
   MANIFEST, add(item("ACQ-91", "NOT_YET_ACQUIRED", [OA, dict(ACQ_P, status="ACQUIRED", transition_evidence=["IEA-OMR-2026-11"])],
                      [c_("ACQUIRED_PRESERVED", ["IEA-OMR-2026-11"])])), None, "PASS", "FAIL", "preserved")


def _baseline_opec(i):
    for k in ("item_id", "status_events", "effective_status", "acquisition_scope", "outstanding_requirements"):
        i.pop(k)
vx("F22-12", "R22", "OPEC baseline counterexample: the 59238d5 item (NOT_YET_ACQUIRED plus a PARTIAL note), no retrievable effective status",
   MANIFEST, edit("ACQ-16", _baseline_opec), None, "PASS", "FAIL", "not retrievable")
# 2026-12-31 (WO-MOMRPULL1): ACQ-16's components became ACCESSED_NOT_PRESERVED when the held OPEC files
# were removed, so the derivation this fixture forces now gives ACCESSED_NOT_PRESERVED, not PARTIALLY_ACQUIRED.
vx("F22-13", "R22", "OPEC item structured but effective status left at NOT_ACQUIRED while its components are accessed, not preserved",
   MANIFEST, edit("ACQ-16", lambda i: (i["status_events"].__delitem__(slice(1, None)),
                                       i["effective_status"].update(status="NOT_ACQUIRED", as_of=T0, as_of_event_seq=1))), None, "PASS", "FAIL", "components give ACCESSED_NOT_PRESERVED")
vx("F22-14", "R22", "A source from the original sources list dropped from every component",
   MANIFEST, edit("ACQ-02", lambda i: i["acquisition_scope"]["components"][0]["sources"].remove("STEO-2026-01-XLSX")), None, "PASS", "FAIL", "STEO-2026-01-XLSX")
vx("F22-15", "R22", "Acceptance: reclassification at the original time with a basis and evidence",
   MANIFEST, add(item("ACQ-91", "ACQUIRED", [e_(1, "ORIGINAL_RECORD", T0, "ACQUIRED"), e_(2, "RECLASSIFICATION", T0, "PARTIALLY_ACQUIRED", [X])], PARTIAL, sources=[X])), None, "PASS", "PASS")
vx("F22-16", "R22", "Reclassification without a basis",
   MANIFEST, add(item("ACQ-91", "ACQUIRED", [e_(1, "ORIGINAL_RECORD", T0, "ACQUIRED"), e_(2, "RECLASSIFICATION", T0, "PARTIALLY_ACQUIRED", [X], basis="")], PARTIAL, sources=[X])), None, "PASS", "FAIL", "without a basis")

# R20 (steo_common.select_rows, synthetic rows and formats) ------------------------------------------
G, N = ("solid", "rgb", "FFD9D9D9", 0.0), (None, None, None, 0.0)   # gray fill, no fill


def fm(fill=(N, G), bold=(False, False), italic=(False, False), nf="0.00"):
    return [(fill[k], bold[k], italic[k], nf) for k in range(2)]


ROWS = R2.rows(("x_a", "World total", 1.0, 2.0))   # x_a repeated in rows 2 and 4 with identical values and metadata


def fmts(second, first=None):
    base = first or fm()
    return {1: base, 2: fm(), 3: second}


X20 = []


def xx(fid, desc, marker, formats, expect_baseline, expect_corrected, classification, codes=("x_a", "x_b"), rows=ROWS, must_accept=False):
    X20.append(dict(id=fid, requirement="R20", description=desc, marker=marker, formats=formats, rows=rows, codes=set(codes),
                    expect_baseline=expect_baseline, expect_corrected=expect_corrected, classification=classification))


xx("F20-01", "Selected repeat, SHADING declared, fill differs in one date column (declared marker conflict)",
   "SHADING", fmts(fm(fill=(G, G))), "ACCEPT", "RAISE", "NUMERICALLY_IDENTICAL_DECLARED_MARKER_CONFLICT")
xx("F20-02", "Acceptance: selected repeat, SHADING declared, identical formatting",
   "SHADING", fmts(fm()), "ACCEPT", "ACCEPT", "IDENTICAL_WITHIN_COMPARISON_SCOPE")
xx("F20-03", "Acceptance: selected repeat, SHADING declared, bold differs (a property the note gives no meaning)",
   "SHADING", fmts(fm(bold=(True, True))), "ACCEPT", "ACCEPT", "IDENTICAL_WITHIN_COMPARISON_SCOPE")
xx("F20-04", "Selected repeat, BOLD_ITALIC declared, italic differs",
   "BOLD_ITALIC", fmts(fm(italic=(False, True))), "ACCEPT", "RAISE", "NUMERICALLY_IDENTICAL_DECLARED_MARKER_CONFLICT")
xx("F20-05", "Selected repeat, marker UNSPECIFIED by the caller",
   "UNSPECIFIED", fmts(fm()), "ACCEPT", "RAISE", "NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED")
xx("F20-06", "Selected repeat, SHADING declared but no formatting supplied",
   "SHADING", None, "ACCEPT", "RAISE", "NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED")
xx("F20-07", "Selected repeat, sheet note not one of the recognised phrases (UNRECOGNIZED)",
   "UNRECOGNIZED", fmts(fm()), "ACCEPT", "RAISE", "NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED")
xx("F20-08", "Acceptance: selected repeat on a sheet that declares no marker (NONE_DECLARED)",
   "NONE_DECLARED", fmts(fm(fill=(G, G))), "ACCEPT", "ACCEPT", "IDENTICAL_WITHIN_COMPARISON_SCOPE")
xx("F20-09", "Unselected repeat with a declared marker conflict is recorded, not failed",
   "SHADING", fmts(fm(fill=(G, G))), "ACCEPT", "ACCEPT", "NUMERICALLY_IDENTICAL_DECLARED_MARKER_CONFLICT", codes=("x_b",))

# Earlier fixtures and tests that R3 changes. Each keeps its body; the reason and replacement are stated.
SUPERSEDED = {
    "F15-02": "R21: its must-accept evidence is INDEPENDENTLY_VERIFIED with no verification event. Restated as F15-02-R3 with a backing event.",
    "F15-04": "R21: as F15-02. Restated as F15-04-R3.",
    "F15-07": "R21: as F15-02. Restated as F15-07-R3.",
    "F16-07": "R21: as F15-02. Restated as F16-07-R3.",
    "F18-05": "R20: the call gives no marker, so a selected repeat is now NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED (F20-05). Restated as F20-02.",
}


# Event-backed re-run of the R2 validator fixtures ----------------------------------------------------
import contextlib, inspect  # noqa: E402


@contextlib.contextmanager
def event_backed():
    """Patch fixtures_r2.ev so every INDEPENDENTLY_VERIFIED record cites a matching, independent event, and yield a
    tree mutation that writes those events. R2 fixtures then fail or pass for their own reason, not for R21."""
    orig, used = R2.ev, {}

    def ev(*a, **k):
        b = inspect.signature(orig).bind(*a, **k); b.apply_defaults()
        e = orig(*a, **k)
        if b.arguments["status"] == "INDEPENDENTLY_VERIFIED":
            e["verification"]["event_ref"] = used.setdefault(b.arguments["src"], f"VE-{len(used) + 1:03d}")
        return e

    def tree(d):
        evs = []
        for s, i in used.items():
            x = event(eid=i, src=s)
            if x["source_version"]["sha256"] is None:
                x["source_version"]["sha256_status"] = "NOT_AVAILABLE"
            evs.append(x)
        tree_events(*evs)(d)

    R2.ev = ev
    try:
        yield tree
    finally:
        R2.ev = orig
