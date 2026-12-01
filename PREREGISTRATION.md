# Preregistration (Stage 0) — DRAFT, not filed

Status: DRAFT. Perplexity Computer assembled this draft from the founding proposal (`docs/research-proposal-2026-11-30.txt`) and work order BAEA-001 (`outside-input/2026-11-30-gpt-work-order-BAEA-001/`). It is not a research contract until the project originator accepts it. Accepting it means changing this status line and recording the change in `revisions/`. Wording here does not supersede either source document.

## Research question (proposal §20)

How much of the physical resource expenditure involved in sustaining biological organisms is attributable to each of: physiological processes; resource acquisition and transformation; environmental constraints; institutional mediation; maintenance of access eligibility; enforcement; incentive structures; evidence-producing systems; additional consumption; and expenditure displaced onto other systems? The distinctions are kept separate and are not ranked against one another.

## Hypotheses (proposal §7, originator)

- H1: For substantial portions of the human population, the energy spent maintaining institutional access and mediation may exceed the energy spent directly satisfying biological requirements. Status: UNTESTED.
- H2: Discretionary and institutionally mediated energy expenditure is concentrated unevenly across economic strata. Status: UNTESTED.
- The discovery phase (BAEA-001) does not test H1 or H2.

## Open decisions for the originator

These are blank by design. Filling them in is the originator's decision, not a default.

| # | Decision | Why it matters | Current state |
|---|---|---|---|
| O-1 | Population(s) that "substantial portions" refers to | Sets the denominator for H1 | Undeclared |
| O-2 | Geographic and jurisdictional scope (S01 agencies, S11 rules) | U-006, U-014 | Undeclared |
| O-3 | Observation interval | Determines which source editions qualify | Undeclared |
| O-4 | Primary-energy convention (captured energy vs other) | T-006, U-002 | Undeclared |
| O-5 | Shared-infrastructure allocation method(s) to test | Work order §11; no default | Undeclared |
| O-6 | How E01–E08 (proposal) map onto Layers A–G (work order) | The two decompositions do not yet correspond | Undeclared |
| O-7 | Whether and how S12 operational records will be supplied | U-007 | Undeclared |
| O-8 | Acceptance criteria for a measurement to be graded VALID | §12 status fields | Undeclared |
| O-10 | Where detailed dependency and vulnerability work is kept, given this repository is public (BAEA-003 §13 asks for it to be isolated) | Until decided, only aggregate public-source material is recorded anywhere in this repository | Undeclared |

## Fixed rules carried from the sources

- A comparative term creates a measurement obligation (proposal §1, §12).
- Money is not substituted for energy (proposal §5). Emissions are not converted to energy without a documented physical model (work order §6).
- Unknowns are null, never 0. A bound is not a measurement (work order §10). Enforced by `scripts/validate_registers.py`.
- Evidence basis, measurement validity and investigation outcome stay as separate fields (work order §12).
- Dissipated energy is not classified as avoidable without a specified alternative and a measured comparison (proposal §15).

## Revision procedure

A change to this file after acceptance needs a dated entry in `revisions/METHOD_CHANGE_REGISTER.json` (not yet created) that states what changed, who changed it, and why.

## Dated notes

- 2026-11-30 (Perplexity Computer, from BAEA-002 accepted by the originator): O-6 now has a direction. The energy channels and the dependency layers are kept as separate structures, joined by a many-to-many correspondence register with no one-to-one mapping (`registers/ENERGY_CHANNEL_LAYER_CORRESPONDENCE_REGISTER.json`). How shared expenditure is divided among channels is still open (U-019, O-5). Added fixed rules:
  - A common denominator needs demonstrated consistency across the conditions compared.
  - A physical unit on a model output does not give it measurement provenance.
  - A change in representation is not a change in the physical system.
  - Money is evidence category B and is never a physical denominator.
- 2026-11-30 (Perplexity Computer): Added O-9, how to classify a conversion that is numerically exact but is used as an accounting convention. Example: EIA counts wind, solar, hydro and geothermal electricity as primary energy at 3,412 Btu/kWh (T-006). ChatGPT's three types (exact, empirical, model-derived) do not separate the two layers. T-006 stays UNRESOLVED until the originator decides whether to add a convention type or handle it some other way.
- 2026-11-30 (Perplexity Computer, recording the originator's Decision O-9, `decisions/O-9_2026-11-30.md`): O-9 is decided. There are four transformation classes, T01 exact, T02 empirical, T03 model-derived and T04 convention. The constant and its application are classified separately. Added fixed rule: exact arithmetic does not confer physical validity on an accounting convention.
- 2026-11-30 (Perplexity Computer, from work order BAEA-003, `outside-input/2026-11-30-gpt-work-order-BAEA-003/`): Added the case study `case_studies/petroleum_forecast_2027/` with its own preregistration of FSA01–FSA10 (all NOT_EXECUTED). Added O-10. Added fixed rules:
  - No probability without a documented statistical basis; the validator rejects probability fields in case-study registers.
  - Case-study registers record aggregate conditions only.
  - Freight rates and insurance costs are not physical transport measurements.
- 2026-11-30 (Perplexity Computer, from work orders BAEA-003-A, -B, -C and -E, MC-006 and MC-007): Added fixed rules:
  - A publication date is not a measurement interval (BAEA-003-A).
  - Claimed events and confirmed events are recorded separately.
  - Allocation of petroleum to uses lives in one register (`PETROLEUM_UTILIZATION_REGISTER.json`) for both BAEA-003-B and -C.
  - A service is not FUNCTIONAL_OPERATION_VERIFIED unless every joint condition is SATISFIED; the validator enforces this (BAEA-003-E §5).
  - Contracts, purchase orders and continued production are not evidence of completed maintenance.
  BAEA-003-D has not been received and none of its requirements are applied.
- 2026-11-30 (Perplexity Computer, work order BAEA-003-D, MC-008): Added fixed rules:
  - Functional availability requires all five correspondences (resource, transformation, geographic, temporal, functional) to be SATISFIED; the validator enforces this.
  - Order books and expenditure are not completed capacity.
  - An announced closure does not establish DECOMMISSIONED or DISMANTLED, and no report of interruption does not establish OPERATIONAL.
  The earlier note that BAEA-003-D was not received describes the state at that time.
