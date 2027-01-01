"""Derive BAEA-003_VALIDATION_CONTRACT_v3.json from the frozen v2 contract (BAEA-003-R3).

v2 is read, never written, and v1 is not touched. Every v3 addition is listed below so a reviewer can diff
v2 and v3 and trace each change to an R3 item. Run from the repo root:
    python contracts/derivations/build_v3_from_v2.py          # write v3
    python contracts/derivations/build_v3_from_v2.py --check  # fail if v3 differs

The structures for R21 and R22 follow ChatGPT's proposal in BAEA-003-R3 §3-4. That document says they are
ChatGPT contributions, not established findings or originator decisions (§9). The dimension names, vocabularies
and derivation order below are Perplexity's implementation choices and are submitted for review.
"""
import copy, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
V2 = ROOT / "contracts" / "BAEA-003_VALIDATION_CONTRACT_v2.json"
V3 = ROOT / "contracts" / "BAEA-003_VALIDATION_CONTRACT_v3.json"
CS = "petroleum_forecast_2027"


def build():
    v2 = json.loads(V2.read_text())
    c = copy.deepcopy(v2)
    c["contract_version"] = "3.0.0"
    c["supersedes"] = {"contract_version": "2.0.0", "file": "contracts/BAEA-003_VALIDATION_CONTRACT_v2.json",
                       "status": "FROZEN; retained unmodified as the BAEA-003-R2 baseline (59238d5)",
                       "earlier": v2["supersedes"]}
    c["work_order"] = "BAEA-003-R3 R20, R21, R22 (v2: BAEA-003-R2 R15-R18; v1: BAEA-003-R1 R02, R04, R10)"
    c["bootstrap"] = v2["bootstrap"] + " v3 is derived from v2 by contracts/derivations/build_v3_from_v2.py; see contracts/CHANGELOG.md."
    V = c["vocabularies"]

    # R21: UNRESOLVED is a correctly represented state, not a failure.
    V["evidence_verification_vocabulary"] = V["evidence_verification_vocabulary"] + ["UNRESOLVED"]
    # R20: classifications qualified by the comparison actually made.
    V["duplicate_series_classification_vocabulary_v2"] = V["duplicate_series_classification_vocabulary"]
    V["duplicate_series_classification_vocabulary"] = [
        "IDENTICAL_WITHIN_COMPARISON_SCOPE", "NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED",
        "NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED", "NUMERICALLY_IDENTICAL_DECLARED_MARKER_CONFLICT", "CONFLICTING"]
    # R22: acquisition states.
    V["acquisition_effective_status_vocabulary"] = [
        "ACQUIRED", "PARTIALLY_ACQUIRED", "ACCESSED_NOT_PRESERVED", "NOT_ACQUIRED",
        "NOT_FOUND_IN_SEARCHED_SOURCES", "CONFLICTING_UNRESOLVED", "UNRESOLVED"]
    V["acquisition_component_status_vocabulary"] = [
        "ACQUIRED_PRESERVED", "ACCESSED_NOT_PRESERVED", "NOT_ACQUIRED", "INACCESSIBLE",
        "NOT_FOUND_IN_SEARCHED_SOURCES", "CONFLICTING", "UNRESOLVED"]
    V["acquisition_event_kind_vocabulary"] = ["ORIGINAL_RECORD", "ACQUISITION", "ACCESS", "RECLASSIFICATION", "CONFLICT_RECORDED"]

    ers = c["evidence_record_schema"]
    ers["source"] = "BAEA-003-R2 R16; BAEA-003-R3 R21"
    ers["verification_optional_keys"] = ["event_ref"]
    ers["rules"] = ers["rules"] + [
        "BAEA-003-R3 R21: verification.status INDEPENDENTLY_VERIFIED also needs verification.event_ref resolving to a "
        "verification event that meets independence_rule, has result CONFIRMED, and matches the evidence record's "
        "source_ref, supported_claim, verified_by and date. Without it the record fails, whether or not it supports a claim.",
        "BAEA-003-R3 R21: UNRESOLVED, NOT_INDEPENDENTLY_VERIFIED and CHECKED_BY_IMPLEMENTER need no event. An event_ref "
        "given with any status must resolve.",
    ]
    c["verification_event_schema"] = {
        "source": "BAEA-003-R3 R21 (structure proposed by ChatGPT; dimension names chosen by Perplexity; submitted for review)",
        "register": "registers/VERIFICATION_EVENT_REGISTER.json",
        "collection": "events",
        "id_pattern": "VE-NNN",
        "required_keys": ["event_id", "reviewer_or_instrument", "relationship_to_implementation", "source_version",
                          "claim_examined", "method", "scope", "exclusions", "date", "result", "unresolved_conditions",
                          "verification_record"],
        "relationship_dimensions": {
            "implemented_or_modified_the_examined_code_or_records": "Did the reviewer write or change the code, registers or derived files examined?",
            "authored_the_examined_claim": "Did the reviewer write the claim, record or summary being checked?",
            "operated_by_or_instructed_by_the_implementer": "Was the review run by the implementer, or under the implementer's instructions on what to find?",
            "relied_on_a_summary_instead_of_the_source": "Did the reviewer rely on an implementer's or another AI system's summary in place of the source?",
            "examined_the_declared_source_version": "Did the reviewer examine the source version named in source_version?",
        },
        "dimension_values": ["YES", "NO", "UNDECLARED"],
        "independence_rule": {
            "implemented_or_modified_the_examined_code_or_records": "NO",
            "authored_the_examined_claim": "NO",
            "operated_by_or_instructed_by_the_implementer": "NO",
            "relied_on_a_summary_instead_of_the_source": "NO",
            "examined_the_declared_source_version": "YES",
        },
        "result_vocabulary": ["CONFIRMED", "PARTIALLY_CONFIRMED", "CONTRADICTED", "UNRESOLVED"],
        "declaration_status": "DECLARED_NOT_AUDITED",
        "rules": [
            "Independence is read from the declared dimensions only. The validator never reads reviewer_or_instrument to decide independence, so neither a name nor a model label can make an event independent or dependent.",
            "UNDECLARED on any dimension fails the independence rule.",
            "source_version holds source_ref, a version or retrieval description, and sha256. sha256 may be null only with sha256_status NOT_AVAILABLE. If the source is in a manifest with a checksum, the event's sha256 must equal it.",
            "verification_record holds the repository path and sha256 of the preserved record of the verification itself. The file must exist and match.",
            "A structurally valid event does not prove that its declarations are true. Events meeting the rule are counted as declaring independence, with declarations not audited.",
        ],
    }
    c["acquisition_checklist_schema"] = {
        "source": "BAEA-003-R3 R22 (structure proposed by ChatGPT; vocabularies and derivation chosen by Perplexity; submitted for review)",
        "required_keys": ["item_id", "item", "status", "sources", "status_events", "effective_status", "acquisition_scope", "outstanding_requirements"],
        "status_event_keys": ["event_seq", "kind", "at", "recorded_at", "status", "transition_evidence", "work_order", "basis"],
        "effective_status_derivation": [
            ["ANY_CONFLICTING", "CONFLICTING_UNRESOLVED"],
            ["ALL_ACQUIRED_PRESERVED", "ACQUIRED"],
            ["ANY_ACQUIRED_PRESERVED", "PARTIALLY_ACQUIRED"],
            ["ANY_ACCESSED_NOT_PRESERVED", "ACCESSED_NOT_PRESERVED"],
            ["ALL_NOT_FOUND_IN_SEARCHED_SOURCES", "NOT_FOUND_IN_SEARCHED_SOURCES"],
            ["ANY_UNRESOLVED", "UNRESOLVED"],
            ["OTHERWISE", "NOT_ACQUIRED"],
        ],
        "rules": [
            "status is the original free-text status and is never rewritten. The first status event is ORIGINAL_RECORD, and its recorded_status_text equals status exactly. Its status field is a classification of that text, with the basis stated.",
            "Status events are in time order. 'at' is when the state took effect (a commit time where that is the evidence); 'recorded_at' is when the event was written into this record.",
            "Every change of status between consecutive events needs transition_evidence: source ids that resolve to the manifest, a register web source or the source register.",
            "Two events at the same time with different statuses force the effective status to CONFLICTING_UNRESOLVED, unless the later one is a RECLASSIFICATION. A RECLASSIFICATION corrects how an earlier record was read, effective from the same time; it needs a basis and transition_evidence, and the earlier event stays in the list.",
            "effective_status equals the last event (status, as_of = its 'at', as_of_event_seq).",
            "The effective status must equal the status derived from the acquisition_scope components by effective_status_derivation, first matching row wins. One acquired source therefore cannot make an item ACQUIRED while another component is outstanding.",
            "ACQUIRED_PRESERVED components cite manifest sources with a preserved file. ACCESSED_NOT_PRESERVED components cite declared web sources. NOT_FOUND_IN_SEARCHED_SOURCES components list sources_searched, or say NOT_RECORDED when the original did not record them. NOT_ACQUIRED and INACCESSIBLE components cite no acquired source; INACCESSIBLE states the access attempt. UNRESOLVED and CONFLICTING components carry a note.",
            "outstanding_requirements lists, in order, every component that is not ACQUIRED_PRESERVED.",
            "Every id in the original sources list must appear in some component's sources or sources_searched, so no recorded source is dropped.",
        ],
    }
    c["duplicate_series_rules"] = {
        "source": "BAEA-003-R3 R20",
        "declared_marker_phrases": {
            "historical data with no shading; estimates and forecasts are shaded gray": "SHADING",
            "historical data printed in bold; estimates and forecasts in italics": "BOLD_ITALIC",
        },
        "marker_properties": {"SHADING": ["fill"], "BOLD_ITALIC": ["bold", "italic"]},
        "rules": [
            "A selected repeated series is extracted only if IDENTICAL_WITHIN_COMPARISON_SCOPE. That label states what was compared; it is not a claim that the rows are the same series beyond that scope.",
            "Only the formatting property the sheet's own note names as the historical/forecast marker decides the classification. Other formatting differences are recorded and decide nothing, because the note gives them no meaning.",
            "A note that matches no declared phrase, or matches more than one, is UNRECOGNIZED, and selected repeats on that sheet fail as NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED.",
        ],
    }
    s = c["case_studies"][CS]
    s["implemented_work_orders"] = sorted(set(s.get("implemented_work_orders", [])) | {"BAEA-003-R3"})
    s["acquisition_checklist"] = "acquisition_checklist_section_2"
    return c


def main():
    out = json.dumps(build(), indent=1, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        if not V3.exists() or V3.read_text() != out:
            print("contract v3 differs from derivation"); sys.exit(1)
        print("contract v3 matches derivation from v2"); return
    V3.write_text(out); print("wrote", V3.relative_to(ROOT))


if __name__ == "__main__":
    main()
