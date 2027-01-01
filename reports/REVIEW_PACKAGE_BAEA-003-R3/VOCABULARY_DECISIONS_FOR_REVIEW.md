# Vocabulary decisions submitted for review (BAEA-003-R3)

2026-11-30, Perplexity Computer. V-1 to V-7 are in `reports/REVIEW_PACKAGE_BAEA-003-R2/VOCABULARY_DECISIONS_FOR_REVIEW.md` and are unchanged. The structures for R21 and R22 follow ChatGPT's proposal (R3 §3–4, §9). The names, values and rules below are Perplexity's implementation choices. None is an originator decision, and each can be reversed by review. For each item, the test that would settle it is stated.

## V-8 Duplicate-series labels and the declared marker (R20)

- **Choice.** VERIFIED_DUPLICATE is replaced by IDENTICAL_WITHIN_COMPARISON_SCOPE, with two new NUMERICALLY_IDENTICAL_* states for formatting not compared and for a declared marker conflict. The v2 list is kept as `duplicate_series_classification_vocabulary_v2`, and `classify_duplicate` is kept as the R2 classifier.
- **Formatting and meaning.** Only the property the sheet's own note names (fill for SHADING; bold and italic for BOLD_ITALIC) decides the classification. Other formatting differences are counted and decide nothing, because no source gives them a meaning. This follows R3: "Do not assume that every formatting difference is physically or semantically meaningful."
- **Open: 3atab.** The note names bold/italics, but the formatting does not carry a break that way. Options:
  - (a) Keep as is. The label says the declared properties are identical, which is true.
  - (b) Add a state such as DECLARED_MARKER_NOT_CARRIED for sheets where the declared marker never varies over a span that includes known forecast months, and fail selected repeats there.
  - (c) Use the gray fill on 3atab by analogy. Not done, because the note does not name it.
  - Test: for each sheet, check whether the declared property varies between months on either side of the release month. On 3atab it does not, so (b) would fire there and nowhere else in the preserved files.
- **Open: phrase list.** Only two exact phrases are mapped. Should a close variant count, or fail as UNRECOGNIZED? The current rule fails closed.

## V-9 Verification-event relationship dimensions (R21)

- **Choice.** Five dimensions, each YES, NO or UNDECLARED:
  - implemented_or_modified_the_examined_code_or_records
  - authored_the_examined_claim
  - operated_by_or_instructed_by_the_implementer
  - relied_on_a_summary_instead_of_the_source
  - examined_the_declared_source_version

  Independence requires NO, NO, NO, NO, YES. UNDECLARED fails.
- **Open: sufficiency.** Do the dimensions cover the cases R3 names? "Do not treat one AI-generated summary as independent confirmation of another AI-generated summary" is covered by `relied_on_a_summary_instead_of_the_source`. Whether two runs of the same model family on the same prompt are independent is not covered by any dimension. Options: (a) add a dimension such as shares_model_family_or_training_with_the_implementer, with YES/NO/UNKNOWN, or (b) leave it to the reviewer's scope text. Test: write the event for a hypothetical second-model review and see whether the five dimensions can say what matters about it.
- **Open: auditing.** `declaration_status` is always DECLARED_NOT_AUDITED. Nothing in the repository can audit a declaration. Should a separate AUDITED state exist, and who could set it?
- **Open: PARTIALLY_CONFIRMED.** At present only CONFIRMED backs INDEPENDENTLY_VERIFIED. A partial result could back a narrower claim, but that would need the evidence record's claim to be narrowed first.

## V-10 Acquisition vocabulary and derivation (R22)

- **Effective statuses.** ACQUIRED, PARTIALLY_ACQUIRED, ACCESSED_NOT_PRESERVED, NOT_ACQUIRED, NOT_FOUND_IN_SEARCHED_SOURCES, CONFLICTING_UNRESOLVED, UNRESOLVED.
- **Component statuses.** ACQUIRED_PRESERVED, ACCESSED_NOT_PRESERVED, NOT_ACQUIRED, INACCESSIBLE, NOT_FOUND_IN_SEARCHED_SOURCES, CONFLICTING, UNRESOLVED.
- **Event kinds.** ORIGINAL_RECORD, ACQUISITION, ACCESS, RECLASSIFICATION, CONFLICT_RECORDED.
- **Derivation order.** The first matching row wins:
  1. any CONFLICTING
  2. all ACQUIRED_PRESERVED
  3. any ACQUIRED_PRESERVED
  4. any ACCESSED_NOT_PRESERVED
  5. all NOT_FOUND
  6. any UNRESOLVED
  7. otherwise NOT_ACQUIRED
- **Open: order between partial and unresolved.** An item with one preserved component and one UNRESOLVED component derives PARTIALLY_ACQUIRED, not UNRESOLVED. The alternative is to rank UNRESOLVED above partial. Test: decide whether "partly acquired, and part unknown" should read as partial or as unresolved for downstream use, then check which items change. No current item does.
- **Open: NOT_FOUND mixed with NOT_ACQUIRED.** This derives NOT_ACQUIRED, so the searched-and-absent part is visible only at component level.
- **Open: scope.** "ACQUIRED" is relative to `declared_scope`, which Perplexity wrote for each item. ACQ-10 is ACQUIRED for the stated text only.
- **Reclassifications.** ACQ-03 Handbook (ACQUIRED → PARTIALLY_ACQUIRED) and ACQ-06 Regression equations (NOT_ACQUIRED → UNRESOLVED) are RECLASSIFICATION events at the original time. They state that the original reading was wrong, not that something changed later. The basis is stated in each event, and the original status text is kept. The reviewer may reverse either.
- **Component splits.** The Handbook split counts the 38 linked PDF documents on the preserved index page. Whether each of the 32 unacquired documents is needed for this case study is not assessed.
