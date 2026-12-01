# Provenance: corrective work order BAEA-003-R2

- Received 2026-11-30 as text pasted into the Perplexity conversation by the project originator. It is a corrective work order for PR #3, "Second Corrective Pass and Independent Review Preparation". It is preserved verbatim in `WORK_ORDER_BAEA-003-R2.txt`, with checksums in `SHA256SUMS`.
- Reviewed commit stated in the work order: `482a87e4625a945370faa55aed3cace4749b0cc2`. That is the R1 corrective commit and the PR #3 head when the work order was received.
- §8 of the work order states that R15–R19 come from ChatGPT's inspection of the R1 validator and shared extraction code at that commit. That inspection was based on reading the code, not on running it, and it did not cover all 113 changed files or execute the test suite.
- The work order is ChatGPT's formulation. Nothing in it is attributed to the originator except that the originator forwarded it.
- Perplexity Computer checked each finding against `482a87e` before changing anything (R2 §8). Results, with line references and one partial counterexample, are in `REVIEW.md`. This check was made by the implementer and is not independent.
- The implementation is in the R2 commit on `case-study/BAEA-003`. The review package is `reports/REVIEW_PACKAGE_BAEA-003-R2/`.
- Merge: not authorized ("Do not merge automatically") and not performed. Required status: HOLD MERGE — submitted for independent review.
