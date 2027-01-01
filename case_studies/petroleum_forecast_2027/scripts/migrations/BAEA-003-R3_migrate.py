"""BAEA-003-R3 migration (R21, R22). Idempotent; adds fields and one register, never rewrites existing values.

What it adds:
  * registers/VERIFICATION_EVENT_REGISTER.json (R21) with no events. No independent verification of any
    claim in this repository has been recorded, so the register is empty, not populated with placeholders.
  * To each of the 16 items of SOURCE_MANIFEST.json acquisition_checklist_section_2 (R22): item_id, status_events,
    effective_status, acquisition_scope and outstanding_requirements. The original free-text `status`, the
    original `sources` list and the R2 OPEC note are left exactly as they were.

The first status event of every item classifies the original free text. That classification, the component
split and every later event are Perplexity's reading of the record, made by the implementer, and are not
independent. Each event states its basis. Event times ('at') are the UTC commit times of the commits whose
content is the evidence: e00efe5 (manifest created), 9115cca (IEA and OPEC web sources first declared) and
59238d5 (OPEC appendix preserved). 'recorded_at' says when the event was written into the manifest.

Run from the repository root:
    python case_studies/petroleum_forecast_2027/scripts/migrations/BAEA-003-R3_migrate.py [--check]
"""
import json, pathlib, sys

CS = pathlib.Path(__file__).resolve().parents[2]
REPO = CS.parents[1]
WO, BY = "BAEA-003-R3", "Perplexity Computer (implementer; not independent)"
T0 = "2026-11-30T23:41:33Z"   # e00efe5: manifest and checklist created
T1 = "2026-11-30T23:58:20Z"   # 9115cca: IEA-OMR-2026-11, OPEC-MOMR-2026-11 and OPEC-MOMR-2026-11-COPY declared
T2 = "2026-12-01T01:20:36Z"   # 59238d5: OPEC appendix preserved (R2)
REC0, REC = "2026-11-30 (e00efe5, BAEA-003)", "2026-11-30 (BAEA-003-R3)"
STEO_X = [f"STEO-2026-{m:02d}-XLSX" for m in range(1, 12)]
HB6 = ["HB-OVERVIEW", "HB-INTL-SUPPLY", "HB-CRUDE-PRICE", "HB-REFINING", "HB-BIOFUELS", "HB-HGL"]


def comp(name, status, sources=(), **kw):
    return {"component": name, "status": status, "sources": list(sources), **kw}


def orig(status, basis):
    return {"event_seq": 1, "kind": "ORIGINAL_RECORD", "at": T0, "recorded_at": REC0, "status": status,
            "transition_evidence": [], "work_order": "BAEA-003", "basis": basis, "classified_by": BY}


# item text -> (original-status classification and basis, later events, declared scope, components)
PLAN = {
 "Original forecast publication and data tables": (
    ("ACQUIRED", "Text reads ACQUIRED."), [],
    "The November 2026 STEO report and its data workbook.",
    [comp("November 2026 STEO report", "ACQUIRED_PRESERVED", ["STEO-2026-11-PDF"]),
     comp("November 2026 STEO data tables", "ACQUIRED_PRESERVED", ["STEO-2026-11-XLSX"])]),
 "Historical forecast revisions": (
    ("PARTIALLY_ACQUIRED", "Text reads PARTIAL."), [],
    "Earlier STEO vintages needed to trace revisions to the 2027 forecast.",
    [comp("2026 base workbooks, January to November", "ACQUIRED_PRESERVED", STEO_X,
          note="Of the eleven workbooks, the original sources list names only STEO-2026-01-XLSX, although the status text says all eleven were acquired. All eleven are in the manifest with preserved files."),
     comp("October 2026 STEO report", "ACQUIRED_PRESERVED", ["STEO-2026-10-PDF"]),
     comp("2026 STEO report texts other than October and November", "NOT_ACQUIRED",
          note="Not named in the original status; recorded because stated causes of revisions come from report text."),
     comp("STEO vintages before 2026", "NOT_ACQUIRED")]),
 "EIA Handbook of Energy Modeling Methods": (
    ("ACQUIRED", "Text reads ACQUIRED, qualified as the index page and six STIFS module documents."),
    [{"event_seq": 2, "kind": "RECLASSIFICATION", "at": T0, "recorded_at": REC, "status": "PARTIALLY_ACQUIRED",
      "transition_evidence": ["HB-INDEX"], "work_order": WO, "classified_by": BY,
      "basis": "The preserved index page links 38 PDF documents. Six are preserved. ACQUIRED described the six, not the Handbook. No new source was obtained; the record is reclassified, effective from when it was made."}],
    "The Handbook of Energy Modeling Methods as listed on the preserved index page (38 linked PDF documents).",
    [comp("Handbook index page", "ACQUIRED_PRESERVED", ["HB-INDEX"]),
     comp("Six STIFS module documents named in the original status", "ACQUIRED_PRESERVED", HB6),
     comp("The other 32 PDF documents linked from the preserved index page", "NOT_ACQUIRED",
          note="Includes the STEO jet fuel, motor gasoline, petroleum product price and macroeconomic modules and the Part B methods sections. Whether each is needed for this case study is not assessed here.")]),
 "Petroleum production model documentation": (
    ("PARTIALLY_ACQUIRED", "Text reads PARTIAL."), [],
    "Documentation of the models producing the petroleum production forecast.",
    [comp("International supply documentation (2023)", "ACQUIRED_PRESERVED", ["HB-INTL-SUPPLY"]),
     comp("Price-section summary (2020)", "ACQUIRED_PRESERVED", ["HB-CRUDE-PRICE"]),
     comp("U.S. crude oil production module documentation", "NOT_FOUND_IN_SEARCHED_SOURCES", sources_searched=["HB-INDEX"])]),
 "International supply and demand model documentation": (
    ("PARTIALLY_ACQUIRED", "Text reads PARTIAL."), [],
    "Documentation of the international supply model and the GSTOM demand model.",
    [comp("International supply documentation", "ACQUIRED_PRESERVED", ["HB-INTL-SUPPLY"]),
     comp("GSTOM demand summary (HB-CRUDE-PRICE section 5.1)", "ACQUIRED_PRESERVED", ["HB-CRUDE-PRICE"]),
     comp("Full GSTOM documentation", "NOT_FOUND_IN_SEARCHED_SOURCES", sources_searched=["HB-INDEX", "HB-OVERVIEW"],
          note="HB-OVERVIEW says GSTOM documentation will be released separately.")]),
 "Regression equations and coefficients": (
    ("NOT_ACQUIRED", "Text reads NOT_OBTAINED."),
    [{"event_seq": 2, "kind": "RECLASSIFICATION", "at": T0, "recorded_at": REC, "status": "UNRESOLVED",
      "transition_evidence": ["HB-INDEX"], "work_order": WO, "classified_by": BY,
      "basis": "The original text says documents name the independent variables, which is partial content, but it does not record which documents. Until that is traced, whether the equations were partly obtained is UNRESOLVED. HB-INDEX is cited as the record of the documents retrieved, not as the location of the variables."}],
    "Regression equations (functional form and independent variables) and their coefficients.",
    [comp("Regression equations: functional form and independent variables", "UNRESOLVED",
          note="The original status says documents name the independent variables but does not say which documents. Not traced in this pass."),
     comp("Regression coefficients (GSTOM)", "NOT_FOUND_IN_SEARCHED_SOURCES", sources_searched="NOT_RECORDED")]),
 "Historical calibration periods": (
    ("NOT_FOUND_IN_SEARCHED_SOURCES", "Text reads NOT_OBTAINED: NOT_FOUND_IN_RETRIEVED_DOCUMENTS."), [],
    "Calibration periods of the forecast's estimated relationships.",
    [comp("Calibration periods", "NOT_FOUND_IN_SEARCHED_SOURCES", sources_searched="NOT_RECORDED",
          note="The original says 'retrieved documents' without listing them. Absence of disclosure is not evidence of absence.")]),
 "Externally supplied variables": (
    ("PARTIALLY_ACQUIRED", "Text reads PARTIAL."), [],
    "The externally supplied inputs: who supplies them and their values.",
    [comp("Names of external data providers", "ACQUIRED_PRESERVED", ["HB-CRUDE-PRICE", "STEO-2026-11-PDF"]),
     comp("Values of the externally supplied variables", "NOT_ACQUIRED")]),
 "Analyst adjustments": (
    ("PARTIALLY_ACQUIRED", "Text reads EXISTENCE_DOCUMENTED, VALUES_NOT_OBTAINED: one part obtained, one not."), [],
    "Whether analyst adjustments exist, and their values.",
    [comp("Documentation that add factors and analyst judgment are used", "ACQUIRED_PRESERVED", ["HB-OVERVIEW", "HB-INTL-SUPPLY"]),
     comp("Add-factor values and adjustment records", "NOT_ACQUIRED")]),
 "Geopolitical recovery assumptions": (
    ("ACQUIRED", "Text reads ACQUIRED as stated text."), [],
    "The assumptions as stated in the report (FA-001 to FA-004). The evidence for or against each assumption is tracked in the assumption registers, not here.",
    [comp("Stated text of the geopolitical recovery assumptions", "ACQUIRED_PRESERVED", ["STEO-2026-11-PDF"])]),
 "Transportation assumptions": (
    ("PARTIALLY_ACQUIRED", "Text reads PARTIAL."), [],
    "The transportation assumptions behind the forecast.",
    [comp("Qualitative statements (tanker availability, longer routes, bypass routes)", "ACQUIRED_PRESERVED", ["STEO-2026-11-PDF"]),
     comp("Quantitative transportation assumptions", "NOT_ACQUIRED")]),
 "Refinery throughput assumptions": (
    ("PARTIALLY_ACQUIRED", "Text reads PARTIAL."), [],
    "Refinery throughput assumptions, U.S. and international.",
    [comp("U.S. refinery throughput method", "ACQUIRED_PRESERVED", ["HB-REFINING", "STEO-2026-11-PDF"],
          note="STEO-2026-11-PDF is the 'Nov text p.10' of the original status; it was not in the original sources list."),
     comp("International refinery throughput method", "NOT_FOUND_IN_SEARCHED_SOURCES", sources_searched="NOT_RECORDED")]),
 "Inventory accounting methods": (
    ("PARTIALLY_ACQUIRED", "Text reads PARTIAL."), [],
    "How the balance accounts for inventories.",
    [comp("Balance identity and row labels", "ACQUIRED_PRESERVED", ["STEO-2026-11-XLSX"]),
     comp("Definition of 'Other inventory draws and balance' (U-024)", "NOT_FOUND_IN_SEARCHED_SOURCES", sources_searched="NOT_RECORDED")]),
 "Alternative scenarios and uncertainty estimates": (
    ("NOT_FOUND_IN_SEARCHED_SOURCES", "Text reads NOT_FOUND in the November 2026 report text."), [],
    "Alternative scenarios or uncertainty estimates for the world balance.",
    [comp("Alternative scenarios or uncertainty estimates for the world balance", "NOT_FOUND_IN_SEARCHED_SOURCES",
          sources_searched=["STEO-2026-11-PDF"],
          note="Searched terms: scenario, confidence, uncertain, probability, interval. The original sources list holds this searched source, not an acquired one.")]),
 "IEA forecast (§2, subsequent)": (
    ("NOT_ACQUIRED", "Text reads NOT_YET_ACQUIRED."),
    [{"event_seq": 2, "kind": "ACCESS", "at": T1, "recorded_at": REC, "status": "ACCESSED_NOT_PRESERVED",
      "transition_evidence": ["IEA-OMR-2026-11"], "work_order": "BAEA-003-A", "classified_by": BY,
      "basis": "Commit 9115cca declared IEA-OMR-2026-11 as a web source read on 2026-11-30 and not preserved. The checklist was not updated then; this event records that change."}],
    "The IEA November 2026 forecast: report text and forecast tables, preserved.",
    [comp("IEA Oil Market Report, November 2026, text read on the web", "ACCESSED_NOT_PRESERVED", ["IEA-OMR-2026-11"]),
     comp("Preserved copy of the IEA report and its forecast tables", "NOT_ACQUIRED")]),
 "OPEC forecast (§2, subsequent)": (
    ("NOT_ACQUIRED", "Text reads NOT_YET_ACQUIRED."),
    [{"event_seq": 2, "kind": "ACCESS", "at": T1, "recorded_at": REC, "status": "ACCESSED_NOT_PRESERVED",
      "transition_evidence": ["OPEC-MOMR-2026-11", "OPEC-MOMR-2026-11-COPY"], "work_order": "BAEA-003-A", "classified_by": BY,
      "basis": "Commit 9115cca declared the IEF summary (secondary) and a third-party copy of the report as web sources, read and not preserved."},
     {"event_seq": 3, "kind": "ACQUISITION", "at": T2, "recorded_at": "2026-11-30 (59238d5, BAEA-003-R2; structured in BAEA-003-R3)",
      "status": "PARTIALLY_ACQUIRED", "transition_evidence": ["OPEC-MOMR-2026-11-APPENDIX-XLSX"], "work_order": "BAEA-003-R2", "classified_by": BY,
      "basis": "The appendix workbook was preserved; the full report from OPEC returned HTTP 403. This is the change the R2 note status_note_2026-11-30_BAEA-003-R2 records. One preserved source does not make the item ACQUIRED."}],
    "The OPEC November 2026 forecast: full report and appendix tables, preserved from OPEC.",
    [comp("Appendix tables 11-1 to 11-5", "ACQUIRED_PRESERVED", ["OPEC-MOMR-2026-11-APPENDIX-XLSX"]),
     comp("Full Monthly Oil Market Report from OPEC", "INACCESSIBLE",
          access_attempt="https://momr.opec.org/pdf-download/ returned HTTP 403 on 2026-11-30."),
     comp("Report content via the IEF summary and a third-party copy", "ACCESSED_NOT_PRESERVED", ["OPEC-MOMR-2026-11", "OPEC-MOMR-2026-11-COPY"])]),
}


def structure(n, it):
    (c0, b0), later, scope, comps = PLAN[it["item"]]
    evs = [orig(c0, b0)] + [dict(e) for e in later]
    evs[0]["recorded_status_text"] = it["status"]
    last = evs[-1]
    return {"item_id": f"ACQ-{n:02d}",
            "status_events": evs,
            "effective_status": {"status": last["status"], "as_of": last["at"], "as_of_event_seq": last["event_seq"],
                                 "declared_in": REC, "note": "Effective at as_of. The original status above is kept as written."},
            "acquisition_scope": {"declared_scope": scope, "components": comps},
            "outstanding_requirements": [c["component"] for c in comps if c["status"] != "ACQUIRED_PRESERVED"]}


def migrate():
    mp = CS / "SOURCE_MANIFEST.json"
    m = json.loads(mp.read_text())
    items = m["acquisition_checklist_section_2"]
    # 2026-12-31 (BAEA-003-MOMR-DEC): dated additions after R3 (ACQ-17) are not in PLAN and are left
    # untouched. This migration governs exactly the 16 items of the R3 commit and numbers them 1-16.
    planned = [it for it in items if it["item"] in PLAN]
    if len(planned) != len(PLAN):
        raise SystemExit("checklist items differ from the migration plan; nothing written")
    # 2026-12-31 (BAEA-003-MOMR-DEC): an item extended by a later dated work order accepts that work
    # order's events appended after the R3 events, and its effective status, scope and requirements as
    # re-derived from them. What must stay byte-identical is what this migration wrote: original
    # status text (structure reads it), the item numbering and the R3 events themselves, in order.
    # The current-state validator and the later migration's own --check carry the rest.
    LATER_OK = {"BAEA-003-MOMR-DEC"}
    for n, it in enumerate(planned, 1):
        new = structure(n, it)
        later = [e for e in it.get("status_events", [])[len(new["status_events"]):]]
        tolerate = later and all(e.get("work_order") in LATER_OK for e in later)
        for k, v in new.items():
            if k in it and it[k] != v:
                if tolerate and (k == "status_events" and it[k][:len(v)] == v
                                 or k in ("effective_status", "acquisition_scope", "outstanding_requirements")):
                    continue
                raise SystemExit(f"{it['item']}: {k} already present with different content; nothing written")
            it[k] = v
    ver = {"register": "VERIFICATION_EVENT_REGISTER", "work_order": WO,
           "contract": "contracts/BAEA-003_VALIDATION_CONTRACT_v3.json verification_event_schema",
           "rule": "An evidence record may say INDEPENDENTLY_VERIFIED only by event_ref to an event here whose declared relationship to the implementation meets the contract's independence rule. Declarations are recorded as DECLARED_NOT_AUDITED.",
           "note": "2026-11-30 (BAEA-003-R3 R21, Perplexity Computer): no independent verification of any claim in this repository has been recorded, so there are no events. Checks run by Perplexity are CHECKED_BY_IMPLEMENTER and do not belong here as independent events.",
           "events": []}
    return {mp: json.dumps(m, indent=1, ensure_ascii=True) + "\n",
            REPO / "registers/VERIFICATION_EVENT_REGISTER.json": json.dumps(ver, indent=1, ensure_ascii=False) + "\n"}


def main():
    out = migrate()
    if "--check" in sys.argv:
        diff = [str(p.relative_to(REPO)) for p, t in out.items() if not p.exists() or p.read_text() != t]
        print("migration applied" if not diff else f"migration not applied to {diff}"); sys.exit(1 if diff else 0)
    for p, t in out.items():
        p.write_text(t)
    print("migrated", len(out), "files")


if __name__ == "__main__":
    main()
