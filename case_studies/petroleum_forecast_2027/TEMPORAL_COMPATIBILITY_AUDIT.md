# Temporal compatibility audit (BAEA-003-A §2 to §4, §7, §8)

Recorded 2026-11-30 by Perplexity Computer. Registers: `registers/TEMPORAL_PROVENANCE_REGISTER.json` (TP-001 to TP-010), `registers/CONDITION_CHANGE_REGISTER.json`, `registers/ASSUMPTION_REVALIDATION_REGISTER.json` (AR-001 to AR-007).

## Dates that are known

| Date | Event | Source |
|---|---|---|
| 2026-11-05 | STEO inputs finalized; modeling completed | STEO-2026-11-PDF p.4; Table 3a notes |
| 2026-11-10 | STEO published | [EIA STEO](https://www.eia.gov/outlooks/steo/) |
| 2026-11-11 | OPEC MOMR published | [IEF](https://www.ief.org/news/comparative-analysis-of-monthly-reports-on-the-oil-market-81) |
| 2026-11-13 | IEA OMR published; no data cutoff stated on the summary page | [IEA OMR](https://www.iea.org/reports/oil-market-report-november-2026?language=en) |
| 2026-12-08 | Next STEO | [EIA STEO](https://www.eia.gov/outlooks/steo/) |

Unknown for every consequential input: model ingestion date (U-035) and the calibration interval of the fitted relationships (U-029). These stay UNKNOWN; publication dates are not substituted. The validator rejects a record whose measurement interval equals its publication date.

## Status counts

| Register | COMPATIBLE | CONDITIONALLY_COMPATIBLE | REVALIDATION_REQUIRED | INCOMPATIBLE | UNKNOWN |
|---|---|---|---|---|---|
| Temporal provenance (10) | 1 | 1 | 4 | 0 | 4 |
| Assumption revalidation (7) | 0 | 2 | 5 | 0 | 0 |

No record is INCOMPATIBLE. That would need evidence that a measurement and the forecast interval describe different operating regimes in a way that changes the result. Such evidence has not been acquired. A status describes applicability to later months, not the accuracy of the original measurement.

## Points the audit turned up

- Revision size. Saudi September crude was first published at 8.1 and revised to 8.5 one month later (TP-002). Monthly country values are estimates that move by more than the month-to-month change they report.
- Measurement regime. Since 2026-09-28, Russian refinery throughput has no official public measurement (CC-020). Any forecast input for it after that date is an estimate of unstated method.
- Recency is not currency. The IEA report was published three days after EIA's, but its cutoff is not stated, so it cannot be ranked as more current in physical information (TP-008). Running a model more often does not add measurements (BAEA-003-A §8); FSA13 is the designed test.
- Age is not invalidity. The 2020 price-model documentation is not marked invalid for its age. It is REVALIDATION_REQUIRED because the supply-access regime changed after February 2026 (TP-007, AR-006).

## Not established

Whether the November forecast is less accurate because of post-cutoff events. Whether any assumption is wrong. Those need FSA11 to FSA14, none of which has been executed.
