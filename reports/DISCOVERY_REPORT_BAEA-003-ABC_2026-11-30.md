# Discovery report: BAEA-003-A, -B, -C and -E (2026-11-30)

Prepared by Perplexity Computer from the work orders preserved in `outside-input/2026-11-30-gpt-work-order-BAEA-003-{A,B,C,E}/`. The file name is the one already cited by those provenance files and by MC-006. It now covers -E as well (MC-007). BAEA-003-D has not been received, so its requirements are not applied and FSA26-FSA32 are unassigned. No experiment has been executed. Nothing here validates or invalidates the 2027 forecast.

## Observations (sourced, dated)

- Saudi September 2026 crude moved from 8.1 to 8.5 mb/d between the October and November STEO vintages (TP-002, `evidence/derived/steo_regional_series.json`, reproducible from the preserved workbooks).
- After the EIA input cutoff of 2026-11-05, Saudi authorities confirmed one strike, on 2026-11-26, that suspended some refinery operations. Other claimed attacks were not confirmed (CC-030 to CC-034). The register separates claims from confirmations.
- Since 2026-09-28, Russian refinery data has no official public measurement (CC-020).
- The IEA's "80%" share of 2027 demand growth has a stated denominator, interval and condition (PU-002). It is not transferred to EIA or OPEC.
- Twelve of 16 industrial records document an interruption (II-). Two document capability loss: European chemical and ethylene closures, and the multi-year helium repair. The rest are suspensions of unestablished permanence.
- Deferral of refinery turnarounds is reported (SC-001, MA-005). The claim of about 1.5 mb/d delayed globally is a second-hand figure from unnamed consultants.

## Derivations

- 19% of 1.62 Mt/yr is about 0.31 Mt/yr (II-001).
- 80% of about 2 mb/d is roughly 1.6 mb/d, from rounded inputs (PU-002).
- Temporal status counts: TP has 1 compatible, 1 conditionally compatible, 4 revalidation required and 4 unknown. AR has 5 revalidation required and 2 conditionally compatible. No record is INCOMPATIBLE.

## Estimates

No estimates are entered. Third-party Russian refinery-run figures are recorded as reported estimates of unstated method, not as measurements.

## Unknowns

U-032 to U-051 cover regional paths and revisions, the 80% correspondence, reconstruction demand, chemical grade and allocation, capacity on a common basis, the permanence of suspensions, maintenance product grades, component delivery intervals, accumulation, personnel, forecast treatment of maintenance, and the helium effect on fabrication. None is entered as zero.

## Structure added

- Registers: 13 new case-study registers and candidate edges G-021 to G-029.
- Tests: the validator enforces the vocabularies, aggregate-only detail and the joint-condition completion rule, with 19 unit tests.
- Data checks: a known-answer test for the regional revisions, and a CI check that the extraction is reproducible.

## 2026-11-30 note: BAEA-003-D

D was received after this report was written and has been implemented (MC-008):
- Spatiotemporal capability register ST-001 to ST-016.
- Metallurgical register MT-001 to MT-012.
- A capacity_status field on II- records, and II-017 to II-019.
- U-052 to U-060, G-030 to G-034, and FSA26 to FSA32, which are NOT_EXECUTED.

Observations:
- 2025 shipbuilding orders: China 63%, Korea 21%, Japan about 5%. These are commitments, not capacity.
- 2025 machine-tool value: China 36%, Germany 13%. These are monetary values only.
- Europe has lost around half of its primary aluminium capacity since 2022. Two restarts are under way, and both are conditional.

The statement above that D had not been received describes the state when the report was written.
