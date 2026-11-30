# Preregistration: petroleum forecast 2027 experiments

Recorded 2026-11-30. Designs are from the BAEA-003 work order (§17). Nothing here has been executed. A change after this date needs a dated note below and an entry in `revisions/METHOD_CHANGE_REGISTER.json`.

| ID | Name (BAEA-003 §17, verbatim) | Status | Inputs available now | Blocking unknowns |
|---|---|---|---|---|
| FSA01 | Published forecast reconstruction | NOT_EXECUTED | Table-level only: the balance identity and annual aggregation are reproduced by the known-answer test. Model-level reproduction is not possible from public material: equations, coefficients, add factors and GSTOM analyst inputs are not published. The missing information is listed in `FORECAST_RECONSTRUCTION.md` (gap report) | U-029 |
| FSA02 | Historical calibration test | NOT_EXECUTED | Named regressors only (CD-001–CD-007) | U-028, U-029 |
| FSA03 | Physical dependency test | NOT_EXECUTED | No independent capacity measurement acquired | U-023, U-026, U-027 |
| FSA04 | Concurrent recovery test (synthetic) | NOT_EXECUTED | Stated recovery assumptions FA-001–FA-004 | none for the synthetic design |
| FSA05 | Inventory masking test (synthetic) | NOT_EXECUTED | Table 3a regional split | none for the synthetic design; U-024, U-031 for application |
| FSA06 | Recursive dependency test | NOT_EXECUTED | Candidate edges G-017, G-018, G-020 | all edges unmeasured |
| FSA07 | Surplus interpretation test (synthetic) | NOT_EXECUTED | Projected 2027 build of 4.05 million b/d | U-025 |
| FSA08 | Measurement regime test | NOT_EXECUTED | Price is a named regressor (CD-001, CD-002) | U-029 |
| FSA09 | Stability contribution test (synthetic) | NOT_EXECUTED | RC-001–RC-004 | none for the synthetic design |
| FSA10 | Unknown propagation test (synthetic) | NOT_EXECUTED | The validator already rejects numeric 0 in case-study registers (`tests/test_case_study_validator.py`); that tests the registers, not a forecast calculation | none |

## Acceptance rule carried from the work order

Completion of an experiment does not mean the forecast has been validated or invalidated (§20). Each result records what it does not establish.

## Dated notes
