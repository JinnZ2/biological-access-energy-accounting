# biological-access-energy-accounting

A research repository for measuring the physical resource expenditure involved in sustaining biological organisms. It keeps three dimensions separate: biological requirements, the conditions that govern access to resources, and physical energy expenditure.

Governing principle (from the proposal): a comparative term is not a measurement. It identifies a measurement obligation.

## Status

| Item | Status |
|---|---|
| Biological access framework | PROPOSED |
| Institutional energy hypothesis | UNTESTED |
| Energy accounting channels E01–E08 | PROPOSED |
| Synthetic experiments BA01–BA15 | NOT_EXECUTED |
| External evidence review | NOT_PERFORMED |
| Discovery pass BAEA-001 | PASS 1 DONE (landing-page depth); see `reports/DISCOVERY_REPORT_2026-11-30.md` |
| Preregistration | DRAFT, not filed |
| BAEA-002 measurement invariance | Implemented as registers; MI01–MI13 preregistered, NOT_EXECUTED |
| Code | Register validator, one known-answer test |
| Case study petroleum_forecast_2027 (BAEA-003 to -E) | Corrective pass BAEA-003-R1 applied, awaiting independent review (PR #3, not merged); FSA11–FSA39 NOT_EXECUTED; BAEA-003-F PENDING |

2026-11-30 note: the case-study row above describes the state after R1. Corrective pass BAEA-003-R2 has since been applied on PR #3: contract v2, top-level unknown-bound contract v1, and a review package in `reports/REVIEW_PACKAGE_BAEA-003-R2/`. Status: HOLD MERGE — submitted for independent review. PR #3 is not merged. FSA11–FSA39 remain NOT_EXECUTED and BAEA-003-F remains PENDING.

2026-11-30 note (BAEA-003-R3): corrective pass BAEA-003-R3 has been applied on PR #3: contract v3, a verification event register (empty), structured acquisition checklist, and a review package in `reports/REVIEW_PACKAGE_BAEA-003-R3/`. Status: HOLD MERGE — corrective pass submitted; independent review incomplete. PR #3 is not merged. FSA11–FSA39 remain NOT_EXECUTED and BAEA-003-F remains PENDING.

This repository makes no quantitative claims yet about institutional energy expenditure, how it is distributed across populations, whether regulation works, or how pharmaceutical institutions behave.

## Contents

- [`docs/research-proposal-2026-11-30.txt`](docs/research-proposal-2026-11-30.txt): the founding proposal, committed unedited. Corrections go in dated notes beside it, not into the file itself.
- [`PROVENANCE.md`](PROVENANCE.md): who contributed what, plus the file checksum.
- [`PREREGISTRATION.md`](PREREGISTRATION.md): Stage 0 draft with open decisions O-1 to O-8.
- [`registers/`](registers/): source, boundary, denominator, transformation, unknown, exclusion, dependency, channel–layer correspondence, measurement regime and physical expenditure registers.
- [`revisions/`](revisions/): method change register.
- [`reports/`](reports/): dated discovery reports.
- [`outside-input/`](outside-input/): unedited input from other AI systems, each with its own provenance record.
- [`READING_NOTES.md`](READING_NOTES.md): dated checks and tensions found in that input.
- [`DEPENDENCIES.md`](DEPENDENCIES.md): pinned references to methodological instruments kept in other repositories.

## Scope

Covered: comparative biological access across species, institutional mediation, physiological requirements, how resource expenditure is distributed, regulatory constraints, alternative resource pathways, and thermodynamic accounting of institutional structures.

This repository is independent of [Study Aperture](https://github.com/JinnZ2/study-aperture). The investigation is kept separate from the instruments that assess its evidence.

## Checks

```
python scripts/build_source_register.py   # rebuild source register from the dated manifest
python scripts/validate_registers.py      # hygiene: no unknown-to-zero, required fields, valid classes, no dangling ids; case-study rules come from contracts/
python -m unittest discover -s tests
python -m unittest experiments/known_answer_tests/test_llnl_2024_balance.py
```
