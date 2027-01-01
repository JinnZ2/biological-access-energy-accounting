# BAEA-003-R3 fixture matrix

Executed by: Perplexity Computer (implementer; not independent). Baseline: `59238d5d5aaf2aafb7dabceb7dd147c2cf725ca7`. Corrected tree: `d59fa8124403650a8ee7c5fc298fd35109c5f43d + uncommitted changes`. Python 3.14.8.

Parts 1 and 2 give the same input to the baseline and the corrected code. In parts 3 and 4 (earlier fixtures on the current tree) the first pair of columns is the fixture as written in R2 and the second pair is the event-backed re-run; part 4 has no baseline column.

## R3 validator

| Fixture | Req | Description | Expected baseline | Observed baseline | Expected corrected | Observed corrected | Match |
|---|---|---|---|---|---|---|---|
| F21-01 | R21 | INDEPENDENTLY_VERIFIED with verified_by 'Perplexity Computer' and no verification event | PASS | PASS | FAIL | FAIL | yes |
| F21-02 | R21 | INDEPENDENTLY_VERIFIED with verified_by 'x' and no verification event | PASS | PASS | FAIL | FAIL | yes |
| F21-03 | R21 | Event declares the reviewer implemented the examined code | PASS | PASS | FAIL | FAIL | yes |
| F21-04 | R21 | Event leaves a relationship dimension UNDECLARED | PASS | PASS | FAIL | FAIL | yes |
| F21-05 | R21 | Event examined a different claim from the one the evidence record supports | PASS | PASS | FAIL | FAIL | yes |
| F21-06 | R21 | Event's preserved verification record is missing | PASS | PASS | FAIL | FAIL | yes |
| F21-07 | R21 | Event's preserved verification record does not match its sha256 | PASS | PASS | FAIL | FAIL | yes |
| F21-08 | R21 | Event's source_version sha256 differs from the manifest checksum | PASS | PASS | FAIL | FAIL | yes |
| F21-09 | R21 | Event result UNRESOLVED backing INDEPENDENTLY_VERIFIED | PASS | PASS | FAIL | FAIL | yes |
| F21-10 | R21 | Evidence verified_by differs from the event's reviewer | PASS | PASS | FAIL | FAIL | yes |
| F21-11 | R21 | Reviewer named 'Independent Reviewer' but declared as operated by the implementer | PASS | PASS | FAIL | FAIL | yes |
| F21-12 | R21 | Verification event register missing | PASS | PASS | FAIL | FAIL | yes |
| F21-13 | R21 | Acceptance: matching event with independent declarations and a preserved record | PASS | PASS | PASS | PASS | yes |
| F21-14 | R21 | Acceptance: evidence UNRESOLVED, nothing claimed | n.a. | FAIL | PASS | PASS | yes |
| F21-15 | R21 | Acceptance: evidence CHECKED_BY_IMPLEMENTER, nothing claimed | n.a. | PASS | PASS | PASS | yes |
| F21-16 | R21 | Acceptance (limit of the check): event named 'Perplexity Computer' with independent declarations passes, because names are not read and declarations are not audited | PASS | PASS | PASS | PASS | yes |
| F15-02-R3 | R15, R21 | Acceptance (F15-02 restated): different boundary labels with a documented operation and event-backed evidence | PASS | PASS | PASS | PASS | yes |
| F15-04-R3 | R15, R21 | Acceptance (F15-04 restated): spatiotemporal record, all components established on event-backed evidence | PASS | PASS | PASS | PASS | yes |
| F15-07-R3 | R15, R21 | Acceptance (F15-07 restated): different labels, nothing claimed, event-backed evidence | PASS | PASS | PASS | PASS | yes |
| F16-07-R3 | R16, R21 | Acceptance (F16-07 restated): INDEPENDENTLY_VERIFIED capacity on an event-backed record | PASS | PASS | PASS | PASS | yes |
| F22-01 | R22 | Acceptance: historical-only item (original record, no later event) | PASS | PASS | PASS | PASS | yes |
| F22-02 | R22 | Acceptance: partial acquisition recorded as PARTIALLY_ACQUIRED | PASS | PASS | PASS | PASS | yes |
| F22-03 | R22 | One component acquired, another outstanding, effective status ACQUIRED | PASS | PASS | FAIL | FAIL | yes |
| F22-04 | R22 | Acceptance: complete acquisition, every component preserved | PASS | PASS | PASS | PASS | yes |
| F22-05 | R22 | Two same-time events disagree and the effective status is not CONFLICTING_UNRESOLVED | PASS | PASS | FAIL | FAIL | yes |
| F22-06 | R22 | Acceptance: conflicting component recorded as CONFLICTING_UNRESOLVED | PASS | PASS | PASS | PASS | yes |
| F22-07 | R22 | Acceptance: unresolved item recorded as UNRESOLVED | PASS | PASS | PASS | PASS | yes |
| F22-08 | R22 | Unresolved component with effective status NOT_ACQUIRED | PASS | PASS | FAIL | FAIL | yes |
| F22-09 | R22 | Original status text overwritten with the current status | PASS | PASS | FAIL | FAIL | yes |
| F22-10 | R22 | Status change with no transition evidence | PASS | PASS | FAIL | FAIL | yes |
| F22-11 | R22 | ACQUIRED_PRESERVED component citing a web source that was not preserved | PASS | PASS | FAIL | FAIL | yes |
| F22-12 | R22 | OPEC baseline counterexample: the 59238d5 item (NOT_YET_ACQUIRED plus a PARTIAL note), no retrievable effective status | PASS | PASS | FAIL | FAIL | yes |
| F22-13 | R22 | OPEC item structured but effective status left at NOT_ACQUIRED while the appendix is preserved | PASS | PASS | FAIL | FAIL | yes |
| F22-14 | R22 | A source from the original sources list dropped from every component | PASS | PASS | FAIL | FAIL | yes |
| F22-15 | R22 | Acceptance: reclassification at the original time with a basis and evidence | PASS | PASS | PASS | PASS | yes |
| F22-16 | R22 | Reclassification without a basis | PASS | PASS | FAIL | FAIL | yes |

## R3 select_rows

| Fixture | Req | Description | Expected baseline | Observed baseline | Expected corrected | Observed corrected | Match |
|---|---|---|---|---|---|---|---|
| F20-01 | R20 | Selected repeat, SHADING declared, fill differs in one date column (declared marker conflict) | ACCEPT | ACCEPT | RAISE | RAISE | yes |
| F20-02 | R20 | Acceptance: selected repeat, SHADING declared, identical formatting | ACCEPT | ACCEPT | ACCEPT | ACCEPT | yes |
| F20-03 | R20 | Acceptance: selected repeat, SHADING declared, bold differs (a property the note gives no meaning) | ACCEPT | ACCEPT | ACCEPT | ACCEPT | yes |
| F20-04 | R20 | Selected repeat, BOLD_ITALIC declared, italic differs | ACCEPT | ACCEPT | RAISE | RAISE | yes |
| F20-05 | R20 | Selected repeat, marker UNSPECIFIED by the caller | ACCEPT | ACCEPT | RAISE | RAISE | yes |
| F20-06 | R20 | Selected repeat, SHADING declared but no formatting supplied | ACCEPT | ACCEPT | RAISE | RAISE | yes |
| F20-07 | R20 | Selected repeat, sheet note not one of the recognised phrases (UNRECOGNIZED) | ACCEPT | ACCEPT | RAISE | RAISE | yes |
| F20-08 | R20 | Acceptance: selected repeat on a sheet that declares no marker (NONE_DECLARED) | ACCEPT | ACCEPT | ACCEPT | ACCEPT | yes |
| F20-09 | R20 | Unselected repeat with a declared marker conflict is recorded, not failed | ACCEPT | ACCEPT | ACCEPT | ACCEPT | yes |

## R2 validator on current tree

| Fixture | Req | Description | Expected as written | Observed as written | Expected event-backed | Observed event-backed | Match |
|---|---|---|---|---|---|---|---|
| F15-01 | R15 | Identical boundary labels with no documented correspondence operation claim JOINTLY_COMPATIBLE | FAIL | FAIL | FAIL | FAIL | yes |
| F15-02 | R15 | Different boundary labels with a documented, independently verified correspondence operation (superseded: R21: its must-accept evidence is INDEPENDENTLY_VERIFIED with no verification event. Restated as F15-02-R3 with a backing event.) | FAIL | FAIL | PASS | PASS | yes |
| F15-03 | R15 | Operating conditions present but incompatible; capability claimed ESTABLISHED | FAIL | FAIL | FAIL | FAIL | yes |
| F15-04 | R15 | Acceptance: all components established with operations and independently verified evidence (superseded: R21: as F15-02. Restated as F15-04-R3.) | FAIL | FAIL | PASS | PASS | yes |
| F15-05 | R15 | Boundary correspondence ESTABLISHED with neither an operation nor evidence | FAIL | FAIL | FAIL | FAIL | yes |
| F15-06 | R15 | temporal_overlap declared OVERLAPPING while component intervals are disjoint | FAIL | FAIL | FAIL | FAIL | yes |
| F15-07 | R15 | Acceptance: different labels, nothing claimed, all components UNRESOLVED (superseded: R21: as F15-02. Restated as F15-07-R3.) | FAIL | FAIL | PASS | PASS | yes |
| F16-01 | R16 | Conditions SATISFIED and outcome VERIFIED_WITHIN_SCOPE on bare resolvable identifiers | FAIL | FAIL | FAIL | FAIL | yes |
| F16-02 | R16 | Evidence record resolves but DOES_NOT_SUPPORT the condition marked SATISFIED | FAIL | FAIL | FAIL | FAIL | yes |
| F16-03 | R16 | SUPPORTS with locator NOT_RECORDED | FAIL | FAIL | FAIL | FAIL | yes |
| F16-04 | R16 | ESTABLISHED on evidence checked only by the implementer | FAIL | FAIL | FAIL | FAIL | yes |
| F16-05 | R16 | OPERATIONAL capacity on a resolvable source identifier only | FAIL | FAIL | FAIL | FAIL | yes |
| F16-06 | R16 | capacity_status_verification INDEPENDENTLY_VERIFIED without an independently verified record | FAIL | FAIL | FAIL | FAIL | yes |
| F16-07 | R16 | Acceptance: INDEPENDENTLY_VERIFIED capacity with a supporting, independently verified record (superseded: R21: as F15-02. Restated as F16-07-R3.) | FAIL | FAIL | PASS | PASS | yes |
| F16-08 | R16 | SUPPORTS from a source recorded as INACCESSIBLE | FAIL | FAIL | FAIL | FAIL | yes |
| F17-01 | R17 | Malformed identifier U-05 in a structured field | FAIL | FAIL | FAIL | FAIL | yes |
| F17-02 | R17 | Lower-case identifier u-054 | FAIL | FAIL | FAIL | FAIL | yes |
| F17-03 | R17 | Object in place of a reference list | FAIL | FAIL | FAIL | FAIL | yes |
| F17-04 | R17 | Number in place of a reference (baseline rejects it only through the unrelated R01 number check, not as a reference error) | FAIL | FAIL | FAIL | FAIL | yes |
| F17-04b | R17 | Boolean in place of a reference | FAIL | FAIL | FAIL | FAIL | yes |
| F17-05 | R17 | Comma-joined string with a wrong-class reference (CC in a field typed IS) | FAIL | FAIL | FAIL | FAIL | yes |
| F17-06 | R17 | Empty source_references on a record that reports sources | FAIL | FAIL | FAIL | FAIL | yes |
| F17-07 | R17 | Record id given as a source where indirection is not permitted | FAIL | FAIL | FAIL | FAIL | yes |
| F17-08 | R17 | Lower-case source id in source_references | FAIL | FAIL | FAIL | FAIL | yes |
| F17-09 | R17 | Prose forecast_id that is neither an edition nor a declared label | FAIL | FAIL | FAIL | FAIL | yes |
| F17-10 | R17 | Empty element in a comma-joined structured string | FAIL | FAIL | FAIL | FAIL | yes |
| F17-11 | R17 | Bare string in place of an evidence list | FAIL | FAIL | FAIL | FAIL | yes |
| F17-12 | R17 | Acceptance: valid comma-joined references, prose with valid ids, permitted FA indirection (current registers) | PASS | PASS | PASS | PASS | yes |
| F19-01 | R19 | Legitimate zero bound with ESTABLISHED_ZERO_BOUND and a basis | PASS | PASS | PASS | PASS | yes |
| F19-02 | R19 | Unlabelled 0 bound | FAIL | FAIL | FAIL | FAIL | yes |
| F19-03 | R19 | Zero status with a null value (legitimate zero converted to null) | FAIL | FAIL | FAIL | FAIL | yes |
| F19-04 | R19 | Number with UNKNOWN_BOUND | FAIL | FAIL | FAIL | FAIL | yes |
| F19-05 | R19 | Unlabelled nonzero bound | FAIL | FAIL | FAIL | FAIL | yes |
| F19-06 | R19 | BELOW_DETECTION_FLOOR without a detection floor | FAIL | FAIL | FAIL | FAIL | yes |
| F19-07 | R19 | Acceptance: BELOW_DETECTION_FLOOR with a positive floor | PASS | PASS | PASS | PASS | yes |
| F19-08 | R19 | Acceptance: measured nonzero bound with basis | PASS | PASS | PASS | PASS | yes |
| F19-09 | R19 | Dependency edge with a number and quantity_status NOT_MEASURED | FAIL | FAIL | FAIL | FAIL | yes |
| F19-10 | R19 | Acceptance: baseline unknowns with null bounds and no status | PASS | PASS | PASS | PASS | yes |

## R2 select_rows on current tree

| Fixture | Req | Description | Expected baseline | Observed baseline | Expected corrected | Observed corrected | Match |
|---|---|---|---|---|---|---|---|
| F18-01 | R18 | Selected code repeated with identical values but a different description | n.a. | NOT_RUN | RAISE | RAISE | yes |
| F18-02 | R18 | Selected code repeated under a different section heading | n.a. | NOT_RUN | RAISE | RAISE | yes |
| F18-03 | R18 | Selected code repeated with a different footnote marker | n.a. | NOT_RUN | RAISE | RAISE | yes |
| F18-04 | R18 | Selected code repeated with a missing description | n.a. | NOT_RUN | RAISE | RAISE | yes |
| F18-05 | R18 | Acceptance: identical values and identical metadata (superseded: R20: the call gives no marker, so a selected repeat is now NUMERICALLY_IDENTICAL_FORMATTING_NOT_COMPARED (F20-05). Restated as F20-02.) | n.a. | NOT_RUN | RAISE | RAISE | yes |
| F18-06 | R18 | Selected code repeated with different values | n.a. | NOT_RUN | RAISE | RAISE | yes |
| F18-07 | R18 | Unselected code repeated with different values is recorded, not failed | n.a. | NOT_RUN | ACCEPT | ACCEPT | yes |

90 fixtures, 0 mismatches.
