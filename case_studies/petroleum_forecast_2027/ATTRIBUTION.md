# Attribution for BAEA-003 to BAEA-003-E (BAEA-003-R1 R14)

2026-11-30, Perplexity Computer. Separates four kinds of content. Where the kind is uncertain, it is left uncertain.

## Kinds

| Kind | What counts | Where it is |
|---|---|---|
| Originator's own words | Only text the originator typed in the Perplexity conversation: the repository name and its independence from Study Aperture, the public-repository choice, short labels such as "GPT" on forwarded material, and instructions to proceed or hold | `PROVENANCE.md` (repository decisions); provenance files under `outside-input/` |
| GPT formulations | Every work order (BAEA-001, -002, -003, -003-A to -F, -003-R1), preserved verbatim with checksums. Statements inside a work order about what "the project originator identified" are GPT-6.2's statements about the originator, not the originator's words | `outside-input/2026-11-30-gpt-*/` |
| Perplexity implementation decisions | Register schemas beyond what a work order names, field names, vocabularies added during implementation, the validation contract, extraction checks, reconciliation choices and every dated revision note signed "Perplexity Computer" | `revisions/METHOD_CHANGE_REGISTER.json` (MC-001 to MC-009), case-study README "Reconciliation", `revision_notes` in registers, this file |
| Independently sourced evidence | Preserved EIA files and unpreserved web sources, each classified by reporting level | `SOURCE_MANIFEST.json`, `web_sources`, `SOURCE_PROVENANCE_AUDIT.md` |

Work orders were pasted or forwarded by the originator. Forwarding is recorded as the originator's act; the content stays attributed to the producing system.

## Unconfirmed attributions

- BAEA-003-D §13: the list of items "the project originator identified" (distributed manufacturing specialization, shipbuilding, smelting, metal manufacturing, industrial repurposing, facility closures). Attributed to GPT-6.2's summary. UNRESOLVED pending confirmation by the originator.
- BAEA-003-F §19: the list of items "the project originator identified" (regional reconstruction from 2023; roads, bridges, electrical infrastructure, housing, workforce access, computation, internet services, connectivity). Attributed to GPT-6.2's summary. UNRESOLVED pending confirmation by the originator.
- 2026-11-30 dated note on the F provenance: the F provenance file says the §19 items were checked "against the short version". The short version (`IMG_4193.jpeg`) is itself ChatGPT output in a voice-mode session, not the originator's typed words. That check compares one GPT text with another and does not confirm what the originator said. The F provenance file carries the same note.
- BAEA-003 §22 and BAEA-001 §17 state their own GPT-6.2 / originator split. Those are the documents' statements and are recorded as such; they are not independently confirmed.

None of these is resolved by this file.

## Note 2026-11-30 (BAEA-003-R2 R14)

Perplexity Computer.

- BAEA-003-D §13 and BAEA-003-F §19 remain UNRESOLVED. No new confirmation from the originator has been received.
- BAEA-003-R2 is preserved verbatim with checksums in `outside-input/2026-11-30-gpt-corrective-work-order-BAEA-003-R2/`. R2 §8 states that R15–R19 originate from ChatGPT's code inspection of commit 482a87e. They are attributed to ChatGPT, not to the originator.
- Perplexity checked each R15–R19 finding against the code at 482a87e before implementing. That check is the implementer's own, and it is not independent confirmation (R2 §5). R2's statement and Perplexity's check are two AI outputs, so neither confirms the other (R14).
- New in R2 and attributed to Perplexity as implementation decisions: contract v2, the unknown-bound contract, the evidence-record schema, the migration and its field names, the duplicate-series classification rules, and the R12 correction above. The vocabulary choices are listed for review in `reports/REVIEW_PACKAGE_BAEA-003-R2/VOCABULARY_DECISIONS_FOR_REVIEW.md`.
- The underlying research material stays in place.

## Note 2026-11-30 (GPT review of R2)

Perplexity Computer. GPT's review of R2 (`outside-input/2026-11-30-gpt-review-BAEA-003-R2/`) states that GPT "can confirm directly from this conversation" that the originator identified the requirements in D §13 and F §19, and that GPT contributed "their formal classifications, register structures and experimental designs". This is recorded as GPT's statement.

GPT also wrote D and F, so the statement comes from the system that produced the attribution, not from an independent source. It does not change the status. D §13 and F §19 remain UNRESOLVED until the originator confirms in their own words. When the originator does confirm, that confirmation will be recorded here as a separate entry. The underlying research material stays.
