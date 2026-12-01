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
