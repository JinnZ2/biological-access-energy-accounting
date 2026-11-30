# Pending work orders

| Work order | Received | Preserved at | Status | Blocking condition |
|---|---|---|---|---|
| BAEA-003-D | not received | n.a. | MISSING | Referenced by BAEA-003-E; FSA26–FSA32 unassigned |
| BAEA-003-F | 2026-11-30 | `outside-input/2026-11-30-gpt-work-order-BAEA-003-F/` | PENDING, not started | "do not begin execution until the preceding work orders are completed" (verbatim) |

BAEA-003-F scope, summarized from the work order and not yet implemented: an assumed-service continuity register covering infrastructure, biological access, computation and connectivity. For each service a forecast assumes stays continuously available, it records the measured operating interval, calibration interval, last-valid conditions and sustaining physical conditions. It separates physical availability from usable service, and physical housing availability from housing accessibility to the workforce. It records no motive or intent, separates measured instability from hypothetical vulnerability, and preserves independent findings.

Before implementing, reconcile it with the existing `INDUSTRIAL_STABILITY_REGISTER.json`, `RECOVERY_CONDITION_REGISTER.json`, `TEMPORAL_PROVENANCE_REGISTER.json` and `SERVICE_COMPLETION_REGISTER.json` so that no duplicate records are created.
