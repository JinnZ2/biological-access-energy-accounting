# Historical capacity revalidation (BAEA-003-D §5)

Recorded 2026-11-30 by Perplexity Computer.

## Two vocabularies, two questions

The BAEA-003-E interruption register already records `operating_status`, which describes the interruption event (suspension, reduction, closure). BAEA-003-D §5 asks a different question: what state the capacity itself is in (idled, mothballed, dismantled, under restoration).

The D field is added to the existing records as `capacity_status`, with its basis and a dated revision note. The E field is unchanged. The proposed `INDUSTRIAL_CAPACITY_STATUS_REGISTER.json` is not created as a separate file, because its records would duplicate II-001 to II-019.

The two vocabularies do not map one to one:

| E operating_status | D capacity_status that it supports | Why not more |
|---|---|---|
| OPERATIONAL_SUSPENSION | TEMPORARILY_IDLED or PARTIALLY_OPERATIONAL | MOTHBALLED needs evidence of preservation |
| TEMPORARY_PRODUCTION_REDUCTION | PARTIALLY_OPERATIONAL | |
| PERMANENT_CLOSURE | UNKNOWN | An announced closure does not establish DECOMMISSIONED or DISMANTLED |
| NO_INTERRUPTION_DOCUMENTED | UNKNOWN | Absence of a report is not OPERATIONAL |

## Results (19 records)

| capacity_status | Records |
|---|---|
| PARTIALLY_OPERATIONAL | II-001, II-002, II-005, II-007 |
| TEMPORARILY_IDLED | II-004, II-008 |
| UNDER_RESTORATION | II-017, II-018 |
| OPERATIONAL | II-014 |
| UNKNOWN | II-003, II-006, II-009 to II-013, II-015, II-016, II-019 |

None is recorded as MOTHBALLED, REPURPOSED, DECOMMISSIONED or DISMANTLED. The evidence acquired does not reach that level of detail.

## What restarts show

- Some curtailed capacity has been recovered. Spain's San Ciprián smelter returned to full operation in April 2026, and an Iceland smelter restored a second potline ([Alulink](https://www.alulinking.com/news/1145.html)).
- Restarts are slow and conditional:
  - A Missouri smelter of 263,000 t/yr, idled in 2016, restarted in 2018 and closed in early 2024, plans to restart one 75,000 t/yr potline by the end of 2026.
  - Slovakia's 75,000 t/yr restart depends on a power contract and on EU approval of carbon-cost compensation. The remaining 100,000 t/yr depends on conditions after 2030 ([Reuters](https://www.reuters.com/commentary/reuters-open-interest/aluminium-supply-shock-revives-long-idled-western-smelters-2026-07-09)).
- The same source says Europe has lost around half of its primary aluminium smelting capacity since 2022. It does not separate what is recoverable from what is not (U-056).

These cases support D §5: higher demand and prices did not restore capacity immediately, and restart depended on named physical and institutional conditions. They are not a measured restart interval.
