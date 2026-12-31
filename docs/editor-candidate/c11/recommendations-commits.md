# Campaign 11: commits that implement the category 2 recommendations

Branch `campaign11/recommendations`, created from `campaign11/decisions` d672e08 and not merged.
Head: 41c542b. Each commit is one recommendation of
[`EDITOR-REVIEW-PACKAGE.md`](EDITOR-REVIEW-PACKAGE.md) section 2, implemented exactly as written
there; requirement IDs come from the inventories and Part 12 statement IDs from the append-only
ledger. All Part 12 statements of new editor-resolved recommendations are `experimental`
(catalogue `class_override`) until a test or conformance evidence exists.

| Item | Question | Commit | What the commit changes |
|---|---|---|---|
| 2.6 | OQ-03 | 7eb986f | Part 2 P2-R212 raised to "shall not" (source `tm#addressing-explicit`, agreed); Issue replaced by a Note; validator `P2_TIMELINE_WITH_DURATION` now an error, expectation updated; P12-2-MPD-86 at revision 2 with `revision_basis`; Part 2 change history 0.5 (campaign 11) |
| 2.3 | OQ-21 | cc58128 | Part 2 `#cmaf-exceptions`: `@timescale` and `@codecs` may be absent in a Thumbnail Tile Adaptation Set (P2-R216, IOP v4.3 6.2.6, Editor direction A); Part 2 validator exempts Thumbnail Tile Representations from `P2_CODECS_MISSING` and `P2_TIMESCALE_MISSING`; `valid-thumbnails.mpd` now expected clean; new P12-2-MPD-91 |
| 2.7 | OQ-05 | baa3b3c | Part 3 new P3-R041 (the same `@profiles` also contains `http://dashif.org/guidelines/dash-if-mixed`) with a Note; validator code `P3_MIXED_IDENTIFIER_MISSING`; examples updated; new per-rule example `mixed-identifier-missing.mpd` with MPD and schema expectations; new P12-3-MPD-23; Part 3 change history 0.4 (campaign 11) |
| 2.8 | OQ-07 | 853c0e4 | Part 4 `#ll-prft-linkage`: `prft` flags correspond to `@type` as in r8 (0 `encoder`, 24 `captured`); the Issue is narrowed to `application`; no requirement changes; Part 4 change history 0.7.1 (campaign 11) |
| 2.11 | OQ-10 | 381a058 | Part 4 `#live-to-vod-transition`: IOP v4.3 4.6.4 cited as source; Issue narrowed to the ISO/IEC 23009-1 update constraints |
| 2.15 | OQ-14 | f479130 | Part 4 `#ll-so-general`: the identifier is used exactly as written in r8, including `www.`, compared as a string |
| 2.13 | OQ-12 | 31bf770 | Part 4 new P4-R276 (the first Period shall have `Period@start`, IOP v4.3 4.3.2.1 Table 8 and 4.4.2.1 Table 13); validator code `P4_FIRST_PERIOD_START_MISSING`; per-rule example `first-period-start-missing.mpd` with expectations; new P12-4-MPD-86 |
| 2.10 | OQ-09 | fe092b9 | Part 4 `#presentation-delay`: Issue replaced by the client rule P4-R277 (Latency@target in low-latency mode at the live edge, otherwise `MPD@suggestedPresentationDelay`) and a Note; P12-4-CLI-76 experimental |
| 2.12 | OQ-11 | 7bac821 | Part 4 `#ll-chunked-as`: the Note becomes the client rule P4-R278 (a client should not request a Segment shorter than the effective `@availabilityTimeOffset` before the wall-clock time of its earliest presentation time) and a shorter Note; P12-4-CLI-77 experimental. The commit subject ("single latency target across Periods") is wrong; this row describes the change |
| 2.9 | OQ-08 items 1, 2 | 0af8a94 | Part 4: levels of ServiceDescription (DVB-DASH 10.20.3; ISO/IEC 23009-1 precedence, clause to be verified) and new P4-R279 (at most one ServiceDescription without Scope, and one per Scope, at each level); validator warning `P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS`; per-rule example `ll-service-description-ambiguous.mpd` with expectations; P12-4-MPD-87 experimental. Item 3 is question Q2 and not implemented. Fix 6aa3268: the second `ServiceDescription@id` of the example made schema-valid (`1`), found by the schema gate; 41c542b regenerates `vectors.csv` with the tool |
| 2.14 | OQ-13 | 32fcbd8 | Part 4: client should continue latency control at a Period boundary (P4-R281) and may apply the new Period's parameters from its start (P4-R282; DVB-DASH 10.20.4); service should keep the ServiceDescription parameters the same across a seamless boundary (P4-R280; DVB-DASH 11.18.3); P12-4-CLI-78, P12-4-CLI-79, P12-4-XV-48 experimental |
| 2.16 | OQ-18 | 51a3d9c | Part 12 `#conformance-check-classes`: restatements of ISO/IEC 23009-1 stay agreed; a specific claim is checked against the cited edition before publication; Part 12 change history 0.10.1 (campaign 11); V-01 extended with P2-R111, R112, R189, R191, R197; a "Campaign 11" line under each affected question of `OPEN-QUESTIONS.md` (section 6 not edited) |
| 2.17 | (all) | each commit above | Part 12 follow-ups by `part12_catalogue.py sync`/`generate` in the same commit as the text |
| (Part 13) | (all) | 0a122f2 | Campaign 11 findings in `feature-inventory-review.py` (explicit-addressing, mpd-suggested-presentation-delay, service-description-latency resolved; live-to-vod and profile-dashif-low-latency updated; thumbnails, profile-dashif-mixed, producer-reference-time noted); Part 13 generated files regenerated |

Inventory counts on the head: Part 2 154, Part 3 27, Part 4 261, Part 11 33 requirement sentences,
0 problems. MPD tests 293 of 293 as expected; schema test 0 defects.

Not implemented, because they are questions (section 3): OQ-06 (Q1), OQ-08 item 3 (Q2).
Items 2.1, 2.2, 2.4, 2.5 and 2.18 to 2.36 need no text change on this branch (confirmations or
deferrals), or belong to the publication stream (P-02, P-04, P-08).
