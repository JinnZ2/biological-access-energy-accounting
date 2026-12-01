# Check of R20 at 59238d5 (before any implementation change)

Checked 2026-11-30 by Perplexity Computer at `59238d5d5aaf2aafb7dabceb7dd147c2cf725ca7`, on the preserved workbooks. This check was made by the implementer and is not independent. The scripts are in `case_studies/petroleum_forecast_2027/scripts/inspections/`. Their output is in `evidence/derived/inspections/`, which needs openpyxl.

## R20 — HELD as a scope defect; no real-data instance

1. **Comparison scope (code).** Both extraction scripts open the workbooks with `openpyxl.load_workbook(..., read_only=True, data_only=True)` and pass value rows to `steo_common.select_rows`. Formatting never reaches the comparison. `DUPLICATE_COMPARISON_SCOPE` states that formatting, comments and hidden rows are not compared. Even so, the label is the unqualified `VERIFIED_DUPLICATE`, which reads as wider than the comparison actually made. Finding HELD.
2. **Source-defined meaning of formatting.** Each of the five sheets states the break in its own note:
   - 3ctab, 3dtab and 4atab: "historical data with no shading; estimates and forecasts are shaded gray".
   - 3atab and 3etab: "historical data printed in bold; estimates and forecasts in italics".

   In every vintage the gray fill (theme 0, tint -0.05) starts at the release month and runs to 2027-12. In jan26 it covers 2026-01 to 2027-12 (24 months); in nov26 it covers 2026-11 to 2027-12 (14 months). This matches the shading convention. On 3atab and 3etab no value cell is italic, and the series rows are bold across all 72 months, forecasts included. So on those two sheets the stated bold/italic convention is not carried by the formatting. The same gray fill is present there too, but those sheets' own note does not name shading as the marker. Shading on 3atab and 3etab therefore corresponds to the source-defined meaning only by analogy with the other sheets. UNRESOLVED.
3. **Can classifications differ between otherwise identical rows?** In principle, yes. In the preserved files, they do not. Across all 4 repeated selected or recorded codes and 4atab `COPRPUS`, in all 11 vintages (55 sheet-code pairs), fill, italic, number format, hidden status and comments are identical between occurrences, month by month. Bold differs between occurrences of `papr_opecplus`, `copr_opecplus` and `COPRPUS`: one row is bold and the other is not, across all 72 months. Those sheets name shading, not bold, as the marker, and a whole-row bold covering history and forecast alike does not mark a break. No source-defined temporal meaning is assigned to that difference.
4. **Synthetic known-answer fixture.** `r20_synthetic_fixture.py` builds two rows that are identical in values, description and heading. The only difference is that one is gray from 2026-11 and the other from 2026-07, so their temporal classification differs for 2026-07 to 2026-10. The current `select_rows` returns `VERIFIED_DUPLICATE`. The difference is not detected.
5. **Counterexample to the stated risk.** None in real data. The rows the derived files select (`papr_world`, `patc_world`) have identical formatting in every vintage, so no derived value rests on rows with different temporal classification.

## Perplexity misread found during this check

The R1 dated correction in the `extract_regional_series.py` docstring says gray shading "covers only the 2026 months from the release month onward and none of 2027". That is wrong. The fill runs from the release month to 2027-12 in every vintage. The R1 read probably compared `fgColor.rgb`, which theme colours do not carry. That cause is not established. The docstring will get a dated note beside the R1 sentence in the corrective pass; it is not edited now, because implementation awaits authorization.

## R21 and R22

The baseline counterexamples for R21 and R22 are recorded in `outside-input/2026-11-30-gpt-review-BAEA-003-R2/REVIEW.md` and are not repeated here. Preliminary inventory for R22: all 17 checklist statuses are free text. Some lists in `sources` hold sources that were acquired. Others hold sources that were searched without result: "Alternative scenarios ... NOT_FOUND" lists `STEO-2026-11-PDF`. The OPEC item is the only one whose status contradicts its own `sources` list.
