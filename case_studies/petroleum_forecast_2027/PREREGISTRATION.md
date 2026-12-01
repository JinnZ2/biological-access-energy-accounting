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
| FSA11 | Temporal incompatibility test (BAEA-003-A §9) | NOT_EXECUTED | TEMPORAL_PROVENANCE_REGISTER statuses | none for the synthetic design |
| FSA12 | Condition-triggered expiration test (BAEA-003-A §9) | NOT_EXECUTED | CC-001 to CC-034 dated against the 2026-11-05 cutoff | none for the synthetic design |
| FSA13 | Computational latency test (BAEA-003-A §9) | NOT_EXECUTED | none | none for the synthetic design |
| FSA14 | Regional forecast revision test (BAEA-003-A §9) | NOT_EXECUTED | Oct and Nov vintages (`evidence/derived/steo_regional_series.json`); needs the 2026-12-08 vintage | U-032, U-033, U-034, U-036, U-037 |
| FSA15 | Feedstock-to-component correspondence (BAEA-003-B §9) | NOT_EXECUTED | PU-002 | U-038, U-041 |
| FSA16 | Mineral-to-functional-material correspondence (BAEA-003-B §9) | NOT_EXECUTED | RE-001 to RE-009 | U-042 |
| FSA17 | Reconstruction demand separation (BAEA-003-B §9) | NOT_EXECUTED | PU-001 to PU-003 categories | U-040 |
| FSA18 | Concurrent material recovery (BAEA-003-B §9) | NOT_EXECUTED | none | none for the synthetic design |
| FSA19 | Suppressed consumption test (BAEA-003-B §9) | NOT_EXECUTED | none | none for the synthetic design |
| FSA20 | Chemical allocation correspondence (BAEA-003-C §10) | NOT_EXECUTED | PETROLEUM_UTILIZATION_REGISTER | U-043 |
| FSA21 | Chemical grade correspondence (BAEA-003-C §10) | NOT_EXECUTED | CI-001 to CI-018 (grades UNKNOWN) | U-043 |
| FSA22 | Transformation sequencing (BAEA-003-C §10) | NOT_EXECUTED | `RECOVERY_SEQUENCE_METHOD.md` | none for the synthetic design |
| FSA23 | Intermediate inventory masking (BAEA-003-C §10) | NOT_EXECUTED | `RECOVERY_SEQUENCE_METHOD.md` | none for the synthetic design |
| FSA24 | Concurrent recovery compatibility (BAEA-003-C §10) | NOT_EXECUTED | `RECOVERY_SEQUENCE_METHOD.md` | none for the synthetic design |
| FSA25 | Historical allocation revalidation (BAEA-003-C §10) | NOT_EXECUTED | none | U-043 |
| FSA26 | Geographic aggregation test (BAEA-003-D §11) | NOT_EXECUTED | none | none for the synthetic design |
| FSA27 | Manufacturing specialization test (BAEA-003-D §11) | NOT_EXECUTED | ST-005, ST-006 | U-052, U-060 |
| FSA28 | Historical capacity persistence test (BAEA-003-D §11) | NOT_EXECUTED | II- capacity_status | U-056 |
| FSA29 | Transportation replacement test (BAEA-003-D §11) | NOT_EXECUTED | ST-001 to ST-004 | U-054, U-055 |
| FSA30 | Recursive manufacturing recovery test (BAEA-003-D §11) | NOT_EXECUTED | G-030 | none for the synthetic design |
| FSA31 | Concurrent industrial restoration test (BAEA-003-D §11) | NOT_EXECUTED | none | U-059 |
| FSA32 | Functional substitution test (BAEA-003-D §11) | NOT_EXECUTED | MT- specification fields | U-057 |
| FSA33 | Contractor availability versus completion (BAEA-003-E §12) | NOT_EXECUTED | SERVICE_COMPLETION_REGISTER joint-condition rule | U-049 |
| FSA34 | Specialty product substitution (BAEA-003-E §12) | NOT_EXECUTED | SM-001 to SM-019 | U-046 |
| FSA35 | Maintenance accumulation (BAEA-003-E §12) | NOT_EXECUTED | MA-001 to MA-007 | U-048 |
| FSA36 | Temporal service compatibility (BAEA-003-E §12) | NOT_EXECUTED | none | U-047 |
| FSA37 | Recursive maintenance correspondence (BAEA-003-E §12) | NOT_EXECUTED | G-029 | none for the synthetic design |
| FSA38 | Production loss versus capability loss (BAEA-003-E §12) | NOT_EXECUTED | II-001 to II-016 | U-045 |
| FSA39 | Joint service sufficiency (BAEA-003-E §12) | NOT_EXECUTED | none | none for the synthetic design |

## Acceptance rule carried from the work order

Completion of an experiment does not mean the forecast has been validated or invalidated (§20). Each result records what it does not establish.

## Dated notes

- 2026-11-30 (Perplexity Computer, from work orders BAEA-003-A, -B, -C and -E in `outside-input/`): Added FSA11–FSA25 and FSA33–FSA39. The names are verbatim from those work orders, and each row cites its section. All are NOT_EXECUTED. FSA26–FSA32 are unassigned because BAEA-003-D has not been received. The FSA01–FSA10 rows are unchanged.
- 2026-11-30, later (Perplexity Computer, work order BAEA-003-D, MC-008): BAEA-003-D was received. The row that read "FSA26–FSA32 | Unassigned (BAEA-003-D not received)" is replaced by FSA26–FSA32, with names taken verbatim from D §11. All are NOT_EXECUTED.
- 2026-11-30, later (Perplexity Computer, corrective work order BAEA-003-R1 §5, MC-009): FSA11 to FSA39 remain NOT_EXECUTED. The corrective pass changed validation software, extraction checks and register metadata only. Passing CI is a software check: it does not execute any experiment and does not establish forecast validity, recovery feasibility or industrial availability. Fixtures used by the new regression tests are synthetic.
- 2026-11-30, later (Perplexity Computer, corrective work order BAEA-003-R2, MC-010): FSA11 to FSA39 remain NOT_EXECUTED. R2 changed validation contracts, validator checks, duplicate-series recording and register metadata. No experiment was run, and no physical measurement was added or inferred. The R2 synthetic fixtures are software regression cases, not FSA experiments.
