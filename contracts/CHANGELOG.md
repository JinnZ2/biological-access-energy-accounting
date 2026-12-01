# Contract changelog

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
