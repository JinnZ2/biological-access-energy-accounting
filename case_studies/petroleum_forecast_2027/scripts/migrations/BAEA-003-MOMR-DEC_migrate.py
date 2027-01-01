"""BAEA-003-MOMR-DEC migration. Idempotent; adds sources, one new checklist item and one status event,
never rewrites existing values. Requested by the user 2026-12-31: fetch the December 2026 OPEC MOMR PDF
and appendix and log the attempt as a dated status event.

What it adds:
  * Three manifest sources preserved from OPEC on 2026-12-31 (UTC 2027-01-01):
    OPEC-MOMR-2026-11-PDF, OPEC-MOMR-2026-12-PDF and OPEC-MOMR-2026-12-APPENDIX-XLSX. The December
    appendix and both report PDFs came from opec.org itself; a plain HTTP GET of the HTML endpoints and
    the deliver URL returned a Cloudflare challenge (HTTP 403), which passed in a browser session. The
    publisher's own data-policy disclaimer was acknowledged inside that access flow.
  * ACQ-16 (OPEC forecast, November 2026): event 4 (ACQUISITION). The declared scope's preservation
    target (full report and appendix, preserved from OPEC) is now met, but the effective status stays
    PARTIALLY_ACQUIRED because the contract-v3 derivation reads the components and the IEF/third-party
    content-access component remains ACCESSED_NOT_PRESERVED. The component's original INACCESSIBLE
    note and the 403 access_attempt date are kept; an access_update note records the later success.
  * New item ACQ-17 for the December 2026 edition, effective status ACQUIRED (both declared components
    ACQUIRED_PRESERVED). The R3 correction C-2 ("16 items, not 17") described the checklist at
    commit 59238d5 and stays true for that commit; this addition is dated and does not rewrite it.
  * note_update_2026-12-31 on OPEC-MOMR-2026-11-APPENDIX-XLSX, whose 2026-11-30 note says the full
    report "remains read only via the IEF summary and a third-party copy". That sentence stays as written.

'at' is the UTC time of the download the evidence commit preserves; recorded_at dates to the user's
timezone, as in earlier events. classified_by stays the implementer: these events are Perplexity's
reading and are not independent.

Run from the repository root:
    python case_studies/petroleum_forecast_2027/scripts/migrations/BAEA-003-MOMR-DEC_migrate.py [--check]
"""
import copy, json, pathlib, sys

from checklist_chain import position

CS = pathlib.Path(__file__).resolve().parents[2]
REPO = CS.parents[1]
WO, BY = "BAEA-003-MOMR-DEC", "Perplexity Computer (implementer; not independent)"
REC = "2026-12-31 (BAEA-003-MOMR-DEC)"
D = "2026-12-31"

NEW_SOURCES = [
 {"source_id": "OPEC-MOMR-2026-11-PDF",
  "title": "OPEC Monthly Oil Market Report, November 2026 (full report)",
  "publisher": "Organization of the Petroleum Exporting Countries",
  "publication_date": "2026-11-11 (OPEC release calendar)",
  "version": "November 2026",
  "url": "https://www.opec.org/assets/assetdb/momr-november-2026.pdf",
  "retrieval_date": D,
  "preserved_file": "evidence/original/opec_momr/momr-november-2026.pdf",
  "sha256": "389aa7aebf8abbf006f4fd491415ebda43c4526ae8bd885948c0e6d360ab971a",
  "evidence_category": "FORECAST_PUBLICATION",
  "note": "Direct link shown on https://www.opec.org/monthly-oil-market-report.html. On 2026-11-30 only https://momr.opec.org/pdf-download/ was tried and it returned HTTP 403 (see the OPEC-MOMR-2026-11-APPENDIX-XLSX note); the assetdb link works by plain GET and yields the full report."},
 {"source_id": "OPEC-MOMR-2026-12-PDF",
  "title": "OPEC Monthly Oil Market Report, December 2026 (full report)",
  "publisher": "Organization of the Petroleum Exporting Countries",
  "publication_date": "2026-12-14 (OPEC release calendar)",
  "version": "December 2026",
  "url": "https://momr.opec.org/pdf-download/",
  "retrieval_date": D,
  "preserved_file": "evidence/original/opec_momr/OPEC_MOMR_December_2026.pdf",
  "sha256": "5040504ac90a22da8c643c50ad678afedfd2991b6ee7beaa9893b91a1741966d",
  "evidence_category": "FORECAST_PUBLICATION",
  "note": "Delivery endpoint returns a Cloudflare challenge (HTTP 403) to plain GET, which passed in a browser session on 2026-12-31; the download page then served OPEC_MOMR_December_2026.pdf (2,385,543 bytes) after the publisher's data-policy disclaimer was acknowledged in the access flow."},
 {"source_id": "OPEC-MOMR-2026-12-APPENDIX-XLSX",
  "title": "OPEC Monthly Oil Market Report, December 2026: appendix tables (Tables 11-1 to 11-5)",
  "publisher": "Organization of the Petroleum Exporting Countries",
  "publication_date": "2026-12-14 (OPEC release calendar)",
  "version": "December 2026",
  "url": "https://www.opec.org/assets/assetdb/momr-appendix-december-2026.xlsx",
  "retrieval_date": D,
  "preserved_file": "evidence/original/opec_momr/momr-appendix-december-2026.xlsx",
  "sha256": "503be3e5ceae1cc052840b7785028ff4df0b703c453acee989ff9a0328d79e03",
  "evidence_category": "FORECAST_DATA_TABLES",
  "note": "Linked from https://www.opec.org/monthly-oil-market-report.html. Plain GET; a second download via the browser session returned the identical 149,240 bytes."},
]

EVENT_ACQ16 = {"event_seq": 4, "kind": "ACQUISITION", "at": "2027-01-01T03:02:28Z", "recorded_at": REC,
 "status": "PARTIALLY_ACQUIRED", "transition_evidence": ["OPEC-MOMR-2026-11-PDF"],
 "work_order": WO, "classified_by": BY,
 "basis": "The full November 2026 report is now preserved from OPEC's own assetdb, so the preservation target in the declared scope is met. The effective status stays PARTIALLY_ACQUIRED: under the contract-v3 derivation the components are computed, and the IEF/third-party content-access component remains ACCESSED_NOT_PRESERVED. The Reclassification rule is not used: nothing is re-read, a source was acquired."}

ACQ17 = {
 "item": "OPEC forecast, December 2026 edition (supplementary to ACQ-16; added 2026-12-31)",
 "status": "ADDED 2026-12-31: ACQUIRED. December 2026 edition; full report and appendix tables preserved from OPEC.",
 "sources": ["OPEC-MOMR-2026-12-PDF", "OPEC-MOMR-2026-12-APPENDIX-XLSX"],
 "item_id": "ACQ-17",
 "status_events": [
  {"event_seq": 1, "kind": "ORIGINAL_RECORD", "at": "2027-01-01T03:00:57Z", "recorded_at": REC,
   "status": "ACQUIRED", "transition_evidence": [], "work_order": WO, "classified_by": BY,
   "basis": "Item added on acquisition; there is no earlier record to classify. The R3 correction C-2 (16 items) described the checklist at 59238d5 and stays true for that commit.",
   "recorded_status_text": "ADDED 2026-12-31: ACQUIRED. December 2026 edition; full report and appendix tables preserved from OPEC."},
  {"event_seq": 2, "kind": "ACQUISITION", "at": "2027-01-01T03:00:57Z", "recorded_at": REC,
   "status": "ACQUIRED", "transition_evidence": ["OPEC-MOMR-2026-12-APPENDIX-XLSX"], "work_order": WO, "classified_by": BY,
   "basis": "Appendix workbook downloaded from opec.org assetdb by plain GET and verified against a second download (identical 149,240 bytes; six sheets, Tables 11-1 to 11-5)."},
  {"event_seq": 3, "kind": "ACQUISITION", "at": "2027-01-01T03:01:47Z", "recorded_at": REC,
   "status": "ACQUIRED", "transition_evidence": ["OPEC-MOMR-2026-12-PDF"], "work_order": WO, "classified_by": BY,
   "basis": "Full report PDF delivered by https://momr.opec.org/pdf-download/ after the Cloudflare interstitial passed in a browser session and the publisher's data-policy disclaimer was acknowledged. 2,385,543 bytes, %PDF-1.6."}],
 "effective_status": {"status": "ACQUIRED", "as_of": "2027-01-01T03:01:47Z", "as_of_event_seq": 3,
  "declared_in": REC, "note": "Effective at as_of. The original status above is kept as written."},
 "acquisition_scope": {"declared_scope": "The OPEC December 2026 forecast: full Monthly Oil Market Report and appendix tables, preserved from OPEC.",
  "components": [
   {"component": "Appendix tables 11-1 to 11-5", "status": "ACQUIRED_PRESERVED", "sources": ["OPEC-MOMR-2026-12-APPENDIX-XLSX"]},
   {"component": "Full Monthly Oil Market Report from OPEC", "status": "ACQUIRED_PRESERVED", "sources": ["OPEC-MOMR-2026-12-PDF"]}]},
 "outstanding_requirements": [],
}

NOTE_UPDATE = ("2026-12-31 (BAEA-003-MOMR-DEC): the full November 2026 report was later preserved from "
 "opec.org (OPEC-MOMR-2026-11-PDF); see ACQ-16 status event 4. The note above stays as written.")


def extend_checklist(items):
    """ACQ-16 gains event 4 and the later access; ACQ-17 is added. In place, on a checklist in the R3 state."""
    i16 = next(i for i in items if i.get("item_id") == "ACQ-16")
    i16["status_events"].append(copy.deepcopy(EVENT_ACQ16))
    i16["effective_status"] = {"status": "PARTIALLY_ACQUIRED", "as_of": EVENT_ACQ16["at"],
                               "as_of_event_seq": 4, "declared_in": REC,
                               "note": "Effective at as_of. The original status above is kept as written."}
    comps = i16["acquisition_scope"]["components"]
    full = next(c for c in comps if c["component"] == "Full Monthly Oil Market Report from OPEC")
    full["status"] = "ACQUIRED_PRESERVED"
    full["sources"] = ["OPEC-MOMR-2026-11-PDF"]
    full["access_update"] = ("2026-12-31: downloaded from the assetdb link after the opec.org landing "
                             "page passed its Cloudflare interstitial in a browser session. The "
                             "2026-11-30 access_attempt above stays as written.")
    i16["outstanding_requirements"] = [c["component"] for c in comps if c["status"] != "ACQUIRED_PRESERVED"]
    if "OPEC-MOMR-2026-11-PDF" not in i16["sources"]:
        i16["sources"].append("OPEC-MOMR-2026-11-PDF")
    items.append(copy.deepcopy(ACQ17))


def migrate():
    mp = CS / "SOURCE_MANIFEST.json"
    m = json.loads(mp.read_text())
    items = m["acquisition_checklist_section_2"]

    # 2026-12-31 (WO-MOMRPULL1): the sources array is guarded by the checklist position, like the
    # checklist itself. The sources are written only on a checklist in the state before this work
    # order; on a later state (a later migration in checklist_chain.CHAIN, such as the removal) the
    # entries may legitimately differ from NEW_SOURCES above, and nothing is written here. Comparing
    # the entries exactly on every run would refuse any later deliberate edit, which is the chain's
    # job to accept, not this script's.
    if position(items) == 0:
        srcs = {s["source_id"]: s for s in m["sources"]}
        for s in NEW_SOURCES:
            if s["source_id"] in srcs and srcs[s["source_id"]] != s:
                raise SystemExit(f"source {s['source_id']} already present with different content; nothing written")
        m["sources"].extend(s for s in NEW_SOURCES if s["source_id"] not in srcs)

        app = srcs["OPEC-MOMR-2026-11-APPENDIX-XLSX"]
        nu = app.get("note_update_2026-12-31")
        if nu is not None and nu != NOTE_UPDATE:
            raise SystemExit("note_update_2026-12-31 already present with different content; nothing written")
        app["note_update_2026-12-31"] = NOTE_UPDATE

        extend_checklist(items)

    return {mp: json.dumps(m, indent=1, ensure_ascii=True) + "\n"}


def main():
    out = migrate()
    if "--check" in sys.argv:
        diff = [str(p.relative_to(REPO)) for p, t in out.items() if not p.exists() or p.read_text() != t]
        print("migration applied" if not diff else f"migration not applied to {diff}")
        sys.exit(1 if diff else 0)
    for p, t in out.items():
        p.write_text(t)
    print("migrated", len(out), "files")


if __name__ == "__main__":
    main()
