# OPEC Monthly Oil Market Report, December 2026: dated acquisition attempt

2026-12-31 CT. Written by Claude (Anthropic family, self-report). For BAEA-003, which is on PR 3's branch, still open. This folder adds files only and changes nothing there.

```text
OPEC's PDF                 NOT HELD    refused by this session's network before it reached OPEC
OPEC's appendix workbook   NOT HELD    same
December's figures         READ IN SECONDARY REPORTS, one origin, no page preserved
register rows changed      none
```

The refusal was ours. It says nothing about whether OPEC's download answers now. Only a session that can reach `momr.opec.org` and `www.opec.org` can say that.

## What December changes

OPEC's own numbers barely moved. What moved is how row U-039 reads.

```text
mb/d                     2025        2026        2027
OPEC                     105.5       105.6       108.2
IEA                      104.9       102.2       104.4
EIA                      104.8       102.5       104.4
OPEC above IEA             0.6         3.4         3.8
OPEC above EIA             0.7         3.1         3.8
                        before      the gap opens, then widens
```

Source for the table: the International Energy Forum's (IEF) December comparison, one decimal. The gaps are DERIVED.

U-039 files the whole 2026 gap as a boundary difference: definitions and coverage not reconciled. In 2025 the same agencies sat 0.6 to 0.7 apart. So most of the 2026 gap is not a fixed offset. It opens in the forecast year, when OPEC has demand rising 0.1 and the IEA and EIA have it falling 2.7 and 2.3. The November files already held show the same shape against EIA: 1.13 apart in 2025, 3.34 in 2026. If a definition difference stays about the same size from year to year (an assumption, not checked), matching definitions could close only the smaller part. What opened the rest is not settled here.

The 3.4 is a gap between demand **levels**. The gap between the two 2026 **growth** figures is 2.8.

## Row by row

Every December OPEC value below is from secondary reports. OBSERVED means read there, not read in OPEC's file.

| Row | November, as filed | December | Tag | What it changes |
|---|---|---|---|---|
| PU-003, headline | 105.72 (2026), 108.28 (2027), +2.55 | 105.64, 108.20, +2.55 | OBSERVED; differences DERIVED | Both levels 0.08 lower. The 2027 rise is the same. 2026 growth goes from 0.18 to 0.12 |
| PU-003, consumption definition | OPEC about 3.3 above EIA and IEA | 3.4 above IEA, 3.1 above EIA | DERIVED | One number no longer serves for both |
| PU-003, geographic distribution | represented, not transcribed | OECD 46.05, non-OECD 59.59 (2026) | OBSERVED; differences DERIVED | 0.05 and 0.03 lower, which add to the 0.08 |
| TP-009 | 108.28, +2.55, published 2026-11-11 | 108.20, +2.55, published 2026-12-14 | OBSERVED | A second vintage of the same quantity |
| U-039 | 105.72 against about 102.3 to 102.4 | 105.6 against 102.2 (IEA) and 102.5 (EIA) | DERIVED | See above. PROPOSED: split the row into a 2025 base part and a forecast-year part. It stays UNRESOLVED |
| `MATERIAL_RECOVERY_CORRESPONDENCE.md`, "about 3.3 mb/d above the other two" | 3.3 | 3.4 and 3.1 | DERIVED | Same as PU-003. The IEA 80% share still isn't carried over to OPEC |
| `REGIONAL_FORECAST_COMPARISON.md`, Russia crude, October | 8.67 | 8.71; November 8.49 | OBSERVED | October is 0.04 higher (DERIVED). November falls 0.218 |
| Same table, Saudi crude, October | not transcribed | see below | VOID in the row | The file's own rule holds OPEC country values back until OPEC's report is preserved |
| `TEMPORAL_COMPATIBILITY_AUDIT.md`, dates | 2026-11-11 | 2026-12-14 | OBSERVED | One more dated line |
| ACQ-16 | PARTIALLY_ACQUIRED | no change | DERIVED | Its declared scope is the November report. December can't close it |

### Saudi Arabia: two bases that move opposite ways

```text
mb/d                     October     November    change
secondary sources          9.19        9.50      +0.31
direct communication      10.56        9.30      -1.26
```

OBSERVED in two or more secondary reports for each line. When this row is filled it needs the basis written beside the number. Nothing here says why they differ.

## Rows I could not match

All VOID, because the secondary reports don't carry them and OPEC's file isn't held:

- **PU-003**, the other 13 categories (sector, product, feedstock, transport, maintenance, inventory and the rest).
- **Regional table**: Saudi September crude, the Saudi path after October, Russia's 2027 liquids.
- **`INDUSTRIAL_CAPABILITY_AND_MAINTENANCE.md`**, the OPEC column of the representation table.
- **CI-001 to CI-018**, "not represented in EIA, IEA or OPEC oil balances".
- **U-058** and the OPEC tables that `CHEMICAL_MEASUREMENT_GAP_REPORT.md` asks for.
- **CC-006 to CC-010**, the Saudi events after EIA's cutoff. A monthly total doesn't show what an event did.

Not OPEC's to fill, so not attempted: PU-001, PU-002 and FSA14, which need the December EIA and IEA editions, and the registers that describe EIA's own assumptions about OPEC.

## How R22 is used

R22 is BAEA-003's rule for acquisition states: the original status is kept, each change is a dated event, and one file in hand can't mark an item ACQUIRED. It lives on PR 3's branch, not on main. `acquisition_item.json` is a proposed item in that form. ACQ-17 is the next free number there today. It was tested against PR 3's validator on a scratch copy and is not added to the manifest.

Once a session holds the two files, they go in `evidence/original/opec_momr/` with their checksums, as a new ACQUISITION event.

## Check

`python3 recompute.py --check` reruns each difference from `figures.json`. It checks arithmetic, not whether a figure matches OPEC.

| Number | Value |
|---|---|
| PU-003 2026 level, December minus November | -0.08 |
| PU-003/TP-009 2027 level, December minus November | -0.08 |
| 2026 growth, December minus November | -0.06 |
| 2027 growth, December minus November | 0.00 |
| implied 2025 level, December | 105.52 |
| OECD 2026, December minus November | -0.05 |
| non-OECD 2026, December minus November | -0.03 |
| OECD 2027, December | 46.59 |
| non-OECD 2027, December | 61.60 |
| OPEC minus IEA, 2025, December | 0.6 |
| OPEC minus IEA, 2026, December | 3.4 |
| OPEC minus IEA, 2027, December | 3.8 |
| OPEC minus EIA, 2025, December | 0.7 |
| OPEC minus EIA, 2026, December | 3.1 |
| OPEC minus EIA, 2027, December | 3.8 |
| OPEC minus EIA, 2025, November | 1.13 |
| OPEC minus EIA, 2026, November | 3.34 |
| Russia October, implied by December | 8.706 |
| Russia October, December minus November | 0.04 |
| Saudi October, secondary sources | 9.194 |
| Saudi change, direct communication | -1.26 |
| Saudi October, direct minus secondary | 1.37 |
| Saudi November, direct minus secondary | -0.20 |

The 2025 level implied by December is within rounding of November's 105.54, so the history behind OPEC's forecast moved little. EIA's 2025 level went from 104.41 to 104.8, which is why its 2025 gap narrowed.

## Not checked

- Any figure against OPEC's report.
- The secondary pages word for word: they were read through a tool that summarizes a stored copy.
- OPEC's reuse terms. They should be read before the PDF goes into a public repository.

## Falsifier

OPEC's December Table 11-1 showing 2026 or 2027 world demand other than 105.64 or 108.20 after rounding, or 2025 levels in the three agencies' own December files that sit as far apart as 2026's.
