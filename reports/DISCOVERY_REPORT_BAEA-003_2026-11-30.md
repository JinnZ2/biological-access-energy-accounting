# Discovery report — BAEA-003 phase 1, petroleum forecast 2027

Date: 2026-11-30. Prepared by Perplexity Computer under work order BAEA-003 (`outside-input/2026-11-30-gpt-work-order-BAEA-003/`).
Scope: §19 steps 1–13. No forecast is validated or invalidated. No probability is assigned. Aggregate public sources only (open decision O-10).

## Observations (copied from preserved sources)

- EIA STEO November 2026 projects 2027 world production 108.40, consumption 104.35 and net withdrawals −4.05 million b/d (STEO-2026-11-PDF p.35).
- Modeling and analysis were completed 2026-11-05 (Table 3a notes); inputs finalized 2026-11-05 (p.4); release 2026-11-10.
- EIA assumes most Middle East production outside Iran returns to pre-conflict averages by end of 2Q27, Iran exports stay constrained, and export workarounds continue (p.3, p.7). The October vintage did not exclude Iran (STEO-2026-10-PDF p.7).
- Table 1 shut-ins: estimated 2.5 million b/d in October 2026, peak 10.9 in May; forecast 2.52 (4Q26), 1.90 (1H27), 1.30 (2H27) (p.6).
- "EIA does not forecast unplanned liquid fuels production outages" (p.20). HB-INTL-SUPPLY: "We do not publish a disruptions forecast"; ongoing disruptions continue "unless otherwise verified".
- HB-CRUDE-PRICE (2020): "no reliable measure for global oil inventories is available".
- HB-OVERVIEW (2020): equations re-estimated yearly; prior relationships "often lose their forecasting significance"; GSTOM documentation to be released separately. The Handbook index retrieved 2026-11-30 lists no market-balance document.
- U.S. commercial crude inventories 410 million barrels end-October 2026 (p.3). Deferred 2026 maintenance named as a downside risk to 2027 refining (p.10).

## Derivations (computed from preserved files; reproducible in CI)

- The world balance identity holds every month in all eleven 2026 vintages (residual < 1e-7).
- Published annual values are day-weighted monthly means (known-answer test).
- 2.81 of the 4.05 million b/d 2027 build (69%) is in "Other inventory draws and balance". The January vintage put 85% there.
- The 2027 build across vintages: Jan 2.09, Feb 2.68, Mar 3.00, Apr 3.31, May 3.86, Jun 3.99, Jul 5.03, Aug 4.78, Sep 4.90, Oct 4.91, Nov 4.05 million b/d.
- The U.S. net-withdrawal row includes the Strategic Petroleum Reserve.

## Estimates (made by others, recorded as such)

- Shut-in volumes and production capacity are EIA estimates from third-party sources, not direct measurements (FA-004, IS-003).
- GSTOM country supply is "mainly based on analysts' assessment" (FA-008).

## Unknowns added

U-022 to U-031 (top-level `registers/UNKNOWN_REGISTER.json`): shut-in vs disruption categories, post-disruption capacity, residual-row composition, storage for the build, export-route capacity, international refining and deferred maintenance, current demand method, calibration and add factors, condensate boundary, minimum operating inventory.

## Completion criteria (§20)

| Criterion | Status |
|---|---|
| Versioned source manifest | Done (`SOURCE_MANIFEST.json`, SHA-256 checked in CI) |
| Reconstruction or gap report | Table-level reconstruction done; model-level gap report in `FORECAST_RECONSTRUCTION.md` |
| Assumption register | FA-001–FA-018 |
| Calibration register | CD-001–CD-007, all UNDETERMINED |
| Linked physical dependency map | Candidate edges G-014–G-020, no quantities |
| Measurement boundary comparison | `FORECAST_RECONSTRUCTION.md` §5; IEA and OPEC not yet acquired |
| Unknowns register | U-022–U-031 |
| Recovery conditions list | RC-001–RC-004 |
| Observed / modeled / hypothetical distinction | `evidence_basis` field, validator-checked vocabulary |
