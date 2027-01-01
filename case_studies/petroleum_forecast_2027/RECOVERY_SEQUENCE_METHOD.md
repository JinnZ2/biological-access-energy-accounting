# Recovery sequence method (BAEA-003-C §6, §8; FSA22 to FSA24)

Recorded 2026-11-30 by Perplexity Computer. This file is a method. It does not prescribe a recovery sequence, and none is universal (§6).

## Representation

A recovery is a set of transformations. Each one declares:

- its inputs (energy, chemical, material, equipment, personnel) with the grade it requires;
- its prerequisites, meaning other transformations whose output it needs;
- a duration interval, in days, with lower and upper bounds where sourced and otherwise UNKNOWN;
- the inventory it can draw on, with a start quantity and a minimum operating level.

A schedule is feasible only if, at every time step, every running transformation's inputs are available at the required grade and every prerequisite has finished. Aggregate sufficiency over the whole period does not establish feasibility at each step (FSA22).

## Rules

- When output is drawn from inventory, the record says so. That output is not counted as replenishment capacity (§8; FSA23).
- Historical allocation coefficients are carried only with a temporal compatibility status (FSA25).
- Unknown durations stay UNKNOWN. They are not replaced by a historical average.

## Where experiments run

FSA22 to FSA24 use synthetic fixtures only, in `experiments/synthetic_fixtures/` once an experiment is executed. No real facility sequence is modeled (BAEA-003-C §11, BAEA-003 §13).

## Status

NOT_EXECUTED. No fixtures have been written yet.
