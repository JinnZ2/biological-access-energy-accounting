# Pending work orders

| Work order | Received | Preserved at | Status | Blocking condition |
|---|---|---|---|---|
| BAEA-003-D | 2026-11-30 (after E and F) | `outside-input/2026-11-30-gpt-work-order-BAEA-003-D/` | IMPLEMENTED (registers and documents; experiments NOT_EXECUTED), MC-008 | none (this row previously read MISSING) |
| BAEA-003-F | 2026-11-30: short version (screenshot), then full text | `outside-input/2026-11-30-gpt-work-order-BAEA-003-F/` | PENDING, not started | §1: preceding work orders (now BAEA-003 to -E, including D) must reach "their documented completion or review boundaries" (verbatim); the originator decides when that is met |

2026-11-30 note (BAEA-003-R1 §6): BAEA-003-F stays PENDING until the corrected A to E baseline (PR #3 after the R1 corrective commit) is independently reviewed and merged. The table row above is kept as written. The reconciliation notes below are kept unchanged. The separate fallback, reconstructive capability and regenerative mentorship research project is not part of this PR.

## BAEA-003-F: Regional Reconstruction, Assumed Externalities and Coupled Service Continuity

Scope, summarized and not implemented:
- A four-stage regional reconstruction: 2023 reference, 2024–2025 changes, 2026 measured conditions, 2027 EIA projection.
- A boundary audit of assumed services.
- Infrastructure, biological and workforce continuity, economic access, and computation and connectivity.
- Regenerative continuity.
- Proposed layers L01–L10.
- Two proposed registers.
- Experiments FSA40–FSA48.

FSA40–FSA48 are not yet entered in `PREREGISTRATION.md`. They will be added as NOT_EXECUTED when F begins.

## Reconciliation to do before implementation (§14, §18)

These are checks to make, not decisions.

- **Layer labels.** `registers/ENERGY_CHANNEL_LAYER_CORRESPONDENCE_REGISTER.json` already uses "L5" and "L7" to name layer structures (for example L7-v1, layers A, B, ...). F's L01–L10 could be mistaken for those. One option is to record F's layers as a separately versioned structure, for example a hypothetical "CL-F-v1", to be decided at implementation.
- **Assumed-service fields.** Overlaps exist with these registers:
  - `INDUSTRIAL_STABILITY_REGISTER.json` and `RECOVERY_CONDITION_REGISTER.json` (stability and recovery conditions)
  - `TEMPORAL_PROVENANCE_REGISTER.json` and `ASSUMPTION_REVALIDATION_REGISTER.json` (measurement interval, temporal_compatibility, expiry)
  - `SERVICE_COMPLETION_REGISTER.json` and `MAINTENANCE_ACCUMULATION_REGISTER.json` (maintenance requirements)
  - `SPATIOTEMPORAL_CAPABILITY_REGISTER.json` (BAEA-003-D: current verified capacity, correspondences, expiry)
  - `registers/BOUNDARY_REGISTER.json` and `registers/EXCLUSION_REGISTER.json` (reporting boundary, §5)
  
  Use pointers where those records already hold the relationship.
- **Regional reconstruction.** `evidence/derived/steo_regional_series.json` already holds the 2026–2027 STEO regional series. The 2023 to 2025 stages need new sources (EIA international, UNIDO, Eurostat).
- **Money.** Economic access conditions go in their own domain. They are not converted to energy (§8, BAEA-002 §11).

2026-11-30 note (BAEA-003-R2 §7): BAEA-003-F stays PENDING. R2 did not start it, and the fallback, reconstructive capability and regenerative mentorship project stays outside PR #3.
