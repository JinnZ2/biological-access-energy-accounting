# Vocabulary decisions submitted for review (BAEA-003-R2 §4)

2026-11-30, Perplexity Computer. R2 §4 asks that original vocabulary be preserved with its provenance, and that near-synonyms not be assumed operationally equivalent. Every value below is unchanged in the registers. Nothing has been normalized. Each item lists the original values as they stand, what is unknown about them, the options, and the test that would settle the choice. None of these decisions is made here.

## V-1 evidence_basis is not a controlled vocabulary

Counts of each value, by register, as of the R2 working tree:

| Register | Values (count) |
|---|---|
| CHEMICAL_INTERMEDIATE | NONE_ACQUIRED 14; MEASURED_BY_THIRD_PARTY (trade) 3; REPORTED_BY_INDUSTRY_SOURCES 1 |
| INDUSTRIAL_INTERRUPTION | REPORTED_BY_INDUSTRY_SOURCES 4; STATED_BY_OPERATOR 3; REPORTED_BY_NEWS 3; REPORTED_BY_PRESS 3; NONE_ACQUIRED 2; STATISTICALLY_COMPILED_BY_INDUSTRY 1; REPORTED_BY_PUBLIC_AUTHORITY 1; REPORTED_BY_RESEARCH_INSTITUTE 1; STATED_BY_TRADE_ASSOCIATION 1 |
| INDUSTRIAL_STABILITY | HYPOTHETICAL 4; MODEL_DERIVED 2; OBSERVED_QUALITATIVE 2; OBSERVED 1 |
| MAINTENANCE_ACCUMULATION | NONE_ACQUIRED 5; REPORTED_BY_INDUSTRY_SOURCES 2 |
| RARE_EARTH_TRANSFORMATION | NONE_ACQUIRED 6; OFFICIAL_ACT_AND_TRADE_DATA 2; REPORTED_QUALITATIVE 1 |
| REPLACEMENT_COMPONENT | NONE_ACQUIRED 15 |
| SERVICE_COMPLETION | REPORTED_BY_INDUSTRY_SOURCES 1 |
| SPATIOTEMPORAL_CAPABILITY | NOT_ACQUIRED 9; STATISTICAL_COMPILATION (Clarksons via UNCTAD and press) 1; STATISTICAL_COMPILATION (value) 1; STATISTICAL_COMPILATION (value, by region of purchase) 1; SECONDARY_COMPILATION 1; REPORTED_BY_OPERATOR_AND_BROKER 1; POLICY_ANALYSIS 1; MODEL_ESTIMATE 1 |
| SPECIALIZED_POLYMER | NONE_ACQUIRED 10 |
| SPECIALTY_MAINTENANCE | NONE_ACQUIRED 16; STATED_BY_TRADE_ASSOCIATION 3 |

Candidate near-synonym pairs. They are not merged.

- REPORTED_BY_NEWS and REPORTED_BY_PRESS (II, 3 each). The values may mark a difference that was never written down, such as wire service versus trade press, or they may be two spellings of one class. The values were written while BAEA-003-A to -E were being implemented, and the distinction, if any, was not recorded. Test: classify all six records by publisher type and by reporting level (from `web_sources`), then check whether the two values split along either axis.
- NONE_ACQUIRED (CI, II, MA, RE, RC, SM, SP) and NOT_ACQUIRED (ST, 9). It is unknown whether either value means "searched and found nothing" or "not searched". Test: for each record, check whether a search was recorded. If one value always means one case, the two values are distinct.
- The parentheticals in ST, for example "STATISTICAL_COMPILATION (value)", carry a qualifier inside the value itself. The options are to split the qualifier into a separate field or to keep it as written.

Effect on validation: v2 treats NONE_ACQUIRED and NOT_ACQUIRED equally only for the narrow purpose of permitting an empty source list (`empty_source_reference_policy`). It does not equate them anywhere else, and the reviewer may reject even that use.

## V-2 restoration_type_vocabulary is declared but unused

The ST register declares seven restoration types (BAEA-003-D §8, documented in `MANUFACTURING_RESTORATION_ACCOUNTING.md`). No record uses them. The vocabulary is kept and is checked against the contract only as a declared list. The options are (a) keep it declared for later records, (b) require a `restoration_type` on ST records with UNDER_RESTORATION or similar statuses, or (c) remove it from the requirements. Test: decide whether any current ST record describes a restoration. If none does, (a) costs nothing.

## V-3 forecast_id is an edition identifier, not a source identifier

The FA register uses `forecast_id` values `STEO-2026-11` (7 records) and `STIFS method` (3 records). `STEO-2026-11` names an edition. It is the shared prefix of the manifest ids `STEO-2026-11-PDF` and `STEO-2026-11-XLSX`, and it is not itself a source id. `STIFS method` names EIA's model, not an edition. In v1 the value was checked only when it happened to match the source-id pattern, so `STIFS method` was never checked at all. v2 (`edition_reference_fields`) requires either an edition prefix of a manifest id or a declared label, and declares `STIFS method` as a label. Open question: should records describing the method carry `forecast_id` at all, or a separate `method_id`?

## V-4 assumption_reference widened from FA to FA, RC, CD

AR-002, AR-006 and AR-007 reference RC and CD records. v1 typed the field as FA only. The v1 check never fired, because the values were comma-joined strings ("FA-003, RC-001") and the pattern match skipped them (R17). v2 widens the allowed classes to FA, RC and CD to match the records as written, instead of changing the records. Open question: is an AR's subject properly an assumption only? If so, the RC and CD references should move to a separate field, and that is a data change to be reviewed.

## V-5 RC source_reference points to FA records

RC-001 to RC-003 give `FA-003` or `FA-015` as their `source_reference`. This is indirection: the evidence is the assumption's evidence. v1 accepted any record id silently (`tok in cs_ids`). v2 accepts FA ids only in this one field, and requires the FA record to have a resolvable source (`record_indirection_permitted`). Open question: keep the indirection, or copy the underlying source ids? Copying would duplicate data.

## V-6 METALLURGICAL_TRANSFORMATION has empty sources and no evidence_basis

Seven MT stages have empty `source_references`, and the register has no `evidence_basis` field, so the register does not state why the lists are empty. v2 lists the register as undeclared rather than adding a field. Choosing NONE_ACQUIRED or NOT_ACQUIRED would depend on V-1. Test: settle V-1 first, then fill in the field for the seven stages.

## V-7 Mixed prose in reference fields

`revalidation_conditions` (v1 typed CD) and `dependent_forecast_variables` (v1 typed CS) hold explanatory prose with identifiers embedded in it. v2 classes them as MIXED_PROSE. Embedded tokens that look like ids must resolve to an allowed class, and the rest of the text is not parsed. Open question: should the identifiers be split into a structured list beside the prose?

## Decisions made by Perplexity that the reviewer may reverse

- The evidence classes in v2: accessibility, correspondence, verification, boundary correspondence, condition compatibility, temporal overlap and duplicate-series classification. None of these is a term from a work order.
- CHECKED_BY_IMPLEMENTER is placed below INDEPENDENTLY_VERIFIED, and it does not permit ESTABLISHED, JOINTLY_COMPATIBLE or VERIFIED_WITHIN_SCOPE.
- The duplicate-series comparison scope: code, description, section heading, footnote markers and values. The STEO sheets have no separate unit, definition or boundary columns. Those properties are compared only through the description and the heading text, and that limitation is stated in `DUPLICATE_COMPARISON_SCOPE`.
