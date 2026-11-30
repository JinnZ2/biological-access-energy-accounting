# Discovery report — BAEA-001, pass 1 (2026-11-30)

Author: Perplexity Computer, carrying out work order BAEA-001 on the originator's instruction. This report does not test the institutional energy hypothesis (H1) or the distribution hypothesis (H2).

## Bottom line

The research structure now exists and can be inspected. It is shallow: 49 candidate sources were each read at landing-page level only, a dependency map with 13 relations holds no quantities, and one known-answer exercise passes. The most consequential finding is that a widely used source, the LLNL energy flow chart, does not measure its "energy services" versus "rejected energy" split. It derives that split from fixed efficiency assumptions.

## Work order §14 status

| Step | Task | Status | Where |
|---|---|---|---|
| 1 | Inspect and preserve repository | DONE. Proposal untouched; PR #1 (ChatGPT notes) still open; this branch stacks on it | — |
| 2 | Preregistration and source-register structure | DONE (draft only, not filed) | `PREREGISTRATION.md`, `registers/SOURCE_REGISTER.json` |
| 3 | Investigate S01–S12 | PARTIAL. 49 sources across S01–S11, landing pages only; S12 has no sources (needs originator records, U-007) | `registers/SOURCE_REGISTER.json` |
| 4 | Datasets, versions, documentation, methods | PARTIAL. Versions found for 20 of 49; methods mostly not on landing pages | same |
| 5 | Original units, boundaries, exclusions | PARTIAL. Units stated for 16 of 49, boundaries for 19 of 49, licensing for 10 of 49 | `registers/BOUNDARY_REGISTER.json` |
| 6 | Direct measurement vs model-derived | PARTIAL. Stated on page for 22 of 49 (1 direct, 6 model-derived, 9 mixed, 4 compiled statistics, 2 normative text); 27 not stated | `production_type_stated_on_page` |
| 7 | Denominator compatibility matrix | INITIAL. 12 pairs, each graded on two separate axes: unit class and boundary class | `registers/DENOMINATOR_REGISTER.json` |
| 8 | Map enabling infrastructure and external dependencies | INITIAL. 13 relations across Layers A–G, all `quantity: null` | `registers/ENERGY_DEPENDENCY_REGISTER.json` |
| 9 | Register missing, inaccessible, incompatible measurements | DONE for this pass. 16 unknowns, 6 exclusions | `registers/UNKNOWN_REGISTER.json`, `registers/EXCLUSION_REGISTER.json` |
| 10 | Quantities for a known-answer exercise | DONE. KAT-LLNL-2024, 7 checks pass | `experiments/known_answer_tests/` |
| 11 | Preserve unresolved differences between sources | INITIAL. Not tested pairwise yet (U-002, U-004) | `registers/DENOMINATOR_REGISTER.json` |
| 12 | Dated discovery report | This file | — |

## Findings

1. **LLNL's services/rejected split is assumed, not measured.** The 2024 chart footnote states: "End use efficiency is estimated as 65% for the residential sector, 65% for the commercial sector, 49% for the industrial sector, and 21% for the transportation sector" ([LLNL 2024 chart](https://flowcharts.llnl.gov/sites/flowcharts/files/2026-08/energy-2024-united-states.pdf)). Test 6 of KAT-LLNL-2024 reproduces every sector's "energy services" value as input × that constant, to within rounding. Any claim built on the 62.27 quads of "rejected energy" inherits those four constants (T-004, U-003). The proposal's rule against treating dissipated energy as avoidable waste (§15) applies directly.
2. **LLNL and EIA SEDS are not independent.** The chart states "Data is based on DOE/EIA SEDS (2026)." Agreement between them is not corroboration (P-002).
3. **Primary energy depends on a convention.** The same chart reports noncombustible renewable electricity using EIA's captured-energy approach at 3,412 Btu/kWh, which replaced the earlier fossil-fuel-equivalency approach. Primary-energy totals therefore move with a convention choice, not only with physical flows (T-006, U-002).
4. **Input-output sources allocate by money.** EXIOBASE is a multi-regional environmentally extended input-output table ([EXIOBASE](https://exiobase.eu/about-exiobase/)), so its supply-chain energy follows monetary transactions (T-005). Eora, OECD ICIO, WIOD and USEEIO are the same family. This is the tension already recorded in `READING_NOTES.md` for the ChatGPT notes.
5. **Unit-compatible is not boundary-compatible.** Doubly-labelled-water energy expenditure and national energy balances both convert to joules, but one is an organism-level boundary and the other a national commercial-commodity boundary. Metabolism is not a node in the LLNL chart (P-008, X-002). The matrix therefore grades unit and boundary compatibility separately.
6. **Institutional mediation (E04–E06) has no direct source yet.** Single-organization disclosures exist (for example the ECB Environmental Statement, which covers its "buildings and day-to-day operations"). No source located in this pass measures administration, enforcement, lobbying or marketing energy at population scale (U-008, U-009, U-010).
7. **Financed emissions are not operational energy.** The PCAF standard attributes client emissions to lenders and investors. It does not measure a financial institution's own energy use (X-005).

## Known-answer exercise KAT-LLNL-2024

Input: the 2024 chart's values transcribed into `evidence/original_measurements/llnl_us_energy_flow_2024.json`. The checks, at a tolerance of ±0.02 quad for the chart's independent rounding:

- Sources sum to 94.6.
- Services sum to 32.34.
- Rejected energy sums to 62.27.
- Electricity generation: 32.77 − 19.21 = 13.56, which equals the four sector deliveries.
- Each sector closes: input = services + rejected.
- Services = input × stated efficiency.
- Total = services + rejected.

Passing establishes only that the transcription and the chart's arithmetic are internally consistent. It does not establish physical truth. Conversion to SI (quad → J, NIST factor 1.055 056 × 10¹⁸, [NIST SP 811 B.8](https://www.nist.gov/pml/special-publication-811/nist-guide-si-appendix-b-conversion-factors/nist-guide-si-appendix-b8)) is registered but held until the Btu variant is confirmed (U-001).

## Completion criteria (work order §15)

| Criterion | State |
|---|---|
| Populated candidate source register | Exists; landing-page depth |
| Initial energy dependency map | Exists; relations only |
| Source-boundary comparison | Exists; 30 of 49 boundaries not stated on page |
| Denominator compatibility matrix | Exists; 12 pairs |
| Initial unknown register | Exists; 16 entries |
| Excluded and externalized flows register | Exists; 6 entries |
| Further measurement obligations | Unknown register plus dependency-map edges |
| Reproducible retrieval and transformation record | Partial. The manifest and build script reproduce the register; page snapshots and checksums were not saved |

On this reading the first accumulation phase is not complete. The structure is in place, but source depth and the retrieval record fall short of §8.

## Limits of this pass

- Source fields were extracted by an LLM from one fetched page per source, instructed to use only that page's text. They were not verified field by field. Each record is marked `LANDING_PAGE_ONLY` and `NOT_ASSESSED`.
- Searches were restricted to each candidate's own domain, so no independent or critical literature about these sources was sought.
- Three search hits missed their target (S01-e, S05-c, S06-d); the register notes each one.
- Not created yet, from the proposed structure in work order §13: TERMINOLOGY.md, METHODOLOGY.md, RESEARCH_STAGES.md, the assumption, incentive, infrastructure, ecological-contribution, financial-transfer, contradiction and uncertainty registers, the `maps/` and `reviews/` folders, and `revisions/`. Each was left out because there was no content yet, not because it was rejected.

## Proposed next investigations

1. Dataset-level audit of the sources with the most n.a. fields, starting with the S01 energy balances and S04 building surveys (U-016).
2. Resolve U-001, U-002 and U-004 so national balances can be compared in joules.
3. Search for measured sector end-use efficiency or exergy studies to test T-004 (U-003).
4. Find a source for rail energy (U-012) and measured energy per volume for water and wastewater (U-013).
5. Originator decisions O-1 to O-8 in `PREREGISTRATION.md`.

## Addendum, 2026-11-30 — after BAEA-002

Perplexity Computer implemented BAEA-002 §11; see `revisions/METHOD_CHANGE_REGISTER.json` (MC-001). The pass-1 findings above are unchanged.

- Sources were classified into evidence categories: 27 of 49 provisionally, 22 left NOT_CLASSIFIED. No source was removed.
- Five measurement regimes were registered.
- 13 channel–layer correspondences were registered, 5 of them illustrative.
- MI01–MI13 have expected outcomes and fail conditions registered before any fixture exists. None has been executed.
