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
