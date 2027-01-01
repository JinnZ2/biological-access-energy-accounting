# Forecast reconstruction, gap report and boundary comparison

Forecast: EIA STEO November 2026 (`STEO-2026-11-PDF`, `STEO-2026-11-XLSX`). Recorded 2026-11-30 by Perplexity Computer.
Page numbers are PDF page indices. Every figure below is either copied from a preserved source (observation), computed from preserved files by `scripts/reconstruct_steo_balance.py` (derivation), or marked UNKNOWN.

## 1. What the balance is

Table 3a (PDF p.35; workbook sheet `3atab`) has three blocks, all in million barrels per day:

| Block | Rows | Definition as published |
|---|---|---|
| Production ("supply") | total liquids, crude oil, other liquids, by region | Note (a): includes crude oil, lease condensate, natural gas plant liquids, other liquids, refinery processing gain and other unaccounted-for liquids. Delineation between crude oil and other liquids may be inconsistent across countries |
| Consumption ("demand") | OECD, non-OECD | Note (c): OECD is "petroleum product supplied"; non-OECD is "apparent consumption", including internal consumption, refinery fuel and loss, and bunkering |
| Inventory net withdrawals ("surplus" when negative) | World, United States, Other OECD, Other inventory draws and balance | No definition of the last row was found (U-024) |

Identity (derivation, every month 2025–2027): world consumption − world production = world net withdrawals, maximum residual below 1e-7 in all eleven 2026 vintages. World net withdrawals = U.S. + Other OECD + Other inventory draws and balance, maximum residual below 1e-8.

The "surplus" in the report is therefore the world net-withdrawal row with a negative sign. It is an accounting difference between two separately estimated totals. 69% of the 2027 value sits in a row whose composition is not documented.

## 2. Reconstruction (FSA01 at table level)

Annual values are day-weighted means of monthly values. That aggregation reproduces every published annual figure checked; a simple mean does not (2027 world net withdrawals: −4.034 simple vs −4.05 published). Checked in `experiments/known_answer_tests/test_steo_nov2026_balance.py`.

| Million b/d | 2025 | 2026 | 2027 |
|---|---|---|---|
| World production | 106.29 | 101.69 | 108.40 |
| World consumption | 104.41 | 102.38 | 104.35 |
| World net withdrawals | −1.88 | 0.69 | −4.05 |
| United States | −0.20 | 0.65 | −0.49 |
| Other OECD | −0.10 | 0.06 | −0.75 |
| Other inventory draws and balance | −1.58 | −0.02 | −2.81 |

Derivation: the U.S. row equals Table 4a SPR + commercial crude + product net withdrawals (residual below 1e-4). So the U.S. row includes the Strategic Petroleum Reserve. Whether Other OECD includes government or agency stocks is not stated.

What this reproduction does not show: that any input, equation or judgment is correct. It reproduces arithmetic on published outputs only.

## 3. Gap report (what blocks model-level reproduction)

| Missing | Evidence it exists | Register |
|---|---|---|
| GSTOM equations and coefficients | HB-OVERVIEW says GSTOM documentation will be released separately; the Handbook index retrieved 2026-11-30 lists no market-balance document | U-029, CD-003 |
| Add-factor values | HB-OVERVIEW: add factors are kept in an Eviews database | U-029, CD-006 |
| Analyst assessments of country supply | HB-INTL-SUPPLY: output "mainly based on analysts' assessment" | FA-008 |
| Calibration windows | Not found in retrieved documents. That is not evidence that none exist (BAEA-003 §4) | U-029 |
| External inputs (Oxford Economics GDP, S&P Global U.S. macro, Vortexa, Refinitiv) | Named in HB-CRUDE-PRICE and the November text; values are commercial | FA-010 |
| Definition of "Other inventory draws and balance" | Not found | U-024 |
| Historical/forecast break month | Table notes say the break is shown by shading; cell fills in the workbook were not used as evidence | open |

## 4. Work-order §3 categories

| Category | Represented separately in Table 3a? | Where it is, if anywhere |
|---|---|---|
| Crude oil | Yes (row `copr_*`) | may include condensate for some countries (U-030) |
| Condensates | No | inside crude or other liquids, country-dependent |
| Natural gas liquids | No | inside "other liquids" |
| Biofuels | No | inside "other liquids"; separate U.S. tables only |
| Other liquid fuels | Yes, as an aggregate | |
| Refinery processing gain | No (world); yes for U.S. in Table 4a | inside "other liquids" |
| Petroleum consumption | Yes, two definitions (see §5) | |
| Commercial inventory change | U.S. only (Table 4a) | |
| Strategic reserve change | U.S. only (Table 4a); included in the U.S. 3a row | |
| Unaccounted-for quantities | Not separately; production includes "other unaccounted-for liquids" | |
| Statistical balancing adjustments | Not separately; "Other inventory draws and balance" may contain them | U-024 |

| §3 physical distinction | Represented? |
|---|---|
| Produced petroleum | Yes (production rows) |
| Transportable petroleum | No |
| Refinable petroleum | No |
| Refined products | Not in Table 3a |
| Inventory accumulation | As an accounting difference only |
| Economically expressed demand | Consumption rows are reported or estimated disappearance, not demand at a price |
| Petroleum available at the point of consumption | No |

## 5. Measurement boundary comparison

- OECD consumption (product supplied) and non-OECD consumption (apparent consumption, including refinery fuel and loss, and bunkering) are different measurements added into one world total.
- Production includes refinery processing gain, a volume increase in refining, and "other unaccounted-for liquids". Neither is extraction.
- Every row is volumetric. Crude, NGLs, ethanol and processing gain have different energy content per barrel. Table 3a gives no energy conversion. None is applied here (BAEA-002; Decision O-9).
- Independent comparison (IEA Oil Market Report, OPEC Monthly Oil Market Report): not yet acquired (FSA10 blocked).
