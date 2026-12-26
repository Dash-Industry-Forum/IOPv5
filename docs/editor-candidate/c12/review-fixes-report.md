# Campaign 12: review fixes report

- Stream: review-fixes. Branch `campaign12/review-fixes`, from the integration head `261d052`.
- Input: the independent review of `9384df3` (findings F-1 to F-15) and the coordinator's decisions on each finding.
- Fix commit: `a679ff7`. This report is in the commit that follows it.
- Gates: all 15 gave rc=0 on `a679ff7` (outdir `scratchpad/c12/gates-fixes`). `tests/run_mpd_tests.py`: 306 of 306 as expected. `tests/test_conformance_poc.py`: 41 tests OK.
- Change histories: the existing Campaign 12 rows were extended with a "Campaign 12 review fixes" sentence: Part 2 0.6, Part 3 0.5, Part 4 0.8, Part 11 0.3, Part 12 0.12 and Part 13 0.5. No revision was bumped, and no historical row was rewritten.
- New V-numbers: V-40, V-41, V-42 and V-43, listed in `docs/editor-candidate/OPEN-QUESTIONS.md` section 5.

## Findings

All fixes are in commit `a679ff7`.

| F | What was done | Part 12 class changes |
|---|---|---|
| F-1 | Part 3 `#ondemand-profile`. The identifier keeps its IOP v4.3 meaning. New requirement P3-R044: content that signals the profile "shall meet the constraints of IOP v4.3 clause 3.10.3". The list is a restatement for convenience: where the list and IOP v4.3 differ, IOP v4.3 applies, except for the two recorded corrections (the SegmentBase attributes of Table 6, and the `sidx` field values, V-06). No constraint was removed. | New P12-3-MAN-03 (editor-resolved, error, manual; tested through the statements of the restated list) |
| F-2 | Part 3 `#ondemand-presence-rules`. The sentence that read Part 8's "O" and "0..N" as not differing was replaced by a visible editor's note that states the open question and the interim treatment: the 3.2.4 reading is kept. Validator: when `@audioSamplingRate` or AudioChannelConfiguration is the only gap, the new code `P3_ONDEMAND_PRESENCE_RULES_PART8` reports it as a WARNING. Every other gap is still the ERROR `P3_ONDEMAND_PRESENCE_RULES`. In `code-links.csv` the new code is linked to P12-3-MPD-24 with check severity warning, so its outcome is warn and never fail. New vector `per-rule/ondemand-presence-part8.mpd`. The sub-question is recorded in OPEN-QUESTIONS (OQ Q1 entry). | P12-3-MPD-24 keeps its class (editor-resolved, error). It gains one check that can only warn. Content that failed **only** on these two items now gets warn instead of fail |
| F-3 | Part 4 `#ll-prft-linkage`. P4-R258 (ID kept, rebound) now reads "If `@inband` is `true`, the Representations shall carry `prft` boxes." This is presence only, and it stays normative. New P4-R286 (should): the `flags` of these boxes correspond to `@type` as in r8. The V-10 note was moved after P4-R286, so it now attaches, and its "not normative beyond r8" wording was replaced. The P4-R258 annotation rationale was rewritten (F-14). | P12-4-XV-43 goes to rev 5, still editor-resolved, error (the `test_inband_prft_missing` test still fails content on missing boxes). New P12-4-XV-50 (editor-resolved, warning, ISO pending V-10) |
| F-4 | Part 3 `#ondemand-thumbnails`. The exception now names "the conformance to the Extended ISO Base Media File Format On Demand profile". The text states that an MPEG profile in `MPD@profiles` cannot be waived. New P3-R045 (shall): the Thumbnail Tile Adaptation Set names, in its own `@profiles`, a profile whose addressing it uses (for example `isoff-live:2011`) and no on-demand profile, and `MPD@profiles` lists that profile. A V-09 note follows it. `valid-on-demand-thumbnails.mpd` was fixed (AS `@profiles` is isoff-live, which `MPD@profiles` also lists). New validator code `P3_ONDEMAND_THUMBNAIL_PROFILES` applies outside mixed content. New negative vector `per-rule/ondemand-thumbnail-profiles.mpd`. The on-demand exclusion in the validator stays unconditional (conservative), so no content newly fails the on-demand checks. | New P12-3-MPD-26 (experimental by V-09, error severity; outcome observation) |
| F-5 | Part 3. In mixed content, the thumbnail Adaptation Set signals a live-structure identifier (for example `isoff-live:2011`) together with `dash-if-mixed`, in every kind of Period, and `MPD@profiles` lists both. This is consistent with P3-R028, P3-R041 and P3-R036 and with the existing validator. It is marked as the conservative interim treatment. | None |
| F-6 | Part 4. P4-R250 (ID kept): "should be a child of the MPD element, except where the service configuration changes intentionally at a Period boundary; a ServiceDescription of the new Period then carries the new values". In `#ll-client` the "uses the MPD level only" wording was replaced: MPD level is recommended, and a Period-level description is used for intentional changes and takes effect for that Period, with precedence pending V-11. The validator message was updated; it stays a warning because the intent cannot be seen. | P12-4-MPD-73 goes to rev 3, still editor-resolved, warning |
| F-7 | Part 4 `#live-so-requirements` note. The "therefore" was removed. The early-available-Period sentence now refers to the requirement above (P4-R276) and marks the ISO characterization "clause to be verified; V-23". | None |
| F-8 | Part 4 `#presentation-delay`. P4-R031 (ID kept) now ends "except as specified below for low-latency operation". | P12-4-CLI-08 goes to rev 2, agreed, `revision_basis` editorial |
| F-9 | Part 2 `#producer-reference-time`. The flags correspondence is attributed to r8 through the Part 4 `#ll-prft-linkage` link (no new biblio entry). A V-10 note was added; it attaches to P2-R180. | **P12-2-XV-25: editor-resolved to experimental (V-10).** The `check_template_segments.py` check now gives observation instead of fail. `test_prft_mapping_and_truncation` was updated (fail to observation, with a comment), in the same way as the existing P2-R183 case |
| F-10 | Part 13. The definition of "not supported in IOP v5" (`01-feature-inventory.inc.md`) and the coverage matrix line, which is generated by `feature-inventory-review.py`, now state that it is not a prohibition: MPEG-DASH permits the feature, content can use it outside the IOP v5 claim, and IOP v5 clients need not support it. | None |
| F-11 | Part 4, the same note as F-7: "This is a constraint of this Part on its live service offerings, not a prohibition in MPEG-DASH: content can use such a Media Presentation outside the claim of this Part, and clients that implement only this Part need not support it." | None |
| F-12 | Part 2. Notes in the claim format were added where the substance of a requirement rests on the ISO text. V-41 is after P2-R017, which was split into its own paragraph so that the note does not also attach to P2-R015 and P2-R016 (the end of the last Period from `@mediaPresentationDuration`, A.3.2). V-40 is after P2-R171 (BaseURL `@availabilityTimeOffset` addition, 5.3.9.5.3). V-42 is after P2-R126 ("missing content segments", 6.2.6). V-43 is after P2-R208 (HTTP rules, A.7). The V-numbers are new because V-01 covers clause numbers only. | **P12-2-MPD-59** (`P2_AVAILABILITY_TIME_OFFSET_MULTIPLE`, an ERROR MPD check that **currently fails content**): editor-resolved to experimental (V-40). **P12-2-XV-15** (missing segments, cross): editor-resolved to experimental (V-42). **P12-2-CLI-04** (client): editor-resolved to experimental (V-41). P12-2-CLI-28: V-43 recorded, no class change (warning, IOP v4.3 source) |
| F-13 | Document Status was set to "Editor's candidate 0.12" for Part 12 and "Working Draft 0.5" for Part 13. | None |
| F-14 | The Part 2 0.6 row says that 2.6 "returns to 'should not'" (row 0.5 (campaign 11) had "shall not"). The historical rows were left unchanged. The Part 11 Q3 note was reworded: the published Part 10 5.0.0 keeps saying `meta` until its corrected edition; the schema is evidence only; V-35 is named. The P4-R258 rationale was rewritten (see F-3). | None |
| F-15 | The V-24 note was split off so that it follows P4-R284 only. The V-11 note was moved after the 2.9 multiplicity requirement P4-R279 (it was unattached in `#ll-client`). Every V-note of Parts 2, 3 and 4 now attaches; the only unattached note left is V-14 in Part 11, which was not in scope. | **P12-4-MPD-74** (P4-R251, `P4_LL_LATENCY_REFERENCE_UNKNOWN`, error): experimental to editor-resolved, rev 3. It can fail content again; P4-R251 makes no ISO claim. P12-4-MPD-75: V-24 removed, no class change. P12-4-MPD-87: V-11 recorded, already experimental |

Tool fix: `part12_catalogue.py sync` overwrote the earlier revision notes when a requirement text changed. It now appends them (`rev N: requirement text changed …`), which is how class changes are already recorded. This preserved the history of P12-4-XV-43 and P12-4-MPD-73. Identifier audit, added to the Part 12 0.12 row: P12-3-XV-01 is one statement that covers P3-R017 and P3-R021.

## Checks that currently fail content and become experimental

- P12-2-MPD-59 (`P2_AVAILABILITY_TIME_OFFSET_MULTIPLE`, V-40).
- P12-2-XV-25 (`check_template_segments.py`, prft mapping, V-10).
- P12-2-XV-15 (missing segments, V-42). It has no repository check today.

The opposite direction: P12-4-MPD-74 can fail content again. Separately, P12-3-MPD-24 no longer fails content when the only gaps are `@audioSamplingRate` and AudioChannelConfiguration.

## Requirement and statement identifiers

- New requirements: P3-R044, P3-R045 and P4-R286.
- Rebound (wording changed, ID kept): P4-R031, P4-R250 and P4-R258.
- New Part 12 statements (from the ledger): P12-3-MAN-03, P12-3-MPD-26 and P12-4-XV-50.
- No ID was retired or reused.

## Needs the editor

1. **F-2:** Do Part 8's "O" (`@audioSamplingRate`) and "0..N" (AudioChannelConfiguration) "specify otherwise" than IOP v4.3 3.2.4? The interim treatment keeps 3.2.4 and only warns (`P3_ONDEMAND_PRESENCE_RULES_PART8`). It is marked by the editor's note in P3 `#ondemand-presence-rules` and recorded in OPEN-QUESTIONS.
2. **F-4/F-5:** The Thumbnail Tile Adaptation Set names, in its own `@profiles`, the ISO BMFF live profile whose addressing it uses, although its Segments are images and not ISO BMFF. This is the conservative interim treatment (marked in P3 `#ondemand-thumbnails`, V-09). The editor may prefer a dedicated identifier, or an explicit statement that profile signalling does not apply to image Adaptation Sets.
3. **F-12:** As a result of the new notes, P12-2-MPD-59 and P12-2-XV-25 no longer fail content. To confirm: the rule of P2-R171 (one value per path) is independent of the ISO combination rule and could be recorded as an additional IOP constraint, which would let the check be normative again. That is a policy statement, so it was not made here.
