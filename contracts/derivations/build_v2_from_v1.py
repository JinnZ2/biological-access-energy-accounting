"""Derive BAEA-003_VALIDATION_CONTRACT_v2.json from the frozen v1 contract (BAEA-003-R2).

v1 is read, never written. Every v2 addition is listed below so a reviewer can
diff v1 and v2 and trace each change to an R2 requirement. Run from the repo root:
    python contracts/derivations/build_v2_from_v1.py          # write v2
    python contracts/derivations/build_v2_from_v1.py --check  # fail if v2 differs
"""
import copy, json, pathlib, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
V1 = ROOT / "contracts" / "BAEA-003_VALIDATION_CONTRACT_v1.json"
V2 = ROOT / "contracts" / "BAEA-003_VALIDATION_CONTRACT_v2.json"
CS = "petroleum_forecast_2027"


def build():
    v1 = json.loads(V1.read_text())
    c = copy.deepcopy(v1)
    c["contract_version"] = "2.0.0"
    c["supersedes"] = {"contract_version": "1.0.0", "file": "contracts/BAEA-003_VALIDATION_CONTRACT_v1.json",
                       "status": "FROZEN; retained unmodified as the BAEA-003-R1 baseline"}
    c["work_order"] = "BAEA-003-R2 R15, R16, R17, R18 (v1: BAEA-003-R1 R02, R04, R10)"
    c["bootstrap"] = v1["bootstrap"] + " v2 is derived from v1 by contracts/derivations/build_v2_from_v1.py (in the repository); see contracts/CHANGELOG.md."
    V = c["vocabularies"]
    # R16 evidence records
    V["evidence_accessibility_vocabulary"] = ["PRESERVED_ORIGINAL", "ACCESSIBLE_AT_RETRIEVAL", "INACCESSIBLE", "NOT_CHECKED"]
    V["evidence_correspondence_vocabulary"] = ["SUPPORTS", "PARTIALLY_SUPPORTS", "DOES_NOT_SUPPORT", "UNRESOLVED"]
    V["evidence_verification_vocabulary"] = ["NOT_INDEPENDENTLY_VERIFIED", "CHECKED_BY_IMPLEMENTER", "INDEPENDENTLY_VERIFIED", "CONTRADICTED"]
    # R15 joint correspondence
    V["boundary_correspondence_vocabulary"] = ["ESTABLISHED", "NOT_ESTABLISHED", "INCOMPATIBLE", "UNRESOLVED"]
    V["condition_compatibility_vocabulary"] = ["COMPATIBLE", "INCOMPATIBLE", "UNRESOLVED"]
    V["temporal_overlap_vocabulary"] = ["OVERLAPPING", "NON_OVERLAPPING", "UNRESOLVED"]
    # R18 extraction
    V["duplicate_series_classification_vocabulary"] = ["VERIFIED_DUPLICATE", "NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED", "CONFLICTING"]

    c["evidence_record_schema"] = {
        "source": "BAEA-003-R2 R16",
        "required_keys": ["source_ref", "accessibility", "locator", "supported_claim", "applicable_boundary", "correspondence", "verification"],
        "verification_required_keys": ["status", "verified_by", "date", "method"],
        "rules": [
            "Every 'evidence' list in a case-study register holds evidence records, never bare identifiers. A bare identifier fails as a type error (R17).",
            "source_ref must resolve to a manifest, register or web source. Resolution alone establishes only that the identifier exists.",
            "A record SUPPORTS a claim only with a non-empty locator other than NOT_RECORDED, a non-empty supported_claim, a non-empty applicable_boundary and accessibility PRESERVED_ORIGINAL or ACCESSIBLE_AT_RETRIEVAL.",
            "A condition or correspondence may be SATISFIED only if at least one of its evidence records SUPPORTS it.",
            "VERIFIED_WITHIN_SCOPE, ESTABLISHED, JOINTLY_COMPATIBLE and capacity_status_verification INDEPENDENTLY_VERIFIED additionally need verification.status INDEPENDENTLY_VERIFIED with verified_by, date and method. CHECKED_BY_IMPLEMENTER does not qualify: the implementer is not independent of the claim.",
        ],
        "accessibility_vocabulary": "evidence_accessibility_vocabulary",
        "correspondence_vocabulary": "evidence_correspondence_vocabulary",
        "verification_vocabulary": "evidence_verification_vocabulary",
    }
    c["joint_correspondence_schema"] = {
        "source": "BAEA-003-R2 R15",
        "applies_to": {"SPATIOTEMPORAL_CAPABILITY_REGISTER.json": "functional_availability", "SERVICE_COMPLETION_REGISTER.json": "joint_compatibility"},
        "components": {
            "boundary_correspondence": "boundary_correspondence_vocabulary",
            "operating_condition_compatibility": "condition_compatibility_vocabulary",
            "temporal_overlap": "temporal_overlap_vocabulary",
            "joint_functional_compatibility": "condition_compatibility_vocabulary",
        },
        "component_keys": ["status", "operation", "evidence"],
        "rules": [
            "Boundary presence is computed by the validator from the conditions or correspondences; it is not a correspondence status.",
            "Identical boundary labels do not establish correspondence. Different boundary labels do not establish incompatibility. The validator never compares labels to decide either.",
            "ESTABLISHED, COMPATIBLE, INCOMPATIBLE, NOT_ESTABLISHED and NON_OVERLAPPING each need a documented operation (non-empty text) or at least one evidence record; UNRESOLVED needs neither.",
            "ESTABLISHED or COMPATIBLE needs boundary information present on every component condition or correspondence.",
            "A declared OVERLAPPING or NON_OVERLAPPING must agree with the overlap computed from the component intervals, and needs every interval to parse. UNRESOLVED is always permitted, so a record that claims nothing is not forced to declare an overlap.",
            "functional_availability ESTABLISHED (ST) and joint_compatibility JOINTLY_COMPATIBLE (SC) need boundary_correspondence ESTABLISHED, operating_condition_compatibility COMPATIBLE, temporal_overlap OVERLAPPING and joint_functional_compatibility COMPATIBLE, each with independently verified supporting evidence.",
            "Any INCOMPATIBLE or NON_OVERLAPPING component forbids ESTABLISHED, CONDITIONALLY_ESTABLISHED and JOINTLY_COMPATIBLE.",
        ],
    }
    s = c["case_studies"][CS]
    s["implemented_work_orders"] = sorted(set(s.get("implemented_work_orders", [])) | {"BAEA-003-R2"})
    for fn in ("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", "SERVICE_COMPLETION_REGISTER.json"):
        rf = s["registers"][fn]["required_fields"]
        rf.append("joint_correspondence"); rf.sort()
    for fn in ("SPATIOTEMPORAL_CAPABILITY_REGISTER.json", "INDUSTRIAL_INTERRUPTION_REGISTER.json"):
        rf = s["registers"][fn]["required_fields"]
        rf.append("capacity_status_verification"); rf.sort()
    s["capacity_status_rules"] = {
        "source": "BAEA-003-R2 R16",
        "claim_statuses": ["OPERATIONAL", "PARTIALLY_OPERATIONAL"],
        "verification_field": "capacity_status_verification",
        "verification_vocabulary": "evidence_verification_vocabulary",
        "evidence_field": "capacity_status_evidence",
        "rule": "A record in a claim status needs capacity_status_evidence records whose source_ref resolves, plus last_verified_conditions. The status is a reported status until capacity_status_verification is INDEPENDENTLY_VERIFIED, which needs a SUPPORTS evidence record with independent verification.",
    }
    # R17 typed references
    typed = s.pop("typed_reference_fields")
    mixed = {"revalidation_conditions": ["CD", "CS"], "dependent_forecast_variables": ["CS"]}
    s["reference_fields"] = {}
    for f, allowed in typed.items():
        if f in mixed:
            s["reference_fields"][f] = {"kind": "MIXED_PROSE", "allowed": mixed[f],
                                        "v1_allowed": allowed, "note": "Holds prose and identifiers together in the registers. Every identifier-shaped token must be well formed and resolve; prose is not parsed further."}
        else:
            s["reference_fields"][f] = {"kind": "STRUCTURED", "allowed": allowed}
    s["reference_fields"]["assumption_reference"] = {
        "kind": "STRUCTURED", "allowed": ["FA", "RC", "CD"], "v1_allowed": typed["assumption_reference"],
        "note": "v1 allowed FA only, but v1 never checked comma-joined strings such as 'FA-003, RC-001' (an R17 bypass). AR-002, AR-006 and AR-007 have referenced RC and CD records since commit 9115cca. v2 permits the classes in use; whether an assumption revalidation may target RC and CD records is submitted for review (BAEA-003-R2 §4)."}
    s["reference_kinds"] = {
        "STRUCTURED": "A list of strings, or one string of identifiers separated by ',' or ';'. Every element must match ^[A-Z]{1,2}-\\d{3}$ and resolve to an allowed record class. Any other type (object, number, boolean, nested list) fails.",
        "MIXED_PROSE": "A string or list of strings. Every token matching \\b[A-Za-z]{1,3}-\\d{1,4}\\b must match ^[A-Z]{1,2}-\\d{3}$ and resolve to an allowed record class.",
    }
    s.pop("source_reference_fields")
    s["source_reference_fields"] = {
        "source_references": {"kind": "SOURCE_ID_LIST", "rule": "List of strings; every element must exactly be a resolvable source id. Record ids are not sources."},
        "source_reference": {"kind": "LOCATED_SOURCE_STRING", "rule": "String of ';'-separated entries; each entry starts with a resolvable source id, optionally followed by locator text. An entry that is a record id is accepted only where record_indirection_permitted lists the register and class, and only if that record itself carries a resolvable source."},
    }
    s["record_indirection_permitted"] = {
        "RECOVERY_CONDITION_REGISTER.json": {"source_reference": ["FA"],
            "note": "RC-001, RC-002 and RC-003 give an FA record id as their source_reference; their evidence is the evidence of that assumption. v1 accepted any record id silently. v2 accepts only FA ids here and checks that the FA record has a resolvable source. Submitted for review."}
    }
    s["empty_source_reference_policy"] = {
        "source": "BAEA-003-R2 R17",
        "rule": "Source reference fields must be non-empty, except where the record declares that no evidence was acquired or the register is listed as undeclared.",
        "permitted_empty_when_evidence_basis": ["NONE_ACQUIRED", "NOT_ACQUIRED"],
        "registers_with_undeclared_empty_sources": {"METALLURGICAL_TRANSFORMATION_REGISTER.json": "7 stages have empty source_references and the register has no evidence_basis field. Submitted for review (BAEA-003-R2 §4); no field was added because the choice between NONE_ACQUIRED and NOT_ACQUIRED is itself unresolved."},
    }
    s["edition_reference_fields"] = {
        "forecast_id": {"source": "BAEA-003-R2 §4", "kind": "FORECAST_EDITION",
                        "rule": "Must be a non-empty string that is either an edition prefix of a manifest source id (e.g. STEO-2026-11 for STEO-2026-11-PDF and STEO-2026-11-XLSX) or a declared non-manifest label.",
                        "declared_non_manifest_labels": ["STIFS method"]}
    }
    return c


def main():
    out = json.dumps(build(), indent=1, ensure_ascii=False) + "\n"
    if "--check" in sys.argv:
        if not V2.exists() or V2.read_text() != out:
            print("contract v2 differs from derivation"); sys.exit(1)
        print("contract v2 matches derivation from v1"); return
    V2.write_text(out); print("wrote", V2.relative_to(ROOT))


if __name__ == "__main__":
    main()
