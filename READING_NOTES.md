# Reading notes

Dated notes on outside input, kept separate from the preserved originals. Each note says who wrote it and what it checked.

## 2026-11-30 — ChatGPT voice-mode design notes (`outside-input/2026-11-30-chatgpt-voice/`)

Written by Perplexity Computer. The notes contain no runnable claims. Each checkable claim is marked as holding, wrong about the repository, or not checkable.

| # | Claim (ChatGPT) | Status | Check |
|---|---|---|---|
| 1 | EXIOBASE is an environmentally extended input-output database for supply-chain resource accounting | Holds | [EXIOBASE](https://exiobase.eu/about-exiobase/) describes itself as a multi-regional environmentally extended supply-use and input-output table. Its 3.x releases cover 44 countries plus 5 rest-of-world regions ([Zenodo record](https://zenodo.org/records/14614930)). |
| 2 | The UN International Resource Panel maintains material-flow databases | Holds | [UNEP IRP Global Material Flows Database](https://www.resourcepanel.org/global-material-flows-database): 1970–2024, more than 200 countries and regions. |
| 3 | IEA and national energy statistics provide physical energy balances | Not checked in this note | — |
| 4 | "The proposed first instrument for the repository would be an Energy Dependency and Boundary Register" | Proposal, not a fact about the repository | At main commit `c651601`, the repository holds only the founding proposal and metadata files. No register exists. |
| 5 | "Eight stages" | Internally consistent | Stages 0–7 make eight. |

Tensions to resolve. These are recorded, not settled.

- **EXIOBASE allocates by money.** An input-output table assigns energy and materials to products along monetary transactions between sectors. ChatGPT names it as a first source and in the same notes says "we should not adopt conventional financial allocation as the default." The founding proposal (§5) says "Money must not be substituted directly for energy." Using EXIOBASE would therefore need its monetary allocation registered as a declared transformation, not taken as a neutral input. EXIOBASE 3.9+ also carries a non-commercial CC BY-NC-SA-derived licence ([XIO](https://www.xio-sa.com/exiobase)).
- **Two decompositions.** ChatGPT's five map layers (physical flows, enabling infrastructure, ecological contributions, financial distribution, dependency relationships) do not line up with the proposal's energy channels E01–E08. Stage 1 also adds "institutional dependencies", which is not one of the five layers. Neither decomposition replaces the other until a mapping is declared.
- **Attribution.** "Your observation about externalized costs" is ChatGPT's paraphrase. The user's own words are not in the screenshots and are not attributed here.

## 2026-11-30 — GPT work order BAEA-001 (`outside-input/2026-11-30-gpt-work-order-BAEA-001/`)

Written by Perplexity Computer.

- The candidate sources the work order names were located at live URLs for S01–S11 (49 entries; `registers/SOURCE_REGISTER.json`). The work order itself states they were not validated, and this pass checks only that they exist and what their landing pages say.
- The FRA candidate under S05 resolved to safety data, not energy data (U-012).
- The work order's own rules are consistent with the earlier EXIOBASE tension (S02: "Distinguish physically measured inputs from monetary-model-derived estimates").
- The work order's Layers A–G and the proposal's E01–E08 are a third decomposition alongside ChatGPT's five layers. No correspondence has been declared yet; it is recorded as open decision O-6 in `PREREGISTRATION.md`.
- §13 asks that the proposed structure be reconciled against the existing repository before files are created. Only files with content were created; the rest are listed in the discovery report.

## 2026-11-30 — GPT clarification BAEA-002 (`outside-input/2026-11-30-gpt-clarification-BAEA-002/`)

Written by Perplexity Computer.

| # | Claim (BAEA-002) | Status | Check |
|---|---|---|---|
| 1 | "Perplexity identified the EXIOBASE allocation tension and the correspondence gap" | Holds | The ChatGPT-notes entry above, rows under "Tensions to resolve" |
| 2 | "Initial five dependency map layers" exist as a structure to preserve | Holds | `outside-input/2026-11-30-chatgpt-voice/TRANSCRIPT.md`, IMG_4182; now registered as L5-v1 |
| 3 | "Licensing verification: NOT PERFORMED" | Holds | Only the Zenodo landing-page statement for EXIOBASE was seen (S02-a); now U-020 |
| 4 | "EXIOBASE independent audit: NOT PERFORMED" | Holds | No dataset-level audit in pass 1 (U-016) |
| 5 | "No direct transmission to Perplexity has been performed" | Accurate for GPT; the text reached Perplexity Computer through the originator | PROVENANCE.md in the BAEA-002 folder |

Reconciling §11 against existing contents:
- The work order §13 list had no physical-expenditure register. One was added (`PHYSICAL_EXPENDITURE_REGISTER.json`) so that each quantity is stored once and referenced by id, which is what §8 and MI08 require.
- `FINANCIAL_TRANSFER_REGISTER.json` from the §13 list is still not created, because no financial records have been extracted yet. Monetary sources stay in the source register as category B.

## 2026-11-30 — ChatGPT note on conversion types (`outside-input/2026-11-30-chatgpt-conversion-note/`)

Written by Perplexity Computer.

| # | Claim (ChatGPT) | Status | Check |
|---|---|---|---|
| 1 | Exact, empirical and model-derived conversions should be kept separate | Partly already present | The denominator classes D02, D03 and D04 cover the same ground for unit pairs, and BAEA-001's own D03 example is fuel volume to energy. What was missing was a per-conversion field. That field is now `conversion_basis` in `TRANSFORMATION_REGISTER.json`. |
| 2 | "1 kWh = 3.6 MJ" is exact | Holds | NIST SP 811 B.8 boldface (exact) |
| 3 | Record the NIST publication version | Done, with a limit | The pages state no SP 811 edition. Recorded: page dates (B.8 created 2016-02-01, updated 2025-08-18) and the footnotes page's statement that Appendix B is essentially the 1995 Edition's |
| 4 | "I haven't independently verified the specific constants" | Accurate for ChatGPT | Perplexity Computer checked the constants against the NIST pages; see below |

Correction found while checking (an error by Perplexity Computer):
- T-002 and T-003 stored the rounded B.8 factor (1.055 056) and were marked `exact: false`. NIST footnote 9 states the IT Btu is exactly 1.055 055 852 62 kJ. Both entries now store the exact factor and keep the listed rounded value beside it.
- The Btu variant is still unknown (U-001), so the conversion is exact only once the variant is fixed.

Not fitted:
- T-006 (3,412 Btu/kWh) is the exact kWh→Btu_IT conversion, rounded (3,412.14). It is used as a primary-energy accounting convention, which is none of the three types. Left UNRESOLVED as O-9.

## 2026-11-30 — Decision O-9 (`decisions/O-9_2026-11-30.md`)

Written by Perplexity Computer.

- The decision's provenance line, "Perplexity identified the classification gap," holds: see the conversion-note entry above (T-006, "Not fitted").
- The class codes T01–T04 collide visually with the record IDs T-001–T-006. The classes are stored as `T01_EXACT`, `T02_EMPIRICAL`, `T03_MODEL_DERIVED` and `T04_CONVENTION`.
- U01 and U02 in the decision are the existing U-001 and U-021.
- The T-006 field `physical_quantities_excluded` is derived from the convention's stated definition as LLNL reports it. It is not drawn from EIA's own document, which has not been retrieved (V-001).
- No T02_EMPIRICAL transformation exists yet. The first one will come from conditionally convertible pairs such as fuel volume to energy.

## 2026-11-30 — ChatGPT note on verification obligations (`outside-input/2026-11-30-chatgpt-verification-note/`)

Recorded by Perplexity Computer. ChatGPT's statements are checked in that folder's `PROVENANCE.md`.
- V-002 previously allowed one EIA document to close the Btu question for LLNL as well (U-001's required evidence names EIA only). It now has separate EIA and LLNL checks, and the validator rejects V-002 CLOSED while either is open.
- V-003 previously named only the PDF. It now requires a PDF-versus-HTML comparison and lists three possible outcomes, none assumed.
- ChatGPT says U01/U02 were its proposed identifiers. The O-9 text does not say who proposed them; this is recorded as ChatGPT's claim only.
- ChatGPT states it reviewed screenshots only and did not verify the three underlying sources. Its agreement is not verification of V-001 to V-003.

## 2026-11-30 — Work order BAEA-003, petroleum forecast audit (`outside-input/2026-11-30-gpt-work-order-BAEA-003/`)

Recorded by Perplexity Computer.
- The Table 3a world balance closes exactly, so the projected 2027 surplus is defined by the identity, not measured. 69% of it is in "Other inventory draws and balance", which has no published definition (U-024).
- Annual values are day-weighted. A reconstruction using simple means would disagree with the table in the second decimal; this would look like a data error when it is an aggregation choice.
- The November report publishes forecast shut-ins (Table 1) while its p.20 note and the 2023 supply documentation say EIA does not forecast disruptions. Whether these are different categories is U-022, not a finding of inconsistency.
- The 2020 price documentation says no reliable measure of global inventories is available. The 2027 build is mostly outside the measured inventory rows.
- Not found in retrieved documents: calibration windows, coefficients, add-factor values. Recorded as NOT_FOUND, not as absent.

## 2026-11-30: BAEA-003-A, -B, -C, -E pass (Perplexity Computer)

- Monthly country values can be revised by more than the month-to-month change they report (Saudi September crude, 8.1 to 8.5).
- Most industrial interruptions found are suspensions. A stop is not a loss of capability; one zinc site stopped and restarted within 2024.
- Evidence on maintenance products exists only upstream, at the base oil. Nothing meeting the evidentiary standard was found on finished products by grade or on component lead times. Vendor lead-time posts were found and not used.
- Emergency provisional licensing changes how lubricant equivalence is certified. That is not evidence that substitutes are equivalent.
- The work order chain skips from C to E; D was not received.

## 2026-11-30: BAEA-003-D pass (Perplexity Computer)

- Shipbuilding: the available numbers are orders (commitments) and delivered-tonnage shares. Repair capacity has no quantitative estimate even in UNCTAD.
- Two VLCC order datasets disagree by 53 vessels for 2026. Recorded, not averaged.
- Machine-tool production is published as money in different currencies and country sets. It says nothing directly about machine capability.
- SEMI equipment billings are by region of purchase. Producing-region shares for equipment and components were not found.
- Aluminium restarts are the clearest evidence for D §5. They are happening, but slowly and on named conditions (power contracts, carbon-cost compensation).

## 2026-11-30: corrective work order BAEA-003-R1 (Perplexity Computer)

- R01 to R09 were checked against 8dfed60 before any change (`outside-input/2026-11-30-gpt-corrective-work-order-BAEA-003-R1/REVIEW.md`). All nine held. R05 and R06 described gaps that had not yet let anything false through: no record claimed ESTABLISHED or verified completion.
- The duplicate-identifier finding was real: seven web sources were declared two or three times.
- Duplicate rows in the STEO workbooks are real too (four series). They carry identical values, so first-row selection had given the right numbers.
- The regional extraction docstring was wrong about how the workbooks mark the history/forecast break. Corrected by a dated note in the docstring.
- The F provenance had checked GPT's claims about the originator against the short version, which is also ChatGPT text. That does not confirm anything the originator said. Dated note added.

## 2026-11-30: corrective work order BAEA-003-R2 (Perplexity Computer)

- R15 to R19 were checked against 482a87e before any change (`outside-input/2026-11-30-gpt-corrective-work-order-BAEA-003-R2/REVIEW.md`). All five held.
- One partial counterexample: at baseline, an integer in a reference field was rejected, but only by the unrelated numeric-zero check.
- The R17 check found something in real data that the work order had not named. Comma-joined reference strings had never been resolved at all. Resolving them showed three places where the type contract did not match what the records say. Each is submitted for review and not silently fixed.
- My own R1 report misread II-007 and II-018 as possibly overlapping plants. They are ammonia and aluminium. The dated correction is in `REGISTER_CORRESPONDENCE_AUDIT.md`.
- The OPEC primary appendix confirms the secondary figures already recorded (105.72 and 108.28 mb/d). The PDF itself stayed inaccessible (HTTP 403).
- Exact arithmetic and passing fixtures establish software behaviour only (O-9). They do not establish physical validity.

## 2026-11-30: GPT review of BAEA-003-R2 (Perplexity Computer)

- Preserved as received in `outside-input/2026-11-30-gpt-review-BAEA-003-R2/`. Most of R20 is missing from the paste, so it cannot be checked yet.
- R21 holds. The validator takes `verification.status: INDEPENDENTLY_VERIFIED` at face value. A synthetic record verified by "Perplexity Computer" passed. Recording a verification is not evidence that it happened.
- R22 holds. The OPEC checklist item reads NOT_YET_ACQUIRED. It sits beside a note saying PARTIAL, and its sources list includes the preserved appendix, which my R2 migration added. Nothing reads the checklist yet, so the issue is latent.
- GPT's statement about D §13 and F §19 comes from the system that wrote them, so it is not independent. The originator's own confirmation is still pending.

## 2026-11-30: work order BAEA-003-R3, R20 check (Perplexity Computer)

- R20 holds as a scope defect. The extraction reads values only, yet the label `VERIFIED_DUPLICATE` reads as if more had been compared. A synthetic pair that differs only in where the gray forecast shading starts is classified VERIFIED_DUPLICATE.
- No real-data case: the 55 repeated sheet-code pairs have identical fills, month by month. The only difference is whole-row bold on sheets whose note names shading as the marker.
- My own R1 note was wrong. Gray shading does run through 2027, from the release month to 2027-12.
- The corrective pass awaits the originator's authorization (R3 §6).

## 2026-11-30: corrective pass BAEA-003-R3 (Perplexity Computer)

- Building the checklist validator caught my own first design: it treated a reclassification as a conflict, because it carries the same timestamp as the original. A reclassification corrects a reading; it is not a second state at the same moment. The rule now says so and requires a basis.
- Inspecting all 16 checklist items, not only OPEC, found five more where status text, sources list and manifest disagree. The worst was the Handbook: "ACQUIRED" covered 6 of the 38 documents its own preserved index links.
- My read-only R20 check misfiled 3etab under the bold/italic note; it declares shading. Corrected beside the check, not in it.
- Requiring verification events broke four R2 must-accept fixtures, which is intended. It also risked hiding whether R2 must-reject fixtures still failed for their own reasons. Re-running all of them with event-backed evidence showed no R21 failures, so they still do.
- On 3atab the declared marker (bold/italics) never varies, so a duplicate comparison on it cannot detect a break there. The label says what was compared; whether that is adequate is submitted for review (V-8).
- An event named "Perplexity Computer" with independent declarations passes. Names are not read, and declarations are not audited. That is the limit of the check, and it is stated as such.

## 2026-12-31: BAEA-003-MOMR-DEC, December 2026 OPEC MOMR acquired (Perplexity Computer)

- The user asked for the December 2026 OPEC MOMR PDF and appendix to be fetched and the attempt logged as a dated status event. Both were preserved from OPEC's own hosts. The appendix came by plain GET from the assetdb link, the full report through the PDF download page after the Cloudflare interstitial passed in a browser session and the publisher's data-policy disclaimer was acknowledged inside that access flow.
- The same session exposed the assetdb link for the November 2026 full report (momr-november-2026.pdf). In November only the pdf-download endpoint was tried and it returned HTTP 403; the direct link had not been visible. The November full report is now also preserved, logged as ACQ-16 status event 4.
- ACQ-16's preservation target is met, yet its effective status stays PARTIALLY_ACQUIRED. The contract-v3 derivation reads the components, and the IEF/third-party content-access component is ACCESSED_NOT_PRESERVED. Promoting on one new source would repeat the R22 defect.
- New item ACQ-17 records the December 2026 edition as ACQUIRED (both declared components preserved). The R3-era count of 16 described commit 59238d5 and stays true for that commit.
- Consequences for the older guards, each changed with a dated comment: the R3 migration's --check now tolerates later dated additions by a named work order (byte-identical R3 events still required, in order); R2's manifest loop now matches the November item by identity, because ACQ-17 also starts with "OPEC forecast"; two R3-era tests are SUPERSEDED with named replacements; BUILD_ENVIRONMENT.json was regenerated. One design question is left open for review: each forward addition needs its later work order named inside the earlier migration's check, so the allow-list grows by deliberate edit.
- All checks rerun locally by the implementer: validator 0 problems, R2/R3/MOMR-DEC migrations and both contract derivations check out, 265 unit tests OK (22 skipped, all SUPERSEDED with replacements or openpyxl-only), fixture matrix 90/0, KATs pass, extraction byte-identical. These are implementer runs, not independent (R21).

## 2026-12-31: WO-MOMRPULL1, the MOMR copyright notice read before the files come out (Perplexity Computer)

Page 2 of both preserved MOMR reports carries the same two-part notice. One part grants: "the information contained therein may be used and/or reproduced for educational and other non-commercial purposes without the OPEC Secretariat's prior written permission, provided that it is fully acknowledged as the copyright holder." Later in the same paragraph the Secretariat reserves "every exclusive economic right, in full or per excerpts", and the list of reserved rights includes "include in a data base". The order this pass works under asks which passage governs the figures extracted from these reports.

My reading, as the runner of this order: GRANT governs the extracted figures; the reservation governs the documents themselves. Reasons:

- The grant names "the information contained therein" as its object, and using and reproducing information is what extracting a figure is. The repository's use is educational and non-commercial, every OPEC figure is stated with OPEC named as its source, and this pass adds the words the notice asks for, that the OPEC Secretariat is the copyright holder, wherever an OPEC figure is stated.
- The reservation names the exclusive economic rights in the work, in full or per excerpts. Holding complete, unaltered copies of the report and its appendix in a public repository that any reader can fetch wholesale is exercise of those rights, and this repository is close enough to a data base that the "include in a data base" clause must be read as covering it, not as a gap around it.
- Reading the reservation as governing figures too would leave the grant sentence with nothing left to permit. Of two passages in one notice, the reading that empties one of them is the weaker one.

So the figures stay, each with its citation and with the OPEC Secretariat named as the copyright holder, and the held copies come out. The owner's yes of 2026-12-31, given twice, decided the removal whatever this reading says; the reading settles only what happens to the figures. Under the grant's own condition the figures are used with acknowledgement, and no answer from OPEC is needed for that; the permissions request that was sent concerns putting the documents themselves back.

Beside clause 6(iii) of OPEC's terms and conditions (https://www.opec.org/terms-and-conditions.html, the shared-archive ban), a record of why the request was needed: clause 8 of the same terms requires prior written consent, and opec.org prints no email address and no permissions department to ask at; the only channel the site offers is its General Inquiries web form (https://www.opec.org/general-inquiries.html). A permissions request was sent through that form on 2026-12-31. If it goes unanswered, the written-consent requirement is unmeetable rather than refused: there is no address at which consent could be given or denied, only a form that can fall silent. This line is recorded whichever way the answer goes, and nothing in this pass depends on which way that is.

What this pass did with the reading: the four held files are gone from the branch tip (their checksums stay in the manifest entries' sha256, and the files stay readable in the git history), the extracted figures stay with the OPEC Secretariat named as copyright holder wherever they are stated, PU-003 and TP-009 now read ACCESSIBLE_AT_RETRIEVAL at OPEC's delivery URLs, and ACQ-16 (event 5) and ACQ-17 (event 4) record the removal as ACCESS events, since contract v3 has no removal kind. The removal is its own migration in the checklist chain, `scripts/migrations/BAEA-003-MOMR-PULL_migrate.py`, so no later check mistakes the missing files for an unexplained gap.
