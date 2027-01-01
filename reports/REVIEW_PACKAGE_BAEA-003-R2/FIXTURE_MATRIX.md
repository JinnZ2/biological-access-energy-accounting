# BAEA-003-R2 fixture matrix

Executed by: Perplexity Computer (implementer; not independent). Baseline: `482a87e4625a945370faa55aed3cace4749b0cc2`. Corrected tree: `482a87e4625a945370faa55aed3cace4749b0cc2 + uncommitted changes`. Python 3.14.8.

Baseline columns show the defect at the reviewed commit; NOT_RUN means the fixture uses a field the baseline schema does not have.

| Fixture | Req | Description | Expected baseline | Observed baseline | Expected corrected | Observed corrected | Match |
|---|---|---|---|---|---|---|---|
| F15-01 | R15 | Identical boundary labels with no documented correspondence operation claim JOINTLY_COMPATIBLE | PASS | PASS | FAIL | FAIL | yes |
| F15-02 | R15 | Different boundary labels with a documented, independently verified correspondence operation | FAIL | FAIL | PASS | PASS | yes |
| F15-03 | R15 | Operating conditions present but incompatible; capability claimed ESTABLISHED | PASS | PASS | FAIL | FAIL | yes |
| F15-04 | R15 | Acceptance: all components established with operations and independently verified evidence | n.a. | NOT_RUN (no baseline-schema equivalent) | PASS | PASS | yes |
| F15-05 | R15 | Boundary correspondence ESTABLISHED with neither an operation nor evidence | n.a. | NOT_RUN (no baseline-schema equivalent) | FAIL | FAIL | yes |
| F15-06 | R15 | temporal_overlap declared OVERLAPPING while component intervals are disjoint | n.a. | NOT_RUN (no baseline-schema equivalent) | FAIL | FAIL | yes |
| F15-07 | R15 | Acceptance: different labels, nothing claimed, all components UNRESOLVED | n.a. | NOT_RUN (no baseline-schema equivalent) | PASS | PASS | yes |
| F16-01 | R16 | Conditions SATISFIED and outcome VERIFIED_WITHIN_SCOPE on bare resolvable identifiers | PASS | PASS | FAIL | FAIL | yes |
| F16-02 | R16 | Evidence record resolves but DOES_NOT_SUPPORT the condition marked SATISFIED | n.a. | NOT_RUN (no baseline-schema equivalent) | FAIL | FAIL | yes |
| F16-03 | R16 | SUPPORTS with locator NOT_RECORDED | n.a. | NOT_RUN (no baseline-schema equivalent) | FAIL | FAIL | yes |
| F16-04 | R16 | ESTABLISHED on evidence checked only by the implementer | n.a. | NOT_RUN (no baseline-schema equivalent) | FAIL | FAIL | yes |
| F16-05 | R16 | OPERATIONAL capacity on a resolvable source identifier only | PASS | PASS | FAIL | FAIL | yes |
| F16-06 | R16 | capacity_status_verification INDEPENDENTLY_VERIFIED without an independently verified record | n.a. | NOT_RUN (no baseline-schema equivalent) | FAIL | FAIL | yes |
| F16-07 | R16 | Acceptance: INDEPENDENTLY_VERIFIED capacity with a supporting, independently verified record | n.a. | NOT_RUN (no baseline-schema equivalent) | PASS | PASS | yes |
| F16-08 | R16 | SUPPORTS from a source recorded as INACCESSIBLE | n.a. | NOT_RUN (no baseline-schema equivalent) | FAIL | FAIL | yes |
| F17-01 | R17 | Malformed identifier U-05 in a structured field | PASS | PASS | FAIL | FAIL | yes |
| F17-02 | R17 | Lower-case identifier u-054 | PASS | PASS | FAIL | FAIL | yes |
| F17-03 | R17 | Object in place of a reference list | PASS | PASS | FAIL | FAIL | yes |
| F17-04 | R17 | Number in place of a reference (baseline rejects it only through the unrelated R01 number check, not as a reference error) | FAIL | FAIL | FAIL | FAIL | yes |
| F17-04b | R17 | Boolean in place of a reference | PASS | PASS | FAIL | FAIL | yes |
| F17-05 | R17 | Comma-joined string with a wrong-class reference (CC in a field typed IS) | PASS | PASS | FAIL | FAIL | yes |
| F17-06 | R17 | Empty source_references on a record that reports sources | PASS | PASS | FAIL | FAIL | yes |
| F17-07 | R17 | Record id given as a source where indirection is not permitted | PASS | PASS | FAIL | FAIL | yes |
| F17-08 | R17 | Lower-case source id in source_references | PASS | PASS | FAIL | FAIL | yes |
| F17-09 | R17 | Prose forecast_id that is neither an edition nor a declared label | PASS | PASS | FAIL | FAIL | yes |
| F17-10 | R17 | Empty element in a comma-joined structured string | PASS | PASS | FAIL | FAIL | yes |
| F17-11 | R17 | Bare string in place of an evidence list | n.a. | NOT_RUN (no baseline-schema equivalent) | FAIL | FAIL | yes |
| F17-12 | R17 | Acceptance: valid comma-joined references, prose with valid ids, permitted FA indirection (current registers) | PASS | PASS | PASS | PASS | yes |
| F19-01 | R19 | Legitimate zero bound with ESTABLISHED_ZERO_BOUND and a basis | FAIL | FAIL | PASS | PASS | yes |
| F19-02 | R19 | Unlabelled 0 bound | FAIL | FAIL | FAIL | FAIL | yes |
| F19-03 | R19 | Zero status with a null value (legitimate zero converted to null) | PASS | PASS | FAIL | FAIL | yes |
| F19-04 | R19 | Number with UNKNOWN_BOUND | PASS | PASS | FAIL | FAIL | yes |
| F19-05 | R19 | Unlabelled nonzero bound | PASS | PASS | FAIL | FAIL | yes |
| F19-06 | R19 | BELOW_DETECTION_FLOOR without a detection floor | PASS | PASS | FAIL | FAIL | yes |
| F19-07 | R19 | Acceptance: BELOW_DETECTION_FLOOR with a positive floor | n.a. | NOT_RUN (no baseline-schema equivalent) | PASS | PASS | yes |
| F19-08 | R19 | Acceptance: measured nonzero bound with basis | n.a. | NOT_RUN (no baseline-schema equivalent) | PASS | PASS | yes |
| F19-09 | R19 | Dependency edge with a number and quantity_status NOT_MEASURED | PASS | PASS | FAIL | FAIL | yes |
| F19-10 | R19 | Acceptance: baseline unknowns with null bounds and no status | PASS | PASS | PASS | PASS | yes |
| F18-01 | R18 | Selected code repeated with identical values but a different description | ACCEPT | ACCEPT | RAISE | RAISE | yes |
| F18-02 | R18 | Selected code repeated under a different section heading | ACCEPT | ACCEPT | RAISE | RAISE | yes |
| F18-03 | R18 | Selected code repeated with a different footnote marker | ACCEPT | ACCEPT | RAISE | RAISE | yes |
| F18-04 | R18 | Selected code repeated with a missing description | ACCEPT | ACCEPT | RAISE | RAISE | yes |
| F18-05 | R18 | Acceptance: identical values and identical metadata | ACCEPT | ACCEPT | ACCEPT | ACCEPT | yes |
| F18-06 | R18 | Selected code repeated with different values | RAISE | RAISE | RAISE | RAISE | yes |
| F18-07 | R18 | Unselected code repeated with different values is recorded, not failed | ACCEPT_UNRECORDED | ACCEPT_UNRECORDED | ACCEPT | ACCEPT | yes |

45 fixtures, 0 mismatches.
