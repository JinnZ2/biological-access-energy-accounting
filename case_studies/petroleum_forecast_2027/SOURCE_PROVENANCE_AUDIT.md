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
