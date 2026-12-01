# Independent review package: BAEA-003-R2 (2026-11-30)

Prepared by Perplexity Computer under work order BAEA-003-R2 §5. **Status: HOLD MERGE — submitted for independent review.** PR #3 is not merged.

Every result in this package was produced by the implementer and is not independent. The last section is left blank for an independent reviewer.

> Note 2026-11-30 (BAEA-003-R3, Perplexity Computer): this package describes the tree at 59238d5 and is kept as written. On later trees, `python scripts/run_fixture_matrix.py` no longer matches its R2 expectations for F15-02, F15-04, F15-07, F16-07 and F18-05, because R3 supersedes them (R21 needs verification events; R20 needs a declared marker). Use `python scripts/run_fixture_matrix_r3.py`, which re-runs every R2 fixture as written and event-backed. See `reports/REVIEW_PACKAGE_BAEA-003-R3/README.md`.

## Commits

| Role | Commit |
|---|---|
| A–E baseline before corrective passes | `8dfed608856bdd31336bc789357a9e0863c920f6` |
| R1 corrective commit (R2's reviewed commit) | `482a87e4625a945370faa55aed3cace4749b0cc2` |
| R2 corrective commit | The commit on `case-study/BAEA-003` that adds this file; the hash is recorded in the PR #3 description |

## Files changed since 482a87e

Run `git diff --stat 482a87e <R2 commit>` to list them. There are 45 changed files, plus this README. Grouped:

- Contracts: `contracts/BAEA-003_VALIDATION_CONTRACT_v2.json` is new and derived from v1. `contracts/derivations/build_v2_from_v1.py`, `contracts/UNKNOWN_BOUND_SEMANTICS_v1.json` and `contracts/CHANGELOG.md` are new. v1 is unchanged.
- Validator: `scripts/validate_registers.py`.
- Extraction: `steo_common.py`, plus the `source_file` parameter threaded through `extract_regional_series.py` and `reconstruct_steo_balance.py`.
- Registers (additions only, via `scripts/migrations/BAEA-003-R2_migrate.py`): ST, SC, II, PU, TP, RC and AR, plus `SOURCE_MANIFEST.json`.
- Evidence: the OPEC appendix workbook (new original), the original and derived `SHA256SUMS`, both derived JSON files and `BUILD_ENVIRONMENT.json`.
- Tests: `tests/fixtures_r2.py`, `tests/test_r2_regressions.py` and `scripts/run_fixture_matrix.py` are new. `tests/harness.py` gains an optional validator path. In `tests/test_r1_regressions.py`, 8 tests are skipped as SUPERSEDED; their bodies are unchanged.
- CI: `.github/workflows/checks.yml`.
- Documents: dated notes only, in the audits, READMEs, PREREGISTRATION, PENDING_WORK_ORDERS and READING_NOTES. `revisions/METHOD_CHANGE_REGISTER.json` gains MC-010. The work order is preserved with provenance, the review and checksums, and this package is added.

## R01–R19 disposition matrix

R01–R09 were corrected in R1, and R2 keeps them. Where R2 changes one, the change is stated.

| Item | Disposition | Evidence |
|---|---|---|
| R01 zero vs unknown | CORRECTED (R1), kept | `test_r1_regressions` zero tests still pass |
| R02 self-defining requirements | CORRECTED (R1), kept. Contract is now v2 | `build_v2_from_v1.py --check`; v1 hash unchanged |
| R03 temporal provenance | CORRECTED (R1), kept | R1 tests |
| R04 identifier integrity | CORRECTED (R1), extended by R17 | F17-* |
| R05 evidence vs structure | CORRECTED (R1), tightened by R16 | F16-* |
| R06 joint compatibility | CORRECTED (R1), tightened by R15 | F15-* |
| R07 annual completeness | CORRECTED (R1), kept | R1 extraction tests; annual values unchanged |
| R08 extraction integrity | CORRECTED (R1), extended by R18 | F18-* |
| R09 reproducibility | CORRECTED (R1), kept; CI gains R2 checks | `checks.yml` |
| R10 required structure | CORRECTED (R1); contract tests moved to v2 | `ContractVersioning` tests |
| R11 evidence provenance | PARTIAL. OPEC appendix preserved, which confirms PU-003 and TP-009; OPEC PDF returned 403; EnterpriseAM pair linked, not merged; conflicts unaveraged | `SOURCE_PROVENANCE_AUDIT.md` note 2026-11-30 |
| R12 register correspondence | RECONCILED. The II-007 / II-018 framing was a misreading and is withdrawn; four other candidate pairs were classified; none consolidated. II-018 inside II-019's "half" is UNRESOLVED | `REGISTER_CORRESPONDENCE_AUDIT.md` note 2026-11-30 |
| R13 unknown preservation | CORRECTED (R1), kept; top-level bounds via R19 | F19-10 |
| R14 attribution | OPEN, correctly. D §13 and F §19 are UNRESOLVED pending the originator | `ATTRIBUTION.md` note 2026-11-30 |
| R15 boundary and condition compatibility | CORRECTED | F15-01…07 |
| R16 evidence-to-claim correspondence | CORRECTED structurally. Semantic support is UNRESOLVED or CHECKED_BY_IMPLEMENTER until independently verified | F16-01…08 |
| R17 reference integrity | CORRECTED, with three type-contract questions submitted (V-4, V-5, V-7) | F17-01…12, F17-04b |
| R18 duplicate series metadata | CORRECTED within the stated comparison scope | F18-01…07; `DerivedDuplicates` test |
| R19 top-level zero and unknown semantics | CORRECTED. No baseline record changed | F19-01…10 |

The finding-by-finding check at 482a87e, with line references and the F17-04 partial counterexample, is in `outside-input/2026-11-30-gpt-corrective-work-order-BAEA-003-R2/REVIEW.md`.

## Regression fixtures

`FIXTURE_MATRIX.md` and `FIXTURE_MATRIX.json` hold 45 fixtures:

- 38 for the validator and 7 for extraction.
- 11 of them are cases the corrected code must accept, which guard against over-rejection: F15-02, F15-04, F15-07, F16-07, F17-12, F19-01, F19-07, F19-08, F19-10, F18-05 and F18-07.

Each fixture states its expected baseline and corrected outcomes. The runner executes each one against the 482a87e code, taken with `git show`, and against the corrected code. Result: 0 mismatches.

Thirteen fixtures show NOT_RUN for the baseline because they use fields the baseline schema does not have. Each of those defects also has at least one fixture that does run at baseline.

## Commands for independent execution

Validation needs the standard library only. Extraction needs the pinned openpyxl.

```
git clone https://github.com/JinnZ2/biological-access-energy-accounting && cd biological-access-energy-accounting
git checkout case-study/BAEA-003
python scripts/build_source_register.py && git diff --exit-code registers/SOURCE_REGISTER.json
(cd case_studies/petroleum_forecast_2027/evidence/original && sha256sum -c SHA256SUMS)
(cd case_studies/petroleum_forecast_2027/evidence/derived && sha256sum -c SHA256SUMS)
for d in outside-input/*/; do [ -f "$d/SHA256SUMS" ] && (cd "$d" && sha256sum -c SHA256SUMS); done
python scripts/validate_registers.py
python contracts/derivations/build_v2_from_v1.py --check
python case_studies/petroleum_forecast_2027/scripts/migrations/BAEA-003-R2_migrate.py --check
python -m unittest discover -s tests -v
python scripts/run_fixture_matrix.py --out /tmp/fixture_matrix     # needs full history (482a87e)
python -m unittest experiments/known_answer_tests/test_llnl_2024_balance.py
python -m unittest case_studies/petroleum_forecast_2027/experiments/known_answer_tests/test_steo_nov2026_derived_annuals.py
python -m unittest case_studies/petroleum_forecast_2027/experiments/known_answer_tests/test_steo_regional_revisions.py
pip install -r requirements-extract.txt
python case_studies/petroleum_forecast_2027/scripts/reconstruct_steo_balance.py
python case_studies/petroleum_forecast_2027/scripts/extract_regional_series.py
git diff --exit-code case_studies/petroleum_forecast_2027/evidence/derived/
python case_studies/petroleum_forecast_2027/scripts/record_build_environment.py --check
python -m unittest case_studies/petroleum_forecast_2027/experiments/known_answer_tests/test_steo_nov2026_balance.py
```

## Runtime and dependencies

- Local run (Perplexity): Python 3.14.8, openpyxl 3.1.5. Validation and the fixture matrix were also run in a fresh venv with no third-party packages.
- CI: Python 3.12 (actions/setup-python), openpyxl 3.1.5 and et-xmlfile 2.0.0 pinned in `requirements-extract.txt`.
- The recorded extraction environment is in `evidence/derived/BUILD_ENVIRONMENT.json`.

## Checksums

| File | sha256 |
|---|---|
| contracts/BAEA-003_VALIDATION_CONTRACT_v1.json (frozen) | `fa5d9148ab4c212ff8622bcb10087d42b6bb204bc961c70545ab9f03dc6d10aa` |
| contracts/BAEA-003_VALIDATION_CONTRACT_v2.json | `57f18a498b38e19584d18d83a1307bcfbf71cca66af5fd4650560f4568e8b0d4` |
| contracts/UNKNOWN_BOUND_SEMANTICS_v1.json | `2658ff727805e69b9885d63e3a3bf21eac43ef0aa4253a1472633070397313cb` |
| evidence/original/opec_momr/momr-appendix-november-2026.xlsx | `680a02cdc7e65ba45f7b7fa2c2023222c34410654d0d3b70ed420af9ca8b5402` |
| evidence/derived/steo_regional_series.json | `4d67ce36ceec5f1889d46a1ecfceec35a5b6275ff1dbe81839fc770bf71449ad` |
| evidence/derived/steo_table3a_reconstruction.json | `749f8d032c6a84039fd15ba883031025dbe1553eafcb2c40c3f999c0362e42b7` |

All other originals are listed in `evidence/original/SHA256SUMS`, and none of them changed. The derived files changed only in `duplicate_series_rows` (R18). Annual values are identical in all 11 vintages of both files.

## Results executed by Perplexity (2026-11-30, local, before commit)

| Check | Result |
|---|---|
| Source register rebuild | no diff |
| Original, derived and outside-input checksums | all OK |
| Validator | 0 problems (49 sources, 60 unknowns, 6 transformations) |
| v2 derivation check / migration check | match / applied |
| Unit tests | 158 run, OK, 8 skipped (SUPERSEDED R1 tests, each naming its replacement) |
| Fixture matrix | 45 fixtures, 0 mismatches |
| KATs | LLNL 2024 balance 7 OK; STEO Nov 2026 balance 4 OK; derived annuals 3 OK; regional revisions 3 OK |
| Extraction regeneration | byte-identical to committed derived files (checksums OK) |
| CI | recorded in the PR #3 description after the push |

## Remaining validator limitations

- The validator checks the structure of evidence. It cannot check that a locator actually contains the supported claim. Only a person reading the source can do that, so SUPPORTS records stay CHECKED_BY_IMPLEMENTER or UNRESOLVED until a reviewer verifies them.
- Boundary correspondence and operating-condition compatibility are recorded, not computed. The validator requires an operation or evidence. It cannot judge whether the operation is physically sound (O-9).
- Duplicate-series comparison covers code, description, section heading, footnote markers and values. STEO sheets have no separate unit, definition or boundary columns. Those properties are compared only through the text, and cell formatting and comments are not compared.
- MIXED_PROSE fields check only the tokens that look like identifiers. An identifier written in an unexpected form inside prose would not be found.
- The fixture matrix runs the baseline validator against the current registers and the v1 contract, not a full checkout of 482a87e. Fixtures that use R2-only fields therefore show NOT_RUN for the baseline.

## Unresolved measurement and provenance gaps

- All 60 unknowns remain unknown, with null bounds. All 34 dependency edges have quantity null and status NOT_MEASURED.
- OPEC MOMR PDF: inaccessible (HTTP 403). The narrative text rests on secondary sources.
- No web page is preserved as bytes.
- The canonical EnterpriseAM URL is unresolved.
- Source conflicts are kept unaveraged: VLCC orders 217 vs 164; machine-tool production EUR 76.1 bn vs USD 86.0 bn; Russia runs CC-021 vs CC-022; Russia October crude 8.73 vs 8.781.
- Whether II-018 forms part of II-019's "around half" is unresolved.
- 4atab `COPRPUS` repeats but is not extracted.

## Remaining findings sorted (R2 §6)

| Category | Items | Needed before merge? |
|---|---|---|
| Implementation defects | None known after R2. R15–R19 are corrected, and the counterexample at F17-04 is recorded | Independent re-run of this package |
| Methodological contract defects | V-4 assumption_reference widening; V-5 RC indirection; V-7 mixed prose in typed fields; V-6 MT empty sources without evidence_basis; the choice of comparison scope for R18; CHECKED_BY_IMPLEMENTER ranking | Reviewed disposition (accept, or change in a v3 contract) |
| Evidence provenance gaps | OPEC PDF; web pages not preserved as bytes; canonical EnterpriseAM URL; semantic support of every evidence record not independently verified | May stay open if represented accurately; they are |
| Unresolved physical measurements | All 60 unknowns; 34 NOT_MEASURED edges; capacities stated as UNKNOWN; source conflicts above | May stay open (§6); each carries its boundary and revalidation condition |
| Attribution questions | D §13, F §19 (R14) | Originator confirmation; the material stays |
| Future research requirements | V-1 evidence_basis vocabulary; V-2 restoration_type use; V-3 forecast_id vs method id; FSA11–FSA39 (NOT_EXECUTED); BAEA-003-F (PENDING) | No, outside this PR |

Kept outside PR #3: the fallback, reconstructive capability and regenerative mentorship project, and Claude's research instrument dispatcher project. Passing CI establishes software behaviour only. It does not establish forecast validity, industrial availability or recovery feasibility.

## Independent reviewer results

To be completed by the independent reviewer. Perplexity has not filled this in.

| Check | Reviewer | Date | Commit | Result | Notes |
|---|---|---|---|---|---|
| | | | | | |
