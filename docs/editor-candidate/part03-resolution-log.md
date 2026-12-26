# Part 3 resolution log (editor direction F of 2026-12-24)

Reconciles the Part 3 decision items D-P3-01 to D-P3-11
(`_assets/iopv5/campaign4/D-P3-INVESTIGATION.md`, `WG-DECISION-REGISTER-P2-P3-P4.md`), the
handoffs to Part 3 (`handoff-p2-to-p3.md`, `handoff-p4-to-p3.md`, `handoff-p13.md` section
"Part 3") and the Part 3 points of the WG discussion package with the IOPv5 editor direction F
("implement the Part 3 recommendations, preserving existing interoperability where feasible;
schema-valid mixed-profile signalling; reconciliation with Part 2").

Branch `integration/work-p3`, revision 0.3. C1 = commit 88633ec "Part 3: implement editor
direction F in the Bikeshed sources (revision 0.3)"; C2 = the commit with this log and the
handoffs. Anchors are in `specs/part03-on-demand/01-on-demand.inc.md`; IDs in
`docs/reconciliation/part03/requirements.yaml` (each rebound record has a `history` entry, each
retired record a `retired_because` naming the direction and item). All anchors of revision 0.2
are kept; new anchors: `#live-to-ondemand`, `#ondemand-profile-mpd` (with table
`#ondemand-profile-mpd-table`), `#seeking-trick-modes`.

Status: **resolved** (closed with traceability), **open** (kept in `#open-issues`),
**handoff** (needs another part; recorded in `handoff-p3.md` or `handoff-p3-to-p12.md`).

## Decision items D-P3-01 to D-P3-11

| Item | Question | Resolution | Direction | Anchor / IDs | Commit | Status |
|---|---|---|---|---|---|---|
| D-P3-01 | Keep `dash-if-ondemand`, new URI, or deprecate | Recommendation (a): identifier kept with its IOP v4.3 meaning; v4.3 constraints restored in own words: conformance to the Extended ISO BMFF On-Demand profile (clause 8.9, number unchecked), one Indexed Self-Initializing Media Segment with Part 2 indexed addressing, `SegmentBase@indexRange`, MPD information table with `SegmentBase` instead of the v4.3 `SegmentTemplate` error; "unless superseded by an IOP v5 profile decision" deleted | F | `#ondemand-profile`, `#ondemand-profile-mpd`, `#service-offering`; P3-R016, R017, R020, R021 rebound, P3-R030 new | C1 | resolved; Conformance Software item in `handoff-p3.md` |
| D-P3-02 | Mixed on-demand: identifier and per-Period signalling | Recommendation option 1 (decided together with D-P2-10): `MPD@profiles` carries `http://dashif.org/guidelines/dash-if-mixed` (the spelling of v4.3 Table 1, Part 1 Annex A and the Conformance Software, so Part 1 needs no change); each Adaptation Set signals a live or on-demand profile in its own `@profiles` or in that of each Representation (P3-R028); all Representations of a Period use one kind (P3-R035); `MPD@profiles` should also list the identifiers used (P3-R036). Interoperability kept: the v4.3 3.10.4 spelling `dash-if-mixed-ondemand` is "should not" for content (P3-R037) and equivalent for clients (P3-R038). `Period@profiles` is reported as a schema error | F (A) | `#mixed-on-demand`; P3-R028, R029 rebound, P3-R035 to R038 new, P3-R001 retired | C1 | resolved; Conformance Software item in `handoff-p3.md` |
| D-P3-03 | Live-only attributes in static MPDs; AST; ATO | Recommendation (a): "should not" for `@timeShiftBufferDepth` and `@suggestedPresentationDelay` for every on-demand service (P3-R014 "shall not with live structures" withdrawn); `MPD@availabilityStartTime` permitted (P3-R007 withdrawn); `@availabilityTimeOffset`/`@availabilityTimeComplete` "should not" by reference to Part 2 P2-R170 (the lost v4.3 ATO sentence). Validator severity of `P3_TIME_SHIFT_BUFFER_DEPTH_PRESENT` and `P3_SUGGESTED_PRESENTATION_DELAY_PRESENT`: WARNING | F | `#common-mpd-requirements`; P3-R002 rebound; P3-R005, R006, R007, R014 retired | C1 | resolved |
| D-P3-04 | `sidx` field values, `@subsegmentAlignment`, `@subsegmentStartsWithSAP` (#51) | Recommendation: profile rules in Part 3, indexed addressing in Part 2. Single `sidx` (P3-R018) tied to Part 2 `#index-segment-structure`; every subsegment referenced (P3-R019); the Part 2 field values ("should") are "shall" for the profile (P3-R031); `@subsegmentAlignment` true (P3-R032), `@subsegmentStartsWithSAP` 1 or 2 (P3-R033); P3-R022 retired (always met) | F, B | `#ondemand-profile`; P3-R018, R019 rebound, P3-R031 to R033 new, P3-R022 retired | C1 | resolved; Segment checks in `handoff-p3-to-p12.md` |
| D-P3-05 | Seeking, trick modes, restart, `#t=` | Recommendation: no Part 3 rules. New informative clause; trick-mode signalling and client behaviour in Part 11 `#trick-mode` | F | `#seeking-trick-modes` | C1 | resolved; Part 11 ownership and `#t=`/restart (#77, #82) in `handoff-p3.md` |
| D-P3-06 | Live-to-on-demand home; non-zero first Period start | Part 4 owns the procedure (`#live-to-vod`); Part 3 states the static result with references to Part 2 and Part 4. The assumed exception for the first Period start is obsolete: live2vod sets `Period@start` to 0 and the `@presentationTimeOffset` to the earliest presentation time (Part 2 resolution of D-P3-06) | F, C | `#live-to-ondemand`, `#period-timing`; P3-R008 retired | C1 | resolved |
| D-P3-07 | Preferred addressing; v4.3 Table 5 | Recommendation: state differences from Part 2 only. Live-profile Segment structures are Part 2 simple/explicit addressing (P3-R013); Table 5 replaced by references to the Part 2 SegmentTemplate parameter table and addressing clauses; the On-Demand Profile table (v4.3 Table 6) restored. No preferred mode beyond Part 2 `#segment-information-general` | F, B | `#ondemand-live-profile-structures`, `#ondemand-profile-mpd`; P3-R013, R020 rebound | C1 | resolved |
| D-P3-08 | Presentation duration | Follow Part 2: last Period duration by `Period@duration`, `MPD@mediaPresentationDuration` or both (P2-R012, R017); P3-R003 (restated) and P3-R009 (stricter, contradicted Part 2) retired; validator no longer reports `P3_LAST_PERIOD_DURATION_MISSING`. Period start determinable (P3-R023) and consistent (P3-R034) for multi-Period content | F, C | `#common-mpd-requirements`, `#period-timing`, `#service-offering`; P3-R023 rebound, P3-R034 new | C1 | resolved |
| D-P3-09 | Gaps in on-demand SegmentTimeline | Follow D-P2-03: signalled gaps permitted (Part 2 `#signalled-gaps`, client behaviour `#gap-client-behaviour`); coverage by reference (P3-R010 retired); `P3_PERIOD_NOT_COVERED` removed (the Part 2 validator reports such gaps as a warning) | F, C | `#period-timing`, `#segment-information-derivation`; P3-R010, R011 retired | C1 | resolved |
| D-P3-10 | Part 3 client rules | Synchronization rule moved to Part 2 P2-R196 (P3-R012 retired); generic client description replaced by references (P3-R025 retired); on-demand specific index retrieval kept (P3-R026) | F | `#client-operation`, `#segment-information-derivation` | C1 | resolved |
| D-P3-11 | DVB-DASH notes | Recommendation "verify or remove": the specific DVB-DASH claims (single BaseURL, codec rules, no mixed profile) could not be verified against TS 103 285 in this work and were removed; the notes now say only that DVB-DASH has its own on-demand profile and that content targeting DVB-DASH players follows it | F | `#doc-references`, `#mixed-on-demand` (notes) | C1 | resolved |

## Handoff Part 2 to Part 3 (`handoff-p2-to-p3.md`)

| # | Resolution | Anchor / IDs | Commit |
|---|---|---|---|
| 1 | Restated duration rule removed; reference to Part 2 `#first-last-period-timing` | `#common-mpd-requirements`, `#period-timing`; P3-R003, R009 retired | C1 |
| 2 | "including any gaps" kept with reference to `#signalled-gaps` and `#gap-client-behaviour`; addressing and coverage by reference to `#segment-information`, `#segment-list-computation`, `#necessary-references-static` | `#segment-information-derivation`, `#period-timing`; P3-R010, R011 retired | C1 |
| 3 | Sentence replaced by a reference; P3-R012 retired "moved to P2-R196" | `#segment-information-derivation` | C1 |
| 4 | On-demand index retrieval kept (P3-R026); the rest refers to Part 2 `#segment-list-computation`, `#segment-time-mapping`; P3-R025 retired | `#client-operation` | C1 |
| 5 | Per-Adaptation-Set signalling; one spelling `dash-if-mixed` (Part 1 Annex A unchanged) | `#mixed-on-demand`; P3-R028, R035 to R038 | C1 |
| 6 | Profile items state the profile rules and refer to `#indexed-addressing` and `#index-segment-structure`; P3-R017, R018 kept as profile items (they coincide with P2-R038, P2-R192 and are what the Conformance Software checks for the identifier); unnecessary references with indexed addressing follow Part 2 | `#ondemand-profile` | C1 |
| 7 | `#period-timing` refers to `#first-last-period-timing` and `#static-services`; no exception for converted content | `#period-timing`, `#live-to-ondemand`; P3-R008 retired | C1 |
| 8 | P3-R002 requires conformance to `#static-services` (P2-R111 to R114, R170, R197); restated rules retired | `#common-mpd-requirements` | C1 |
| 9 | New clause on the on-demand side of the conversion, with references to Part 2 `#static-services` and Part 4 `#live-to-vod` | `#live-to-ondemand` | C1 |
| 10 | Rationales now cite the current P2 IDs (P2-R012, R017, R022, R112 to R114, R170, R192, R193, R196, R197, R198) | `tools/reconciliation/part03_annotations.tsv` | C1 |

## Handoff Part 4 to Part 3 (`handoff-p4-to-p3.md`)

| # | Resolution | Commit |
|---|---|---|
| 1 | Confirmed: `MPD@availabilityStartTime` may be present (P2-R197, referenced in `#common-mpd-requirements` and `#live-to-ondemand`) | C1 |
| 2 | Confirmed: `MPD@minimumUpdatePeriod` absent (P2-R113), `MPD@timeShiftBufferDepth` "should not" (P2-R114); `P3_TIME_SHIFT_BUFFER_DEPTH_PRESENT` is a WARNING in every case (the ERROR variant `P3_LIVE_STRUCTURE_DYNAMIC_ATTRIBUTE` is removed) | C1 |
| 3 | Confirmed: simple and explicit addressing permitted (P3-R013); Part 3 does not restrict on-demand services to indexed addressing; the DASH-IF On-Demand Profile applies only when it is signalled | C1 |
| 4 | Confirmed: signalled gaps permitted; gap-free set only if declared (`#live-to-ondemand`) | C1 |
| 5 | Confirmed by reference to Part 4 `#live-to-vod-offering` (no new Part 3 rule) | C1 |
| 6 | Confirmed: Part 2 `#first-last-period-timing`; with both present they agree (P2-R016). The `live2vod-scheduled-static.mpd` example passes the Part 3 validator; it is now a Part 3 expectation (`{}`) in `tests/mpd-expectations.yaml` | C1 |

## Part 13 review, section "Part 3" (`handoff-p13.md`)

| # | Resolution | Commit |
|---|---|---|
| 1 | Done (see Part 2 handoff item 1) | C1 |
| 2 | Done (see Part 2 handoff items 2 and 4) | C1 |
| 3 | Done: Adaptation Set or Representation `@profiles`; identifier `dash-if-mixed`; `profile-dashif-ondemand` kept with the v4.3 constraints | C1 |
| 4 | Part 3 refers to Part 11 and has no trick-mode rule; the Part 11 ownership question is in `handoff-p3.md` (Part 11 not edited) | C1, C2 |
| 5 | Done: `#live-to-ondemand` | C1 |
| Part 1 item 1 | No Part 1 change needed: Part 3 now uses the Part 1 spelling `dash-if-mixed` | C1 |

## Open question kept in Part 3 (plain language)

1. **Clause numbers and one semantic point of ISO/IEC 23009-1.** The clause numbers of the
   Extended ISO BMFF On-Demand profile (8.9) and of the Indexed Self-Initializing Media
   Segment (6.3.5.2) come from the edition cited by IOP v4.3, and the rule that a lower-level
   `@profiles` is a subset of the higher-level value is taken from secondary sources; the
   licensed text was not available to check them. The Part 3 rules do not depend on the
   answer (P3-R036 is a "should" that holds under either reading), so only the citations can
   change.

No other Part 3 question remains open: every item above is settled by IOP v4.3, the Part 2
and Part 4 editor's candidates, the live2vod guideline and the implementation evidence of the
Period@profiles investigation.

## Campaign 12: editor decisions (revision 0.5)

The IOPv5 editor's Campaign 12 instruction (blocks A to E, 2026-12-25) settles the remaining
Part 3 questions. Report: `docs/editor-candidate/c12/profiles-report.md`.

| Item | Decision | Implementation |
|---|---|---|
| Q1 (OQ-06, T-09) | Alternative B: the DASH-IF On-Demand Profile identifier keeps its IOP v4.3 meaning, with the 3.10.3 constraints and the 3.2.4 presence rules, unless a media-specific part specifies otherwise | `#ondemand-profile` sentence and new P3-R042; subclause `#ondemand-presence-rules`; Part 8 `@lang` for Adaptation Sets referenced by a Preselection is the exception; check P3_ONDEMAND_PRESENCE_RULES; P12-3-MPD-24 |
| FR-04 | Thumbnail Tile Adaptation Sets in on-demand content: a normative exception | New P3-R043 (may) and subclause `#ondemand-thumbnails`; validator exclusion; example `valid-on-demand-thumbnails.mpd`; P12-3-MPD-25 |
| 2.7 (OQ-05) | Accepted, subject to the profile inheritance and subset semantics (Q4) | P3-R041 unchanged; notes "ISO verification pending (V-09)" in `#mixed-on-demand` |
| 2.32 | Drafting clause removed at the review milestone | `#open-issues` removed; its row (clause numbers) is verification task V-01, with a note in `#ondemand-profile` |

## Campaign 12 final decisions D1 and D2 (revision 0.6)

Supplement to editor decision ED-12 (2026-12-26). Report: `docs/editor-candidate/c12/final-d12-report.md`.

| Item | Decision | Implementation |
|---|---|---|
| D1 | The explicit optionality in Part 8 (`@audioSamplingRate` "O", AudioChannelConfiguration "0..N") takes precedence over the IOP v4.3 3.2.4 presence rules (application of Q1) | `#ondemand-presence-rules` lists the three Part 8 exceptions; editor's note and interim warning removed; P3-R042 unchanged in wording; `P3_ONDEMAND_PRESENCE_RULES_PART8` withdrawn; `ondemand-presence-part8.mpd` positive; P12-3-MPD-24 keeps `P3_ONDEMAND_PRESENCE_RULES` |
| D2 | A Thumbnail Tile Adaptation Set is not required to signal `isoff-live:2011` because it uses a SegmentTemplate; no thumbnail profile identifier; the addressing exception is kept apart from the unresolved profile semantics, and no unverified profile rule is enforced | P3-R043 kept, note "ISO verification pending (V-50)"; P3-R045 retired with `P3_ONDEMAND_THUMBNAIL_PROFILES` (P12-3-MPD-26 retired); `#mixed-on-demand` profile rules do not apply to Thumbnail Tile Adaptation Sets (validator passes them over); `ondemand-thumbnail-profiles.mpd` positive; new positive `mixed-thumbnail-profiles.mpd`; Part 11 Note |
