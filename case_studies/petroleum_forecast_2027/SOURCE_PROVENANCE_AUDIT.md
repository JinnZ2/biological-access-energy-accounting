# Source provenance audit (BAEA-003-R1 R11)

2026-11-30, Perplexity Computer. Scope: every source referenced by the 19 case-study registers at the corrective commit. This audit classifies sources; it does not verify their content.

## Classes

| Class | Where recorded | Count |
|---|---|---|
| Preserved original evidence | `SOURCE_MANIFEST.json` entries with `preserved_file`; bytes in `evidence/original/`, checked against `evidence/original/SHA256SUMS` by CI and by the validator | 20 manifest entries (11 STEO workbooks, 2 STEO PDFs, 6 handbook PDFs and the handbook index page) |
| Independently reproducible extraction | `evidence/derived/` files, regenerated from preserved originals by the extraction job and compared byte for byte; checksums in `evidence/derived/SHA256SUMS`, environment in `BUILD_ENVIRONMENT.json` | 2 files |
| Unpreserved web sources | `web_sources` in registers, `preservation: UNPRESERVED_WEB`, `preserved_copy: false` | 55 |
| of which primary publications | `reporting_level: PRIMARY` | 16 |
| of which third-party copies of a primary publication | `reporting_level: THIRD_PARTY_COPY_OF_PRIMARY` | 2 (UNCTAD Review of Maritime Transport 2025 from a dgma.gov.in mirror; OPEC MOMR November 2026 from a poder360.com.br copy) |
| of which secondary reporting | `reporting_level: SECONDARY_REPORTING` | 37 |
| Published estimates and forecasts, model estimates | `content_class` PUBLISHED_ESTIMATES_AND_FORECASTS or MODEL_ESTIMATE | 6 |
| Unverified claims | every web source carries `independent_verification: NOT_INDEPENDENTLY_VERIFIED`; no web source has been cross-checked against its primary in this case study | 55 |

The counts are recomputed from the registers; the validator requires each web source to carry all four fields with values from the contract vocabularies.

## Retrieval dates are not observation dates

`retrieval_date` on a web source is when Perplexity Computer read the page. It is never used as a physical measurement date. Measurement timing is recorded only in TEMPORAL_PROVENANCE `physical_measurement_interval` with its `measurement_interval_basis_class` (SOURCE_STATED, SOURCE_STATED_SECONDARY, INFERRED or UNKNOWN), or in register `measurement_interval` fields, many of which are UNKNOWN.

## Unresolved source conflicts (not averaged)

| Quantity | Values | Where | Status |
|---|---|---|---|
| 2026 VLCC newbuilding orders | 217 (Signal Group) and 164 (Allied Shipbroking), both via ShipUniverse | ST-002 `construction_commitments` | Both kept; counting rules differ or are unstated |
| 2025 machine-tool production value | EUR 76.1 billion (VDW) and USD 86.0 billion for 54 countries (Gardner, via MA-online) | ST-005 | Different currency and country boundary; not converted or reconciled. Neither is a physical capability measure (U-060) |
| Russia refinery runs, late October to November 2026 | About 400,000 t/d at the low point and above 500,000 t/d for November (two unnamed sources, CC-021); 2.6-2.7 million b/d (Rystad, CC-022) | CC-021, CC-022 | Different methods and intervals; official data restricted since 2026-09-28 (CC-020) |
| Russia crude production, October 2026 | 8.73 million b/d (IEA) and 8.781 (EIA November vintage) | CC-023 | Kept separately; no reconciliation attempted |
| Saudi Arabia September 2026 crude | 8.1 million b/d (EIA October vintage) and 8.5 (November vintage) | TP record for Saudi Arabia | This is a revision between vintages of one source, not a conflict between sources; both vintages kept |

## Open items

- `EAM-2026-11-25` (INDUSTRIAL_INTERRUPTION, `https://enterpriseam.com/infrastructure/issues/idle-hands/`) and `ENTERPRISEAM-2026-11-25` (SPATIOTEMPORAL, a dated article URL) may be the same EnterpriseAM issue reached by two URLs. The URLs differ, so they are not merged. UNRESOLVED.
- OPEC MOMR figures are recorded from IEF's comparative summary (`OPEC-MOMR-2026-11`, secondary) and a third-party PDF copy (`OPEC-MOMR-2026-11-COPY`). OPEC's own page was not preserved. UNRESOLVED.
- No web page is preserved as bytes. A page that changes or disappears cannot be rechecked from this repository.

## Note 2026-11-30 (BAEA-003-R2 R11, §4)

Perplexity Computer. Additions only; the text above is unchanged.

- OPEC primary source, now partly preserved. OPEC's report page (https://www.opec.org/monthly-oil-market-report.html) links the November 2026 appendix tables. The workbook was downloaded on 2026-11-30 (HTTP 200, 148,865 bytes). It is preserved as `evidence/original/opec_momr/momr-appendix-november-2026.xlsx`, with manifest id `OPEC-MOMR-2026-11-APPENDIX-XLSX` and sha256 `680a02cd…b5402` in `evidence/original/SHA256SUMS`.
  - Publisher: OPEC Secretariat. Publication date: 2026-11-11, from the OPEC release calendar.
  - Locator: Table 11-1, row "Total world", columns 2026 and 2027.
  - Values: world oil demand of 105.7206560093503 mb/d (2026) and 108.27554177043297 mb/d (2027). The year-on-year change is 2.554885761082673 mb/d.
  - Units and definition: mb/d as defined in the table. The definition of demand is OPEC's own and is not EIA's.
  - Agreement: these values match the secondary figures already recorded in PU-003 and TP-009 (105.72, 108.28, +2.55). PU-003 and TP-009 now carry evidence records with status SUPPORTS and CHECKED_BY_IMPLEMENTER, which means they are not independently verified.
  - Not preserved: the full report PDF (https://momr.opec.org/pdf-download/ returned HTTP 403). Narrative, revision and regional text still rest on the IEF summary (`OPEC-MOMR-2026-11`) and the third-party copy (`OPEC-MOMR-2026-11-COPY`). Both remain registered.
  - Status of the open item above: PARTIALLY RESOLVED.
- EnterpriseAM. `EAM-2026-11-25` is the issue page and `ENTERPRISEAM-2026-11-25` is the dated article. Both were read on 2026-11-30 and carry the same passages on Gulf repair docks. They are linked with a reciprocal `corresponds_to` and are not merged. Each register keeps its own declaration, and the validator checks that the link is reciprocal. The link records what the two pages show (the same passages at two URLs). It does not record which URL is canonical. Status of the open item above: CORRESPONDENCE RECORDED; CANONICAL URL UNRESOLVED.
- Conflicts still kept unaveraged: VLCC orders 217 vs 164; machine-tool production EUR 76.1 bn (VDW) vs USD 86.0 bn (Gardner); Russia runs CC-021 vs CC-022; Russia October crude 8.73 (IEA) vs 8.781 (EIA). No methodological basis for choosing one value was found, so none was chosen.
- Repeated EIA series rows (R18). Rows that repeat a series code in the same sheet are now recorded with locators and metadata in `duplicate_series_rows`, whether selected or not. All four repeats are classified VERIFIED_DUPLICATE: `papr_world` and `patc_world` (selected), and `papr_opecplus` and `copr_opecplus` (not selected). 4atab `COPRPUS` repeats at rows 6 and 19, but no extraction script reads 4atab. It is observed only and does not enter any derived file.
- Still unresolved: no web page is preserved as bytes, and no web source other than OPEC has been cross-checked against its primary.

## Note 2026-12-31 (WO-MOMRPULL1)

Perplexity Computer. The text above is unchanged; this note records what changed after it.

- The four OPEC files held under `evidence/original/opec_momr/` (the November 2026 report PDF and appendix workbook, the December 2026 report PDF and appendix workbook) were removed on 2026-12-31 by the owner's decision, pending OPEC's answer to a permissions request sent the same day through the General Inquiries form on opec.org, the only channel the site offers. The note above stays as written: it records the state at 2026-11-30, when the workbook was held.
- The figures stay, with their citations: world demand 105.72 (2026) and 108.28 (2027) mb/d, +2.55, in PU-003 and TP-009. Wherever an OPEC figure is stated, the words now also say that the OPEC Secretariat is the copyright holder, as the report's page-2 notice asks. The checksums of the files as held stay recorded in the manifest entries' `sha256`; the files stay readable in the git history (59238d5, 8bb9c12). Web sources at OPEC's own delivery URLs record where the documents remain reachable (`OPEC-MOMR-2026-11-APPENDIX-SITE` and the other three in `CONDITION_CHANGE_REGISTER.json`).
- The reading that governs this split (the grant covers the information, the reservation covers the documents) is recorded in `READING_NOTES.md`, dated 2026-12-31, with the clause 6(iii) line: a permissions request sent through the only channel OPEC's site offers, if unanswered, makes the written-consent requirement unmeetable rather than refused.
