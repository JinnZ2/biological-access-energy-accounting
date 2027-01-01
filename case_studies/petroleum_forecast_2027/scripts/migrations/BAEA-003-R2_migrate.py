"""BAEA-003-R2 register migration (R15, R16, R11). Idempotent; adds fields, never rewrites existing values.

What it adds:
  * joint_correspondence (R15) to every SPATIOTEMPORAL_CAPABILITY and SERVICE_COMPLETION record, all
    components UNRESOLVED with no operation and no evidence: nothing in the registers establishes them.
  * capacity_status_verification (R16) to every SPATIOTEMPORAL_CAPABILITY and INDUSTRIAL_INTERRUPTION
    record: NOT_INDEPENDENTLY_VERIFIED. No capacity status in these registers has been independently verified.
  * capacity_status_evidence (R16) to the six records whose capacity status is OPERATIONAL or
    PARTIALLY_OPERATIONAL, one evidence record per cited source. Correspondence is UNRESOLVED unless a
    locator was read (EnterpriseAM passages); none is independently verified.
  * evidence records for PU-003 and TP-009 from the preserved OPEC appendix workbook (R11).
  * corresponds_to between the two EnterpriseAM declarations (R11), without merging them.
  * dated revision notes.
Run from the repository root:  python case_studies/petroleum_forecast_2027/scripts/migrations/BAEA-003-R2_migrate.py [--check]
"""
import hashlib, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
REG = ROOT / "registers"
DATE, WO, AUTHOR = "2026-11-30", "BAEA-003-R2", "Perplexity Computer"
OPEC_FILE = "evidence/original/opec_momr/momr-appendix-november-2026.xlsx"


def ver(status="NOT_INDEPENDENTLY_VERIFIED", by="NONE", method="NONE", date="NONE"):
    return {"status": status, "verified_by": by, "date": date, "method": method}


def jc_block():
    comp = lambda: {"status": "UNRESOLVED", "operation": None, "evidence": []}
    return {"boundary_correspondence": comp(), "operating_condition_compatibility": comp(),
            "temporal_overlap": comp(), "joint_functional_compatibility": comp(),
            "note": f"{DATE} ({WO} R15, {AUTHOR}): no correspondence operation or evidence is recorded. Boundary labels on this record are not read as establishing or refuting correspondence."}


EAM_LOCATOR = ("Passage on Asyad Drydock, Duqm (Oman): 119 repair and maintenance projects completed January-August 2026 "
               "and 10 simultaneous dockings; passage citing E.A. Gibson (Richard Matthews): at least 47 VLCCs damaged since 2026-02-28")
CAP_EVIDENCE = {
    "ST-003": {"ENTERPRISEAM-2026-11-25": ("ACCESSIBLE_AT_RETRIEVAL", EAM_LOCATOR, "PARTIALLY_SUPPORTS",
                                            "One yard outside the Gulf was operating and taking repair work in January-August 2026; this does not show the capability of the aggregate boundary."),
               "UNCTAD-RMT-2025": ("ACCESSIBLE_AT_RETRIEVAL", "NOT_RECORDED", "UNRESOLVED", "No passage on ship-repair capacity was located (record uncertainty field).")},
    "II-014": {"EAM-2026-11-25": ("ACCESSIBLE_AT_RETRIEVAL", "Issue page 'Idle hands' (2026-11-25), article 'The Gulf's nearest big repair docks sit in the waters where tankers are being hit'; " + EAM_LOCATOR, "PARTIALLY_SUPPORTS",
                                   "One yard outside the Gulf was operating and taking repair work in January-August 2026; this does not show the capability of the aggregate boundary.")},
}


def cap_records(x, cap):
    out = []
    for sid in x.get("source_references", []):
        acc, loc, corr, note = CAP_EVIDENCE.get(x.get("record_id") or x.get("capability_id"), {}).get(
            sid, ("ACCESSIBLE_AT_RETRIEVAL", "NOT_RECORDED", "UNRESOLVED", "Source read at retrieval; the passage carrying the status was not recorded."))
        out.append({"source_ref": sid, "accessibility": acc, "locator": loc,
                    "supported_claim": f"capacity_status {cap}", "applicable_boundary": x.get("aggregate_geographic_boundary", "NOT_RECORDED"),
                    "correspondence": corr, "note": note,
                    "verification": ver("CHECKED_BY_IMPLEMENTER", AUTHOR, "Read of the fetched page text on the retrieval date; not independent", DATE) if corr != "UNRESOLVED" else ver()})
    return out


def opec_record(claim):
    return {"source_ref": "OPEC-MOMR-2026-11-APPENDIX-XLSX", "accessibility": "PRESERVED_ORIGINAL",
            "locator": f"{OPEC_FILE}, sheet 'Table 11 - 1', row '(a) Total world demand', columns 2026 and 2027; row 'Y-o-y change', column 2027",
            "supported_claim": claim, "applicable_boundary": "World, annual average, OPEC definitions",
            "correspondence": "SUPPORTS",
            "note": "Cells read 105.7206560093503 (2026), 108.27554177043297 (2027), 2.554885761082673 (2027 y-o-y); the register values are these rounded to two decimals.",
            "verification": ver("CHECKED_BY_IMPLEMENTER", AUTHOR, "openpyxl read (data_only) of the preserved workbook; not independent", DATE)}


def note_for(d, text):
    rn = d.setdefault("revision_notes", [])
    if any(WO in (n if isinstance(n, str) else n.get("work_order", "")) for n in rn):
        return
    if rn and isinstance(rn[-1], dict):
        rn.append({"date": DATE, "work_order": WO, "author": AUTHOR, "note": text})
    else:
        rn.append(f"{DATE} ({WO}, {AUTHOR}): {text}")


def migrate():
    files = {}
    def get(n):
        if n not in files:
            files[n] = json.loads((REG / n).read_text())
        return files[n]

    st, sc, ii = get("SPATIOTEMPORAL_CAPABILITY_REGISTER.json"), get("SERVICE_COMPLETION_REGISTER.json"), get("INDUSTRIAL_INTERRUPTION_REGISTER.json")
    for x in st["records"] + sc["records"]:
        x.setdefault("joint_correspondence", jc_block())
    for reg, capk in ((st, "operating_status"), (ii, "capacity_status")):
        for x in reg["records"]:
            x.setdefault("capacity_status_verification", "NOT_INDEPENDENTLY_VERIFIED")
            cap = x.get(capk)
            if cap in ("OPERATIONAL", "PARTIALLY_OPERATIONAL"):
                x.setdefault("capacity_status_evidence", cap_records(x, cap))
    note_for(st, "Added joint_correspondence (R15; all UNRESOLVED), capacity_status_verification (R16; NOT_INDEPENDENTLY_VERIFIED) and capacity_status_evidence for ST-003 (R16). No existing value was changed.")
    note_for(sc, "Added joint_correspondence to SC-001 (R15; all UNRESOLVED). Boundary labels are no longer compared to decide compatibility.")
    note_for(ii, "Added capacity_status_verification (R16; NOT_INDEPENDENTLY_VERIFIED) to every record and capacity_status_evidence to II-001, II-002, II-005, II-007 and II-014. The capacity statuses remain as reported by the cited sources.")
    for w in ii["web_sources"]:
        if w["source_id"] == "EAM-2026-11-25":
            w.setdefault("corresponds_to", {"source_ref": "ENTERPRISEAM-2026-11-25", "declared_in": "SPATIOTEMPORAL_CAPABILITY_REGISTER.json",
                                            "relationship": "ISSUE_PAGE_CONTAINS_ARTICLE",
                                            "evidence": "Both URLs were read on 2026-11-30 and carry the same passages (47 VLCCs, E.A. Gibson; Asyad Duqm 119 projects). The issue page also carries other articles.",
                                            "basis": f"{DATE} {WO} R11, {AUTHOR}; not independently verified"})
    for w in st["web_sources"]:
        if w["source_id"] == "ENTERPRISEAM-2026-11-25":
            w.setdefault("corresponds_to", {"source_ref": "EAM-2026-11-25", "declared_in": "INDUSTRIAL_INTERRUPTION_REGISTER.json",
                                            "relationship": "ARTICLE_CONTAINED_IN_ISSUE_PAGE",
                                            "evidence": "Article URL; metadata published 2026-11-24, page dated 2026-11-25. Same passages as the issue page.",
                                            "basis": f"{DATE} {WO} R11, {AUTHOR}; not independently verified"})
    pu = get("PETROLEUM_UTILIZATION_REGISTER.json")
    for x in pu["utilization"]:
        if x["utilization_id"] == "PU-003":
            x.setdefault("evidence", [opec_record("World demand 2026 105.72 and 2027 108.28 million b/d; 2027 change +2.55")])
            x.setdefault("allocation_basis_note_2026-11-30_R2", "The OPEC appendix workbook (Tables 11-1 to 11-5) is now preserved. It holds the regional demand balance but no sector, product or allocation table, so allocation_basis stays UNKNOWN. The full MOMR PDF was not obtained from OPEC (the download link returned HTTP 403).")
    note_for(pu, "PU-003 gains an evidence record from the preserved OPEC appendix workbook (R11). Values unchanged.")
    tp = get("TEMPORAL_PROVENANCE_REGISTER.json")
    for x in tp["measurements"]:
        if x["measurement_id"] == "TP-009":
            x.setdefault("evidence", [opec_record("World 2027 demand 108.28 million b/d, +2.55")])
    note_for(tp, "TP-009 gains an evidence record from the preserved OPEC appendix workbook (R11). source_reference is unchanged.")
    for n, t in (("RECOVERY_CONDITION_REGISTER.json", "RC-001, RC-002 and RC-003 give an FA record id as source_reference. The value is kept; contract v2 permits this indirection here only and checks that the FA record has a resolvable source (R17)."),
                 ("ASSUMPTION_REVALIDATION_REGISTER.json", "AR-002, AR-006 and AR-007 reference RC and CD records in assumption_reference. Contract v1 typed the field FA only but never checked comma-joined values; v2 checks them and permits FA, RC and CD, pending review (R17).")):
        note_for(get(n), t)
    return files


def manifest():
    mp = ROOT / "SOURCE_MANIFEST.json"
    m = json.loads(mp.read_text())
    # 2026-12-31 (WO-MOMRPULL1): the workbook checksum is computed only when a write needs it. The
    # file was removed from evidence/original/opec_momr on 2026-12-31 pending OPEC's answer to a
    # permissions request, so reading it unconditionally stops with FileNotFoundError on the current
    # tree. The manifest entry keeps its sha256 as the record of the file as held.
    sha = None

    def held_sha():
        nonlocal sha
        if sha is None:
            sha = hashlib.sha256((ROOT / OPEC_FILE).read_bytes()).hexdigest()
        return sha

    app = next((s for s in m["sources"] if s["source_id"] == "OPEC-MOMR-2026-11-APPENDIX-XLSX"), None)
    # 2026-12-31 (WO-MOMRPULL1): the source entry, the item-sources append and the sums line are
    # written only while the manifest entry claims the file is preserved (the entry is absent, or
    # still carries preserved_file). After the removal migration dropped preserved_file, re-adding
    # them would call a removed file held.
    held = app is None or bool(app.get("preserved_file"))
    if app is None:
        m["sources"].append({"source_id": "OPEC-MOMR-2026-11-APPENDIX-XLSX", "title": "OPEC Monthly Oil Market Report, November 2026: appendix tables (Tables 11-1 to 11-5)",
                             "publisher": "Organization of the Petroleum Exporting Countries", "publication_date": "2026-11-11 (OPEC release calendar)",
                             "version": "November 2026", "url": "https://www.opec.org/assets/assetdb/momr-appendix-november-2026.xlsx",
                             "retrieval_date": DATE, "preserved_file": OPEC_FILE, "sha256": held_sha(), "evidence_category": "FORECAST_DATA_TABLES",
                             "note": "Linked from https://www.opec.org/monthly-oil-market-report.html. The full report link (https://momr.opec.org/pdf-download/) returned HTTP 403 on 2026-11-30, so the PDF remains read only via the IEF summary and a third-party copy."})
    for it in m["acquisition_checklist_section_2"]:
        # 2026-12-31 (BAEA-003-MOMR-DEC): matched by identity, not by prefix, because ACQ-17
        # ("OPEC forecast, December 2026 edition...") also starts with "OPEC forecast" and must not
        # receive the November R2 note.
        if it["item"] == "OPEC forecast (§2, subsequent)":
            it.setdefault("status_note_2026-11-30_BAEA-003-R2", "PARTIAL: OPEC appendix workbook preserved (OPEC-MOMR-2026-11-APPENDIX-XLSX); full MOMR PDF not obtained from OPEC (HTTP 403). Original status kept above.")
            if held and "OPEC-MOMR-2026-11-APPENDIX-XLSX" not in it["sources"]:
                it["sources"].append("OPEC-MOMR-2026-11-APPENDIX-XLSX")
    sums = ROOT / "evidence/original/SHA256SUMS"
    lines = sums.read_text().splitlines()
    rel = OPEC_FILE.removeprefix("evidence/original/")
    if held and not any(l.endswith(rel) for l in lines):
        lines.append(f"{held_sha()}  {rel}")
    return m, "\n".join(lines) + "\n"


def dump(o, ascii_=False):
    return json.dumps(o, indent=1, ensure_ascii=ascii_) + "\n"


def main():
    files = migrate()
    m, sums = manifest()
    out = {REG / n: dump(d) for n, d in files.items()}
    out[ROOT / "SOURCE_MANIFEST.json"] = dump(m, ascii_=True)
    out[ROOT / "evidence/original/SHA256SUMS"] = sums
    if "--check" in sys.argv:
        diff = [str(p.relative_to(ROOT)) for p, t in out.items() if p.read_text() != t]
        print("migration applied" if not diff else f"migration not applied to {diff}"); sys.exit(1 if diff else 0)
    for p, t in out.items():
        p.write_text(t)
    print("migrated", len(out), "files")


if __name__ == "__main__":
    main()
