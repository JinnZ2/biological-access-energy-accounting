# Contract changelog

## BAEA-003_VALIDATION_CONTRACT_v3.json (3.0.0), 2026-11-30, BAEA-003-R3

v3 is generated from v2 by `contracts/derivations/build_v3_from_v2.py`. Running `--check` confirms the committed file matches. v2 is kept byte-for-byte (sha256 `57f18a49…8b0d4`) and v1 is unchanged (`fa5d9148…6dc10aa`). The validator now reads v3. The 59238d5 baseline validator reads v2, and the R3 fixture matrix uses that.

- R20: `duplicate_series_classification_vocabulary` is now IDENTICAL_WITHIN_COMPARISON_SCOPE, NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED, NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED, NUMERICALLY_IDENTICAL_DECLARED_MARKER_CONFLICT and CONFLICTING. The v2 list, with VERIFIED_DUPLICATE, is kept as `duplicate_series_classification_vocabulary_v2`. `duplicate_series_rules` maps the two break-note phrases found in the preserved workbooks to the formatting property each names. Only that property decides the classification. Other formatting differences are recorded and decide nothing.
- R21: `verification_event_schema`. INDEPENDENTLY_VERIFIED on an evidence record needs `verification.event_ref` to an event in `registers/VERIFICATION_EVENT_REGISTER.json`. The event must declare five relationship dimensions that meet the independence rule. Its claim, source, reviewer and date must match the record, its result must be CONFIRMED, its preserved verification record must exist and match its sha256, and its source checksum must match the manifest. Independence is read from the declared dimensions only, never from a name. Declarations are DECLARED_NOT_AUDITED. `evidence_verification_vocabulary` gains UNRESOLVED.
- R22: `acquisition_checklist_schema`, with effective-status, component-status and event-kind vocabularies. The original status text is kept and classified by an ORIGINAL_RECORD event. Later events need transition evidence. The effective status must equal both the last event and the status derived from the components, so one acquired source cannot make an item ACQUIRED while another component is outstanding. A RECLASSIFICATION event corrects how an earlier record was read; it needs a basis and evidence. The case study declares `acquisition_checklist: acquisition_checklist_section_2`.
- The dimension names, vocabularies and derivation order are Perplexity's implementation of ChatGPT's proposed structures (R3 §9). They are submitted for review (V-8 to V-10 in `reports/REVIEW_PACKAGE_BAEA-003-R3/VOCABULARY_DECISIONS_FOR_REVIEW.md`).

## UNKNOWN_BOUND_SEMANTICS_v1.json (1.0.0), 2026-11-30, BAEA-003-R2 R19

- This is new and applies to `registers/UNKNOWN_REGISTER.json` (top level).
- A bound of 0 needs a `<bound>_status` of MEASURED_ZERO, DERIVED_ZERO, ESTIMATED_ZERO or ESTABLISHED_ZERO_BOUND, plus a `<bound>_basis`.
- A nonzero bound needs MEASURED_BOUND, DERIVED_BOUND or ESTIMATED_BOUND, plus a basis.
- A null bound is UNKNOWN_BOUND, NOT_MEASURED or BELOW_DETECTION_FLOOR. BELOW_DETECTION_FLOOR needs a positive `<bound>_detection_floor`.
- A missing status reads as UNKNOWN_BOUND. Existing records (60 unknowns, all null bounds) are therefore valid without migration and are unchanged.
- A zero labelled with an unknown status fails, and a null bound labelled with a zero status fails. Neither case is converted.
- Dependency edges: a quantity whose status is NOT_MEASURED fails. All 34 current edges have quantity null.

## BAEA-003_VALIDATION_CONTRACT_v2.json (2.0.0), 2026-11-30, BAEA-003-R2

v2 is generated from v1 by `contracts/derivations/build_v2_from_v1.py`. Running `--check` confirms the committed file matches. v1 is kept byte-for-byte (sha256 `fa5d9148…6dc10aa`); the validator no longer reads it, but the R1 baseline validator does, and the fixture matrix uses that.

- R15: `joint_correspondence_schema`, required on ST and SC records. It covers presence, boundary correspondence, operating-condition compatibility, temporal overlap and joint functional compatibility. Each component needs an operation or evidence before it can be ESTABLISHED or COMPATIBLE. Label equality and label difference both decide nothing. A declared temporal overlap must match the computed one.
- R16: `evidence_record_schema`. Each evidence record holds source_ref, accessibility, locator, supported_claim, applicable_boundary, correspondence and verification. Resolution, accessibility, location, correspondence and independent verification are now separate checks. CHECKED_BY_IMPLEMENTER is not independent verification.
- R16: `capacity_status_rules`. OPERATIONAL or PARTIALLY_OPERATIONAL capacity needs `capacity_status_evidence`. `capacity_status_verification` INDEPENDENTLY_VERIFIED needs an independently verified supporting record.
- R17: `reference_fields` (STRUCTURED or MIXED_PROSE) replaces `typed_reference_fields`. Structured fields must be lists or strings of well-formed ids of an allowed class. Malformed values, wrong types, empty values and dangling ids fail. Comma-joined strings are split and checked. The new fields are `source_reference_fields`, `record_indirection_permitted`, `empty_source_reference_policy` and `edition_reference_fields`.
- R17: `assumption_reference` widened to FA, RC and CD to match AR-002, AR-006 and AR-007 as written. This is submitted for review (V-4).
- R18: `duplicate_series_classification_vocabulary`, with the values VERIFIED_DUPLICATE, NUMERICALLY_IDENTICAL_METADATA_UNRESOLVED and CONFLICTING.

## BAEA-003_VALIDATION_CONTRACT_v1.json (1.0.0), 2026-11-30, BAEA-003-R1

v1 was the first contract, and it is frozen.
