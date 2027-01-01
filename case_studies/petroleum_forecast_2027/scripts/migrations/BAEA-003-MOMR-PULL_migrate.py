"""BAEA-003-MOMR-PULL migration (WO-MOMRPULL1). Idempotent; removes the four held OPEC MOMR files and
moves every record that says they are held, in the same change. Ordered by the owner 2026-12-31 (yes
given twice); the reading that precedes it is in READING_NOTES.md (GRANT governs the extracted
figures, the reservation governs the documents).

What it does:
  * Deletes the four files in evidence/original/opec_momr/ and their rows in evidence/original/SHA256SUMS.
    The checksums stay recorded in the manifest entries' sha256; the files stay readable in the git
    history (the November appendix since 59238d5, the other three since 8bb9c12). No history is rewritten.
  * The four manifest entries lose preserved_file and gain note_update_2026-12-31_WO-MOMRPULL1
    ("was held, is no longer"). source_id, title, url, publisher, publication_date and sha256 stay, so
    the citations of the extracted figures keep their target.
  * Four web sources are declared in CONDITION_CHANGE_REGISTER.json web_sources, at OPEC's own delivery
    URLs, preserved_copy false: OPEC-MOMR-2026-11-APPENDIX-SITE, OPEC-MOMR-2026-11-PDF-SITE,
    OPEC-MOMR-2026-12-PDF-SITE, OPEC-MOMR-2026-12-APPENDIX-SITE. ACCESSED_NOT_PRESERVED components must
    cite web sources (contract v3 R22) and a source id may not be declared in a manifest and as a web
    source at once (R04), so the component and item sources move from the manifest ids to these.
  * ACQ-16 gains status event 5 and ACQ-17 gains event 4, both ACCESS with status ACCESSED_NOT_PRESERVED.
    Contract v3 has no removal event kind; an ACCESS event is the closest true statement (the documents
    are reachable at OPEC's delivery URLs and no longer held here). RECLASSIFICATION is not used: nothing
    is re-read and no reading is corrected. The preservation components of both items become
    ACCESSED_NOT_PRESERVED; outstanding_requirements and effective_status follow the derivation. The
    declared scope text is not rewritten.
  * PU-003 and TP-009 evidence: accessibility PRESERVED_ORIGINAL -> ACCESSIBLE_AT_RETRIEVAL, source_ref
    to the November appendix web source, locator to OPEC's delivery URL with the cell reads kept, and
    the words that the OPEC Secretariat is the copyright holder. The figures stay, values unchanged.
  * Dated revision notes in the three registers touched.

Run from the repository root:
    python case_studies/petroleum_forecast_2027/scripts/migrations/BAEA-003-MOMR-PULL_migrate.py [--check]
"""
import copy, json, pathlib, sys

from checklist_chain import position

CS = pathlib.Path(__file__).resolve().parents[2]
REPO = CS.parents[1]
WO, BY = "WO-MOMRPULL1", "Perplexity Computer (implementer; not independent)"
REC, D, T = "2026-12-31 (WO-MOMRPULL1)", "2026-12-31", "2027-01-01T04:00:00Z"
NOTE_KEY = "note_update_2026-12-31_WO-MOMRPULL1"

# The four held files: manifest id -> (web source id at OPEC's delivery URL, held since, first held in).
FILES = {
 "OPEC-MOMR-2026-11-APPENDIX-XLSX": ("OPEC-MOMR-2026-11-APPENDIX-SITE", "2026-11-30 (59238d5)", "momr-appendix-november-2026.xlsx"),
 "OPEC-MOMR-2026-11-PDF": ("OPEC-MOMR-2026-11-PDF-SITE", "2026-12-31 (8bb9c12)", "momr-november-2026.pdf"),
 "OPEC-MOMR-2026-12-PDF": ("OPEC-MOMR-2026-12-PDF-SITE", "2026-12-31 (8bb9c12)", "OPEC_MOMR_December_2026.pdf"),
 "OPEC-MOMR-2026-12-APPENDIX-XLSX": ("OPEC-MOMR-2026-12-APPENDIX-SITE", "2026-12-31 (8bb9c12)", "momr-appendix-december-2026.xlsx"),
}

S11A, S11P = "OPEC-MOMR-2026-11-APPENDIX-SITE", "OPEC-MOMR-2026-11-PDF-SITE"
S12P, S12A = "OPEC-MOMR-2026-12-PDF-SITE", "OPEC-MOMR-2026-12-APPENDIX-SITE"

REMOVE_WHY = ("The four OPEC files held in evidence/original/opec_momr/ were removed by the owner's "
              "decision of 2026-12-31, pending OPEC's answer to a permissions request sent the same day "
              "through the General Inquiries form on opec.org, the only channel the site offers (it "
              "prints no email address and no permissions department). The extracted figures stay, each "
              "with its citation and with the OPEC Secretariat named as the copyright holder.")

WEB_SOURCES = [
 {"source_id": S11A,
  "title": "OPEC Monthly Oil Market Report, November 2026: appendix tables (Tables 11-1 to 11-5), at OPEC's delivery URL",
  "url": "https://www.opec.org/assets/assetdb/momr-appendix-november-2026.xlsx",
  "retrieval_date": "2026-11-30",
  "preserved_copy": False,
  "note": "The workbook this URL served was preserved as evidence/original/opec_momr/momr-appendix-november-2026.xlsx from 2026-11-30 (59238d5) and removed on 2026-12-31 (WO-MOMRPULL1) pending OPEC's answer to a permissions request sent through the General Inquiries form on opec.org, the only channel the site offers. The URL was not re-fetched on removal. The sha256 of the file as held is recorded in manifest entry OPEC-MOMR-2026-11-APPENDIX-XLSX, and the file stays readable in the git history. The OPEC Secretariat is the copyright holder.",
  "preservation": "UNPRESERVED_WEB",
  "reporting_level": "PRIMARY",
  "content_class": "PUBLISHED_ESTIMATES_AND_FORECASTS",
  "independent_verification": "NOT_INDEPENDENTLY_VERIFIED"},
 {"source_id": S11P,
  "title": "OPEC Monthly Oil Market Report, November 2026 (full report), at OPEC's delivery URL",
  "url": "https://www.opec.org/assets/assetdb/momr-november-2026.pdf",
  "retrieval_date": "2026-12-31",
  "preserved_copy": False,
  "note": "The PDF this URL served was preserved as evidence/original/opec_momr/momr-november-2026.pdf on 2026-12-31 (8bb9c12) and removed the same day (WO-MOMRPULL1) pending OPEC's answer to a permissions request sent through the General Inquiries form on opec.org, the only channel the site offers. The URL was not re-fetched on removal. The sha256 of the file as held is recorded in manifest entry OPEC-MOMR-2026-11-PDF, and the file stays readable in the git history. The OPEC Secretariat is the copyright holder.",
  "preservation": "UNPRESERVED_WEB",
  "reporting_level": "PRIMARY",
  "content_class": "PUBLISHED_ESTIMATES_AND_FORECASTS",
  "independent_verification": "NOT_INDEPENDENTLY_VERIFIED"},
 {"source_id": S12P,
  "title": "OPEC Monthly Oil Market Report, December 2026 (full report), at OPEC's download page",
  "url": "https://momr.opec.org/pdf-download/",
  "retrieval_date": "2026-12-31",
  "preserved_copy": False,
  "note": "The PDF this page delivered was preserved as evidence/original/opec_momr/OPEC_MOMR_December_2026.pdf on 2026-12-31 (8bb9c12) and removed the same day (WO-MOMRPULL1) pending OPEC's answer to a permissions request sent through the General Inquiries form on opec.org, the only channel the site offers. The page was not re-fetched on removal. The sha256 of the file as held is recorded in manifest entry OPEC-MOMR-2026-12-PDF, and the file stays readable in the git history. The OPEC Secretariat is the copyright holder.",
  "preservation": "UNPRESERVED_WEB",
  "reporting_level": "PRIMARY",
  "content_class": "PUBLISHED_ESTIMATES_AND_FORECASTS",
  "independent_verification": "NOT_INDEPENDENTLY_VERIFIED"},
 {"source_id": S12A,
  "title": "OPEC Monthly Oil Market Report, December 2026: appendix tables (Tables 11-1 to 11-5), at OPEC's delivery URL",
  "url": "https://www.opec.org/assets/assetdb/momr-appendix-december-2026.xlsx",
  "retrieval_date": "2026-12-31",
  "preserved_copy": False,
  "note": "The workbook this URL served was preserved as evidence/original/opec_momr/momr-appendix-december-2026.xlsx on 2026-12-31 (8bb9c12) and removed the same day (WO-MOMRPULL1) pending OPEC's answer to a permissions request sent through the General Inquiries form on opec.org, the only channel the site offers. The URL was not re-fetched on removal. The sha256 of the file as held is recorded in manifest entry OPEC-MOMR-2026-12-APPENDIX-XLSX, and the file stays readable in the git history. The OPEC Secretariat is the copyright holder.",
  "preservation": "UNPRESERVED_WEB",
  "reporting_level": "PRIMARY",
  "content_class": "PUBLISHED_ESTIMATES_AND_FORECASTS",
  "independent_verification": "NOT_INDEPENDENTLY_VERIFIED"},
]

EVENT_16 = {"event_seq": 5, "kind": "ACCESS", "at": T, "recorded_at": REC, "status": "ACCESSED_NOT_PRESERVED",
            "transition_evidence": [S11A, S11P], "work_order": WO, "classified_by": BY,
            "basis": REMOVE_WHY + " Under the contract-v3 derivation the preservation components become "
            "ACCESSED_NOT_PRESERVED: the documents remain reachable at OPEC's own delivery URLs and are no "
            "longer held here. An ACCESS event records this because contract v3 has no removal event kind; "
            "RECLASSIFICATION is not used, since nothing is re-read and no reading is corrected."}

EVENT_17 = {"event_seq": 4, "kind": "ACCESS", "at": T, "recorded_at": REC, "status": "ACCESSED_NOT_PRESERVED",
            "transition_evidence": [S12P, S12A], "work_order": WO, "classified_by": BY,
            "basis": REMOVE_WHY + " The item's files are gone with ACQ-16's, so its status moves and not "
            "only its scope, under the same derivation."}


def removal_update(held_id, since):
    return (f"Was preserved as {held_id} from {since}; removed 2026-12-31 (WO-MOMRPULL1) pending OPEC's "
            f"answer to a permissions request. The OPEC Secretariat is the copyright holder.")


def move_component(comp, site, held_id, since):
    comp["status"] = "ACCESSED_NOT_PRESERVED"
    comp["sources"] = [site]
    comp["removal_update_2026-12-31"] = removal_update(held_id, since)


def note_update(held_id, site, since, name):
    return (f"{D} ({WO}): preserved_file was held from {since} as {name} and was removed on {D}, pending "
            f"OPEC's answer to a permissions request sent through the General Inquiries form on opec.org, "
            f"the only channel the site offers (it prints no email address and no permissions department). "
            f"The sha256 above is the file as held and stays as the record; the file stays readable in the "
            f"git history. The extracted figures stay in the registers, with the OPEC Secretariat named as "
            f"the copyright holder. The web source {site} records the delivery URL.")


def extend_checklist(items):
    """ACQ-16 gains event 5 and ACQ-17 event 4, both ACCESS; the preservation components of both items
    become ACCESSED_NOT_PRESERVED at the web sources. In place, on a checklist in the MOMR-DEC state."""
    i16 = next(i for i in items if i.get("item_id") == "ACQ-16")
    i17 = next(i for i in items if i.get("item_id") == "ACQ-17")
    i16["status_events"].append(copy.deepcopy(EVENT_16))
    i16["effective_status"] = {"status": "ACCESSED_NOT_PRESERVED", "as_of": T, "as_of_event_seq": 5,
                               "declared_in": REC, "note": "Effective at as_of. The original status above is kept as written."}
    for name, site, held_id, since in (
            ("Appendix tables 11-1 to 11-5", S11A, "OPEC-MOMR-2026-11-APPENDIX-XLSX", "2026-11-30 (59238d5)"),
            ("Full Monthly Oil Market Report from OPEC", S11P, "OPEC-MOMR-2026-11-PDF", "2026-12-31 (8bb9c12)")):
        move_component(next(c for c in i16["acquisition_scope"]["components"] if c["component"] == name), site, held_id, since)
    i16["outstanding_requirements"] = [c["component"] for c in i16["acquisition_scope"]["components"] if c["status"] != "ACQUIRED_PRESERVED"]
    i16["sources"] = [S11A, S11P]
    i17["status_events"].append(copy.deepcopy(EVENT_17))
    i17["effective_status"] = {"status": "ACCESSED_NOT_PRESERVED", "as_of": T, "as_of_event_seq": 4,
                               "declared_in": REC, "note": "Effective at as_of. The original status above is kept as written."}
    for name, site, held_id in (
            ("Appendix tables 11-1 to 11-5", S12A, "OPEC-MOMR-2026-12-APPENDIX-XLSX"),
            ("Full Monthly Oil Market Report from OPEC", S12P, "OPEC-MOMR-2026-12-PDF")):
        move_component(next(c for c in i17["acquisition_scope"]["components"] if c["component"] == name), site, held_id, "2026-12-31 (8bb9c12)")
    i17["outstanding_requirements"] = [c["component"] for c in i17["acquisition_scope"]["components"] if c["status"] != "ACQUIRED_PRESERVED"]
    i17["sources"] = [S12P, S12A]


def ev_new(claim):
    return {"source_ref": S11A, "accessibility": "ACCESSIBLE_AT_RETRIEVAL",
            "locator": ("https://www.opec.org/assets/assetdb/momr-appendix-november-2026.xlsx, sheet 'Table 11 - 1', "
                        "row '(a) Total world demand', columns 2026 and 2027; row 'Y-o-y change', column 2027. Held at "
                        "evidence/original/opec_momr/momr-appendix-november-2026.xlsx from 2026-11-30 (59238d5) to "
                        "2026-12-31; removed by WO-MOMRPULL1 pending OPEC's answer to a permissions request sent "
                        "2026-12-31 through the General Inquiries form, the only channel opec.org offers."),
            "supported_claim": claim, "applicable_boundary": "World, annual average, OPEC definitions",
            "correspondence": "SUPPORTS",
            "note": ("Cells read 105.7206560093503 (2026), 108.27554177043297 (2027), 2.554885761082673 (2027 "
                     "y-o-y); the register values are these rounded to two decimals. The OPEC Secretariat is "
                     "the copyright holder of the report and these appendix tables."),
            "verification": {"status": "CHECKED_BY_IMPLEMENTER", "verified_by": "Perplexity Computer",
                             "date": "2026-11-30",
                             "method": "openpyxl read (data_only) of the workbook while it was held; not independent"}}


def move_evidence(x, rid, claim):
    ev = x.get("evidence") or []
    for e in ev:
        if e.get("source_ref") == S11A:
            if e != ev_new(claim):
                raise SystemExit(f"{rid} evidence already moved with different content; nothing written")
            return
    old = [e for e in ev if e.get("source_ref") == "OPEC-MOMR-2026-11-APPENDIX-XLSX"]
    if len(old) != 1:
        raise SystemExit(f"{rid} evidence does not cite the November appendix exactly once; nothing written")
    ev[ev.index(old[0])] = ev_new(claim)


def revision_note(d, text):
    rn = d.setdefault("revision_notes", [])
    if any(WO in (n if isinstance(n, str) else n.get("work_order", "")) for n in rn):
        return
    if rn and isinstance(rn[-1], dict):
        rn.append({"date": D, "work_order": WO, "author": "Perplexity Computer", "note": text})
    else:
        rn.append(f"{D} ({WO}, Perplexity Computer): {text}")


def migrate():
    out = {}
    mp = CS / "SOURCE_MANIFEST.json"
    m = json.loads(mp.read_text())

    # Manifest source entries: drop preserved_file, add the dated note. Refuses an unexpected shape.
    for s in m["sources"]:
        sid = s.get("source_id")
        if sid not in FILES:
            continue
        site, since, name = FILES[sid]
        if NOTE_KEY in s:
            if s[NOTE_KEY] != note_update(sid, site, since, name) or s.get("preserved_file"):
                raise SystemExit(f"source {sid} carries a different {NOTE_KEY}; nothing written")
            continue
        if "preserved_file" not in s:
            raise SystemExit(f"source {sid} neither holds preserved_file nor the removal note; nothing written")
        del s["preserved_file"]
        s[NOTE_KEY] = note_update(sid, site, since, name)

    # Checklist: only a checklist in the MOMR-DEC state (or a later state named in checklist_chain.CHAIN)
    # is written. Anything else stops with the differences.
    items = m["acquisition_checklist_section_2"]
    if position(items) == 1:
        extend_checklist(items)
    out[mp] = json.dumps(m, indent=1, ensure_ascii=True) + "\n"

    # Registers: PU-003 and TP-009 evidence move; four web sources are declared.
    pu = json.loads((CS / "registers/PETROLEUM_UTILIZATION_REGISTER.json").read_text())
    tp = json.loads((CS / "registers/TEMPORAL_PROVENANCE_REGISTER.json").read_text())
    cc = json.loads((CS / "registers/CONDITION_CHANGE_REGISTER.json").read_text())
    for x in pu["utilization"]:
        if x.get("utilization_id") == "PU-003":
            move_evidence(x, "PU-003", "World demand 2026 105.72 and 2027 108.28 million b/d; 2027 change +2.55")
    for x in tp["measurements"]:
        if x.get("measurement_id") == "TP-009":
            move_evidence(x, "TP-009", "World 2027 demand 108.28 million b/d, +2.55")
    for w in WEB_SOURCES:
        present = [x for x in cc["web_sources"] if x.get("source_id") == w["source_id"]]
        if present:
            if present[0] != w:
                raise SystemExit(f"web source {w['source_id']} already declared with different content; nothing written")
        else:
            cc["web_sources"].append(copy.deepcopy(w))
    revision_note(pu, "PU-003's evidence record moves with the removal of the held OPEC workbook (WO-MOMRPULL1): "
                      "accessibility ACCESSIBLE_AT_RETRIEVAL at OPEC's delivery URL, the preserved copy removed "
                      "pending OPEC's answer to a permissions request. Figures unchanged; the OPEC Secretariat is "
                      "the copyright holder.")
    revision_note(tp, "TP-009's evidence record moves with the removal of the held OPEC workbook (WO-MOMRPULL1): "
                      "accessibility ACCESSIBLE_AT_RETRIEVAL at OPEC's delivery URL, the preserved copy removed "
                      "pending OPEC's answer to a permissions request. Values unchanged; the OPEC Secretariat is "
                      "the copyright holder.")
    revision_note(cc, "Four web sources declared at OPEC's own MOMR delivery URLs (WO-MOMRPULL1), recording where "
                      "the removed held copies remain reachable. preserved_copy false; the OPEC Secretariat is the "
                      "copyright holder.")
    out[CS / "registers/PETROLEUM_UTILIZATION_REGISTER.json"] = json.dumps(pu, indent=1, ensure_ascii=False) + "\n"
    out[CS / "registers/TEMPORAL_PROVENANCE_REGISTER.json"] = json.dumps(tp, indent=1, ensure_ascii=False) + "\n"
    out[CS / "registers/CONDITION_CHANGE_REGISTER.json"] = json.dumps(cc, indent=1, ensure_ascii=False) + "\n"

    # Checksum rows: the four OPEC rows leave with the files.
    sums = CS / "evidence/original/SHA256SUMS"
    gone = tuple("opec_momr/" + v[2] for v in FILES.values())
    rows = [l for l in sums.read_text().splitlines() if not (l.split(None, 1)[1:2] and l.split(None, 1)[1].strip() in gone)]
    out[sums] = "\n".join(rows) + "\n"
    return out, [CS / "evidence/original/opec_momr" / v[2] for v in FILES.values()]


def main():
    out, files = migrate()
    if "--check" in sys.argv:
        diff = [str(p.relative_to(REPO)) for p, t in out.items() if not p.exists() or p.read_text() != t]
        diff += [str(p.relative_to(REPO)) for p in files if p.exists()]
        print("migration applied" if not diff else f"migration not applied to {diff}"); sys.exit(1 if diff else 0)
    for p, t in out.items():
        p.write_text(t)
    for p in files:
        p.unlink(missing_ok=True)
    d = p.parent
    if d.exists() and not any(d.iterdir()):
        d.rmdir()
    print("migrated", len(out), "files, removed", len(files))


if __name__ == "__main__":
    main()
