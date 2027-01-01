# Corrections to REVIEW.md (2026-11-30, BAEA-003-R3 corrective pass)

Written by Perplexity Computer during the corrective pass. `REVIEW.md` is Perplexity's read-only R20 check made before implementation. It is kept as written, and its checksum in `SHA256SUMS` is unchanged. Each correction below names the passage it corrects. The work order itself (`WORK_ORDER_BAEA-003-R3.txt`) is not corrected here.

## C-1. 3etab declares shading, not bold/italics

REVIEW.md item 2 lists "3atab and 3etab" under the bold/italic note. That is wrong for 3etab. The preserved inspection output (`case_studies/petroleum_forecast_2027/evidence/derived/inspections/r20_duplicate_row_formatting.json`) records the 3etab note as "historical data with no shading; estimates and forecasts are shaded gray". The regenerated `steo_regional_series.json` records `declared_break_marker: SHADING` for 3etab in every vintage. Only 3atab uses the bold/italic note.

As a result:

- "On 3atab and 3etab ... the stated bold/italic convention is not carried by the formatting" holds for 3atab only.
- On 3etab, the gray fill is the marker the sheet's own note names. It corresponds to the source-defined meaning directly, not by analogy.
- The UNRESOLVED at the end of item 2 applies to 3atab only. There, the note names bold/italics, yet every series row is bold in all 72 months and no value cell is italic. The gray fill is also present, but the note does not name it.
- Item 3's statement that bold differs only for papr_opecplus, copr_opecplus and COPRPUS is unaffected.

## C-2. Sixteen checklist items, not seventeen

The R21/R22 section says "all 17 checklist statuses are free text". `SOURCE_MANIFEST.json` `acquisition_checklist_section_2` has 16 items, now ACQ-01 to ACQ-16.

## C-3. OPEC is not the only inconsistent checklist item

The R21/R22 section says the OPEC item is the only one whose status contradicts its own `sources` list. As worded, that narrow statement holds: no other item's status is contradicted by an entry in its own list. But it implied OPEC was the only inconsistency, and R3 asks for all checklist records to be inspected. That inspection found further items whose free-text status, sources list and the rest of the manifest do not agree:

- ACQ-02 Historical revisions: the status says all eleven 2026 workbooks were acquired. The sources list names only STEO-2026-01-XLSX of those (plus STEO-2026-10-PDF). All eleven are preserved in the manifest.
- ACQ-03 EIA Handbook: the status is ACQUIRED, qualified as the index and six modules. The preserved index links 38 PDF documents, and the sources list holds only HB-INDEX. The item is reclassified PARTIALLY_ACQUIRED.
- ACQ-06 Regression equations: the status is NOT_OBTAINED, but the text says documents name the independent variables, which is partial content, and those documents are not recorded. The item is reclassified UNRESOLVED.
- ACQ-12 Refinery throughput: the status cites "Nov text p.10" (STEO-2026-11-PDF), which is not in the sources list.
- ACQ-14 Alternative scenarios: the sources list holds the searched source, not an acquired one. REVIEW.md already noted this role mix.
- ACQ-15 IEA: the status is NOT_YET_ACQUIRED, although IEA-OMR-2026-11 was declared as read on the web, not preserved, at 9115cca. The checklist was not updated then.

Each item now carries status events, an effective status, components and outstanding requirements. The original `status` and `sources` are unchanged. See `case_studies/petroleum_forecast_2027/scripts/migrations/BAEA-003-R3_migrate.py`. These classifications were made by the implementer and are not independent.
