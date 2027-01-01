# Review package: BAEA-003-R3 (2026-11-30)

Prepared by Perplexity Computer under work order BAEA-003-R3 §6. **Status: HOLD MERGE — corrective pass submitted; independent review incomplete.** PR #3 is not merged. This pass does not complete the independent review.

Every result in this package was produced by the implementer and is not independent. The last section is left blank for an independent reviewer.

## Commits

| Role | Commit |
|---|---|
| R2 corrective commit (R3's reviewed commit, the baseline) | `59238d5d5aaf2aafb7dabceb7dd147c2cf725ca7` |
| GPT review of R2, preserved | `c2cfe76` |
| R3 work order preserved, plus the read-only R20 check | `d59fa81` |
| R3 corrective commit | The commit on `case-study/BAEA-003` that adds this file; the hash is recorded in the PR #3 description |

## R20–R22 disposition

| Item | Verified before change? | Disposition | Evidence |
|---|---|---|---|
| R20 duplicate-row classification scope | Yes, at 59238d5 (`outside-input/2026-11-30-gpt-corrective-work-order-BAEA-003-R3/REVIEW.md`, with corrections C-1 to C-3 beside it). HELD as a scope defect, with no real-data instance | CORRECTED. Each sheet's note maps to a declared marker. Only the formatting property that marker names decides the classification. The label states what was compared | F20-01…09; `WorkbookFixtures` (including the R20 counterexample workbook, 4 conflicting columns); `DerivedDuplicates` |
| R21 verification independence | Yes, at 59238d5 (`outside-input/2026-11-30-gpt-review-BAEA-003-R2/REVIEW.md`). HELD: "Perplexity Computer" and "x" passed as INDEPENDENTLY_VERIFIED | CORRECTED structurally. INDEPENDENTLY_VERIFIED needs a matching verification event whose declared dimensions meet the rule. Names are not read, and declarations are not audited. The register is empty | F21-01…16; F15-02-R3, F15-04-R3, F15-07-R3, F16-07-R3 |
| R22 acquisition status | Yes, at 59238d5 (same review). HELD for OPEC. Inspection of all 16 items found five more (C-3) | CORRECTED. The original text is kept, with events, an effective status derived from components, and outstanding requirements | F22-01…16; `Checklist` tests |

The R21 and R22 baseline counterexamples are preserved as received in the GPT review folder, and the matrix reproduces them (F21-01, F21-02, F22-12).

### Real-data effect of R20

Annual and monthly values are identical to 59238d5 in both derived files. Only the `duplicate_series_rows` records and the break-marker metadata changed. Selected repeats are IDENTICAL_WITHIN_COMPARISON_SCOPE:

- `papr_world` on 3atab is compared on bold and italic. Both occurrences are bold everywhere and never italic, so it is identical on those properties. See the limitation below.
- `patc_world` on 3etab is compared on fill.

The unselected `papr_opecplus` and `copr_opecplus` (3ctab and 3dtab, SHADING) are identical on fill. Their 72-column bold difference is recorded under `undeclared_formatting_differences`.

### Real-data effect of R22

| Item | Original status (kept) | Effective status |
|---|---|---|
| ACQ-01 Original publication | ACQUIRED | ACQUIRED |
| ACQ-02 Historical revisions | PARTIAL | PARTIALLY_ACQUIRED |
| ACQ-03 Handbook | ACQUIRED (index and six modules) | PARTIALLY_ACQUIRED (reclassified; 32 of the 38 linked documents not acquired) |
| ACQ-04 Petroleum production documentation | PARTIAL | PARTIALLY_ACQUIRED |
| ACQ-05 International supply and demand | PARTIAL | PARTIALLY_ACQUIRED |
| ACQ-06 Regression equations and coefficients | NOT_OBTAINED | UNRESOLVED (reclassified) |
| ACQ-07 Calibration periods | NOT_FOUND_IN_RETRIEVED_DOCUMENTS | NOT_FOUND_IN_SEARCHED_SOURCES (searched sources NOT_RECORDED) |
| ACQ-08 External variables | PARTIAL | PARTIALLY_ACQUIRED |
| ACQ-09 Analyst adjustments | EXISTENCE_DOCUMENTED, VALUES_NOT_OBTAINED | PARTIALLY_ACQUIRED |
| ACQ-10 Geopolitical recovery | ACQUIRED as stated text | ACQUIRED (stated-text scope) |
| ACQ-11 Transportation | PARTIAL | PARTIALLY_ACQUIRED |
| ACQ-12 Refinery throughput | PARTIAL | PARTIALLY_ACQUIRED |
| ACQ-13 Inventory accounting | PARTIAL | PARTIALLY_ACQUIRED |
| ACQ-14 Alternative scenarios | NOT_FOUND | NOT_FOUND_IN_SEARCHED_SOURCES |
| ACQ-15 IEA | NOT_YET_ACQUIRED | ACCESSED_NOT_PRESERVED (from 9115cca) |
| ACQ-16 OPEC | NOT_YET_ACQUIRED | PARTIALLY_ACQUIRED (appendix preserved at 59238d5; full report INACCESSIBLE, HTTP 403) |

## Files changed since d59fa81

- Contracts: `contracts/BAEA-003_VALIDATION_CONTRACT_v3.json` and `contracts/derivations/build_v3_from_v2.py` are new. `contracts/CHANGELOG.md` gains a v3 entry. v1 and v2 are unchanged.
- Validator: `scripts/validate_registers.py` reads v3 and adds the R21 event checks and the R22 checklist checks.
- Registers: `registers/VERIFICATION_EVENT_REGISTER.json` is new, with no events. `SOURCE_MANIFEST.json` items gain structure through `scripts/migrations/BAEA-003-R3_migrate.py`; the original values are unchanged.
- Extraction: `steo_common.py`, `extract_regional_series.py` and `reconstruct_steo_balance.py`. The R1 docstring sentences are kept, with dated notes. The R2 classifier and its scope constant are kept.
- Derived: both JSON files, `SHA256SUMS` and `BUILD_ENVIRONMENT.json`. No original file changed.
- Tests: `tests/fixtures_r3.py`, `tests/test_r3_regressions.py` and `scripts/run_fixture_matrix_r3.py` are new. In `tests/test_r2_regressions.py`, 12 tests are skipped as SUPERSEDED with reasons; their bodies are unchanged.
- CI: `.github/workflows/checks.yml`.
- Documents: this package; `CORRECTIONS_2026-11-30.md` beside the R3 REVIEW.md; MC-011; dated notes in the R2 package README, `README.md`, `READING_NOTES.md` and the R20 inspection script.

## Regression fixtures

`FIXTURE_MATRIX.md` and `FIXTURE_MATRIX.json` hold 90 rows in four parts:

1. 36 R3 validator fixtures, each run on the 59238d5 validator and on the corrected one with the same input. Of these, 14 are must-accept: F21-13 to F21-16, the four R2 restatements, F22-01, -02, -04, -06, -07 and -15. Every must-reject passes at baseline (the defect) and fails after correction for its stated reason, which is checked by text match.
2. 9 R3 select_rows fixtures. The baseline is called as the 59238d5 extractors called it, with no formatting and no marker. F20-02, -03, -08 and -09 are must-accept.
3. 38 R2 validator fixtures on the current tree, run twice: once as written in R2, and once event-backed, with every INDEPENDENTLY_VERIFIED record citing a matching independent event. In the event-backed run, no R2 fixture fails on an R21 error, so each R2 must-reject still fails for its own reason. The four R2 must-accepts that relied on unbacked verification now fail as written, which is the R21 correction, and pass event-backed.
4. 7 R2 select_rows fixtures on the current tree. F18-05 now raises, because no marker is given (superseded; restated as F20-02).

Result: 90 rows, 0 mismatches. Expectations were written from the work order and the rules before the matrix was run.

## Commands for independent execution

```
git clone https://github.com/JinnZ2/biological-access-energy-accounting && cd biological-access-energy-accounting
git checkout case-study/BAEA-003
python scripts/build_source_register.py && git diff --exit-code registers/SOURCE_REGISTER.json
(cd case_studies/petroleum_forecast_2027/evidence/original && sha256sum -c SHA256SUMS)
(cd case_studies/petroleum_forecast_2027/evidence/derived && sha256sum -c SHA256SUMS)
for d in outside-input/*/; do [ -f "$d/SHA256SUMS" ] && (cd "$d" && sha256sum -c SHA256SUMS); done
python scripts/validate_registers.py
python contracts/derivations/build_v2_from_v1.py --check
python contracts/derivations/build_v3_from_v2.py --check
python case_studies/petroleum_forecast_2027/scripts/migrations/BAEA-003-R2_migrate.py --check
python case_studies/petroleum_forecast_2027/scripts/migrations/BAEA-003-R3_migrate.py --check
python -m unittest discover -s tests -v
python scripts/run_fixture_matrix_r3.py --out /tmp/fixture_matrix_r3     # needs full history (59238d5)
python -m unittest experiments/known_answer_tests/test_llnl_2024_balance.py
python -m unittest case_studies/petroleum_forecast_2027/experiments/known_answer_tests/test_steo_nov2026_derived_annuals.py
python -m unittest case_studies/petroleum_forecast_2027/experiments/known_answer_tests/test_steo_regional_revisions.py
pip install -r requirements-extract.txt
python case_studies/petroleum_forecast_2027/scripts/reconstruct_steo_balance.py
python case_studies/petroleum_forecast_2027/scripts/extract_regional_series.py
git diff --exit-code case_studies/petroleum_forecast_2027/evidence/derived/
python case_studies/petroleum_forecast_2027/scripts/record_build_environment.py --check
python -m unittest case_studies/petroleum_forecast_2027/experiments/known_answer_tests/test_steo_nov2026_balance.py
(cd tests && python -m unittest test_r3_regressions.WorkbookFixtures -v)
```

## Checksums

| File | sha256 |
|---|---|
| contracts/BAEA-003_VALIDATION_CONTRACT_v1.json (frozen) | `fa5d9148ab4c212ff8622bcb10087d42b6bb204bc961c70545ab9f03dc6d10aa` |
| contracts/BAEA-003_VALIDATION_CONTRACT_v2.json (frozen) | `57f18a498b38e19584d18d83a1307bcfbf71cca66af5fd4650560f4568e8b0d4` |
| contracts/BAEA-003_VALIDATION_CONTRACT_v3.json | `9c3199d3093d74b380cdf1200d4d44386e37c854bfaff84240f92467b343aa83` |
| registers/VERIFICATION_EVENT_REGISTER.json | `ca40be1b4564adf5365a0cf3ccf7f464ecd4cd87852319da9b3eae1e5326cc7f` |
| evidence/derived/steo_regional_series.json | `61fefdb9bd2013122cb2c0dacd99bcab668c3fc88b50acaf2d31773bbc46f6ad` |
| evidence/derived/steo_table3a_reconstruction.json | `7244d92de0b40d9cdedd48d891900affde4e407b5ee6f3717c0260cd9f632318` |

## Results executed by Perplexity (2026-11-30, local, before commit)

| Check | Result |
|---|---|
| `build_source_register.py`, then `git diff registers/SOURCE_REGISTER.json` | no diff |
| `sha256sum -c` original evidence, derived evidence, every outside-input folder | all OK |
| `record_build_environment.py --check` | current |
| `validate_registers.py` | 0 problems; 49 sources, 60 unknowns, 6 transformations, 0 verification events (declarations not audited) |
| `build_v2_from_v1.py --check`, `build_v3_from_v2.py --check` | both match; v1 and v2 unchanged |
| `BAEA-003-R2_migrate.py --check`, `BAEA-003-R3_migrate.py --check` | both pass |
| `python -m unittest discover -s tests` (Python 3.14.8, openpyxl 3.1.5) | 263 run, OK, 20 skipped (SUPERSEDED R2 fixtures, each with a named replacement) |
| same, stdlib only (`python -S`) | OK, 26 skipped (the 6 WorkbookFixtures need openpyxl) |
| `run_fixture_matrix_r3.py` (baseline 59238d5) | 90 fixtures, 0 mismatches; same result under `python -S` |
| KATs: LLNL 2024 balance / STEO derived annuals / regional revisions / Nov 2026 balance | 7 / 3 / 3 / 4, all OK |
| Re-running both extractors | derived JSON byte-identical to `evidence/derived/SHA256SUMS` |
| `test_r3_regressions.WorkbookFixtures` (includes R20 counterexample workbook) | 6 OK |
| GitHub Actions on the pushed commit | recorded in PR #3, not here |

These runs were made by Perplexity, the author of the corrections. They are not independent execution.

## Remaining validator limitations

- **Declarations are not audited (R21).** The validator checks that an event exists, matches the record and declares the independence dimensions. It cannot check that the declarations are true. F21-16 shows this: an event named "Perplexity Computer" with independent declarations passes. A structurally valid verification record does not prove its declarations (R3).
- **Declared marker that the formatting does not carry (R20).** On 3atab the note names bold/italics, but the formatting does not use them as a break: every series row is bold in all months, and nothing is italic. `papr_world` is therefore identical on the declared properties, and those properties carry no break. The label says what was compared. It does not say that the comparison could have detected a break on that sheet. See V-8.
- **Phrase matching (R20).** Only the two phrases found in the preserved workbooks are recognised. Any other wording is UNRECOGNIZED and fails closed for selected repeats.
- **Hidden rows and comments (R20).** These cannot be read in openpyxl read-only mode. The R3 inspection read them separately and found them identical, but the extraction does not compare them.
- **Acquisition classifications (R22).** Component splits, the original-status classifications and the two reclassifications are the implementer's reading of the record. The validator checks their consistency, not their correctness.
- **Event times (R22).** These are commit times of the evidence, not the times of retrieval.

## Unresolved measurement and provenance gaps

These are unchanged from R2: all 60 unknowns remain unknown with null bounds, the 34 dependency edges are NOT_MEASURED, the OPEC PDF is inaccessible (HTTP 403), no web page is preserved as bytes, the canonical EnterpriseAM URL is unresolved, and the source conflicts are kept unaveraged. New from R22:

- ACQ-03: 32 Handbook documents are not acquired.
- ACQ-06: the documents that name the independent variables are not identified.
- ACQ-07, ACQ-12 and ACQ-13: the sources searched were not recorded.

## Outstanding items (R3 §7)

| Item | State | Needed before merge? |
|---|---|---|
| V-4 to V-7 (R2 vocabulary questions) | Open; unchanged by R3 | Reviewed disposition |
| R18 comparison-scope adequacy | Partly addressed: formatting is now compared on the declared marker. Adequacy for 3atab (V-8) and comments and hidden rows remain open | Reviewed disposition |
| Verification-status semantics | Structure implemented (V-9). Whether five dimensions suffice, and whether DECLARED_NOT_AUDITED is acceptable, remain open | Reviewed disposition |
| Independent execution | Not done. No event is recorded | Yes |
| Originator attribution (D §13, F §19) | UNRESOLVED. Transmission of R3 is not taken as confirmation | Originator confirmation |
| FSA11–FSA39 | NOT_EXECUTED | No, outside this PR |
| BAEA-003-F | PENDING | No, outside this PR |

Kept outside PR #3: the fallback, reconstructive capability and regenerative mentorship project, and Claude's research instrument dispatcher project. Passing CI establishes software behaviour only. Exact arithmetic does not confer physical validity on an accounting convention (O-9).

## Independent reviewer results

To be completed by the independent reviewer. Perplexity has not filled this in. If a result is to back any INDEPENDENTLY_VERIFIED record, it also needs an event in `registers/VERIFICATION_EVENT_REGISTER.json` with its declared relationship dimensions.

| Check | Reviewer | Relationship to implementation (declared) | Date | Commit | Result | Notes |
|---|---|---|---|---|---|---|
| | | | | | | |
