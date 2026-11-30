# Provenance: ChatGPT note on verification obligations, 2026-11-30

- Producing system: ChatGPT (the input bar reads "Ask ChatGPT"). Model version unknown.
- What it was given: by its own statement, "the supplied screenshots". The top of the image shows part of Perplexity Computer's reply on Decision O-9 (the verification-obligations table). Which screenshots, and any other context, are unknown.
- Whether it read the repository: unknown. It states it "ha[s] not independently verified the three underlying sources."
- Received: one iPhone screenshot (IMG_4192, 16:00), attached by the originator on 2026-11-30 without further text. Preserved unedited with a checksum.
- `TRANSCRIPT.md` is Perplexity Computer's transcription; the image governs.

## Check of its statements (Perplexity Computer, 2026-11-30, branch discovery/BAEA-001 at 508a8d2)

| Statement | Result | Where to check |
|---|---|---|
| U01/U02 were mapped to existing records, not duplicated | Holds | `registers/UNKNOWN_REGISTER.json` U-001, U-021; `decisions/O-9_2026-11-30.md` naming note |
| The identifiers U01/U02 were "my proposed" ones | Not checkable here. The O-9 text credits GPT-6.2 with T04 and the constant/application split; it does not say who proposed U01/U02. Recorded as ChatGPT's claim. | `decisions/O-9_2026-11-30.md` |
| V-002 needs separate EIA and LLNL checks | Holds as a gap. U-001 was one combined record whose required evidence named EIA documentation only, so an EIA document could have closed it for LLNL too. | U-001 `required_evidence` (unchanged) |
| V-003 should compare PDF with HTML | Holds as a gap. V-003 named the PDF only; the HTML is what was observed. | V-003 |
| All three obligations open | Holds; all were OPEN. | `registers/MEASUREMENT_REGIME_REGISTER.json` |

The requirements were added by Perplexity Computer on the originator's forwarding of this note; see MC-004.
