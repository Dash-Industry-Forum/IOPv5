# Review fixes for Parts 2 and 3 (Part 2 revision 0.5, Part 3 revision 0.4)

Branch `integration/fix-p2p3` (base 758338b, the integrated editor's candidate). Input:
`_assets/iopv5/campaign9/review/REVIEW-P2-P3.md` (R23-01 to R23-20, Q1 to Q8) and the Part 2
findings of `REVIEW-P4.md` (R4-11, R4-12 Part 2 side, R4-14, R4-31, R4-32), plus two items of the
Part 13 coverage refresh sent by the coordinator. Every validator finding was reproduced with
the probe MPDs of `review/probes-p2-p3/` on 758338b before the fix and re-run after it; text
findings were checked against the Timing Model @6202416, IOP v4.3, live2vod @5618939, r8 and the
MPD schemas (dashcheck XSDs and the pinned 2022/2026 schemas of `tests/test_mpd_schema.py`).

Commits: C1 `03e19d8` (low-latency service), C2 `e0c464e` (timing and SegmentTimeline), C3
`0163445` (addressing), C4 `5335472` (availability, prft, UTCTiming, exclusions), C5 `b6e39d3`
(profiles, Part 3), C6 the commit with this file (revisions, change history, open issues, Part 12
catalogue, handoffs). Anchors are in `specs/part02-core-cmaf/01-core-cmaf.inc.md` (P2) and
`specs/part03-on-demand/01-on-demand.inc.md` (P3). Rule of the instructions applied throughout:
where a fix would rest only on ISO/IEC text recalled by the reviewer, the rule is a "should"
with an experimental check and one open question; IOP v4.3 and the Timing Model count as agreed
source text.

## Verdicts

| Finding | Verdict | Fix (anchor, ID, validator code, commit) or reason |
|---|---|---|
| R23-01 `@eptDelta` range | confirmed (probes p02, p03 accepted) | P2 `#simple-addressing`: `-@duration < @eptDelta <= 0` and `PTO + @eptDelta >= 0` (new P2-R209, editor-resolved B; derived from the coverage rule, the rule against unnecessary references and the non-negative sample timeline); Note in `#unnecessary-segment-references`; `P2_EPTDELTA_OUT_OF_RANGE` (ERROR); examples `simple-eptdelta-negative` (+), `-positive`, `-before-period`, `-negative-start` (−); C2 |
| R23-02 gaps between Periods | partly | Validator gap confirmed (p01 accepted). An ERROR in Part 2 would contradict the agreed early terminated Period (IOP v4.3, Cor.1 of 23009-1 2nd ed.; used by Part 4 `#live-robust-encoder-failure`). Fix: P2 `#period-timing-general` defines the early terminated Period; `#signalled-gaps` no longer says there are never gaps between Periods; the gap-free constraint set excludes it (new P2-R210); `P2_PERIOD_GAP` (WARNING) and `P2_GAP_FREE_VIOLATION`; P3-R034 (rebound) uses the derived start of the previous Period and V3 checks it (`P3_PERIOD_TIMING_INCONSISTENT`); examples `period-early-terminated`, `gap-free-early-terminated-period`, P3 `period-timing-inconsistent-derived-start`; C2, C5 |
| R23-03 derived last Period duration ≤ 0 | confirmed (p04, p05 accepted) | V2 `P2_PERIOD_ZERO_DURATION` (zero, P2-R010) / `P2_MPD_DURATION_MISMATCH` (negative, P2-R016); V3 `P3_LAST_PERIOD_DURATION_NOT_POSITIVE` (basis P2-R010/R016); examples `last-period-duration-zero`, `last-period-mpd-duration-before-start`, P3 `last-period-duration-not-positive`; C2, C5 |
| R23-04 `@profiles` subset / "or" | partly | The claim rule is confirmed from public DASH-IF text: IOP v4.3 2.4.2 (an MPD conforms to a profile only if it is in `MPD@profiles`; Adaptation Sets not including it are pruned; Annex A). P2-R106 rebound to "shall be in `MPD@profiles` and may additionally be on Adaptation Sets/Representations" (source v43); P3-R036 should → shall (v43), `P3_MIXED_PROFILE_NOT_IN_MPD` now ERROR; new P3-R039 (DASH-IF On-Demand identifier in `MPD@profiles`, `P3_ONDEMAND_PROFILE_NOT_IN_MPD`). The general subset relation of 23009-1 is recalled only: new P2-R215 "should" (open), experimental `P2_PROFILES_NOT_SUBSET`, open question. Examples: `mixed-profile-not-in-mpd` (now ERROR), `ondemand-profile-not-in-mpd`; C5 |
| R23-05 mixed identifiers vs V3 | confirmed | P3-R028 rebound: both identifier lists are examples, `cmaf:2019` named for live structures; Note: the DASH-IF On-Demand Profile checks apply to every indexed Representation of mixed content (P3-R035), and V3 does so; V3 accepts `cmaf:2019`. `isoff-ext-on-demand:2014` is not named in the text (identifier recalled only) but stays accepted by V3. Examples `mixed-ondemand-period-isoff-profile` (−), `mixed-live-period-cmaf-profile` (+); C5 |
| R23-06 "only the mixed identifier is redefined" | confirmed | P2 `#cmaf-exceptions` and `#multi-period-profile-signalling` name `dash-if-ondemand` and `dash-if-mixed`; C4 |
| R23-07 converted live service, simple addressing | confirmed (arithmetic) | P3 `#live-to-ondemand` bullet: `@eptDelta`/`@startNumber` per `#simple-period-start`; with `$Time$` the URLs stay only if the new start is a segment start point, otherwise conversion to explicit addressing, whose `$Time$` values match the live URLs when the live service had no `@eptDelta`; P2 `#static-services` Note says "normally kept". Informative, no ID; C5 |
| R23-08 `Initialization@range` unchecked | confirmed | `P2_INDEXED_INIT_RANGE_MISSING` (ERROR, P2-R040); `valid-indexed.mpd` and six indexed per-rule examples gain `Initialization@range`; example `indexed-initialization-range-missing`; C3 |
| R23-09 expired Period in positive dynamic example | confirmed | `publishTime` 00:05:00 in `valid-dynamic-multiperiod.mpd` and `utctiming-http-ntp-not-low-latency.mpd` (p0 intersects the time shift buffer; exception 3 of P2-R164 covers the S with `@r`). No dynamic unnecessary-reference check added: the exceptions of P2-R164 (future content, removal rules of Part 4) need MPD-update context; C5 |
| R23-10 dangling `Latency@referenceId` | confirmed | `@referenceId` removed from `availability-chunked-minimal.mpd` (not a Part 4 vector); C5 |
| R23-11 examples claim `isoff-on-demand:2011` | confirmed (Q2 settled by IOP v4.3 2.4.2: an Adaptation Set without `@profiles` inherits, so it must conform to every profile of `MPD@profiles`) | `valid-core-cmaf.mpd` signals `isoff-live:2011,cmaf:2019`; `valid-indexed.mpd` has `subsegmentAlignment="true" subsegmentStartsWithSAP="1"` and Initialization ranges; C3, C5 |
| R23-12 effective ATO per path | confirmed | P2 `#segment-availability-general`: one availability window per Adaptation Set and delivery path; P2-R169 rebound "for each delivery path"; effective availability time offset defined per Representation and BaseURL; V2 `effective_availability()` evaluates every BaseURL path; examples `availability-low-latency-baseurl` (+), `availability-path-differs` (−); C4 |
| R23-13 `$Number$` + `$Time$` | partly (r8 evidence confirmed; ISO sentence recalled only) | P2 `#template-variables`: "should not contain both" (new P2-R211, open), the descriptive "if both are used" kept; Issue records r8 9.X.4.3 item 3 and the Part 4 "or" reading; experimental `P2_TEMPLATE_NUMBER_AND_TIME`; example `template-number-and-time`; open question kept; C3 |
| R23-14 subsegment vs movie fragment | confirmed | IOP v4.3 3.10.3.4.2 equates them for the profile (agreed): P3-R019 rebound without the parenthesis; new P3-R040 "each subsegment shall consist of one CMAF Fragment" (v43); segment check P12-3-SEG-09; C5 |
| R23-15 later-edition features incomplete | confirmed (schema) | P2-R185 list extended with `S@pE`, `S@ssp`, SegmentSequenceProperties, `@tolerance`, FailoverContent (from the pinned 2022/2026 schemas; edition attribution not checked, stated in a Note); V2 detects them; examples `addressing-feature-failover-content`, `addressing-feature-tolerance` (6th-edition attribute; schema expectation per edition). `indexRangeExact` (present since the 2nd edition) and `SegmentBase@eptDelta` are not later-edition addressing features and were left out; C3 |
| R23-16 WARNING for "shall" | partly | `@duration` with SegmentTimeline: the Timing Model says only "is not present" (citing ISO 5.3.9.2, unchecked), so the smallest safe change is "should not" (new P2-R212, open) with `P2_TIMELINE_WITH_DURATION` mapped as an experimental warning and an open question. `P2_PRFT_MAPPING_DIFFERS`: rejected as a defect, it is already listed as experimental in Part 12 (`EXPERIMENTAL_CODES` of `part12_catalogue.py`, D-T-03 working tolerance); C3 |
| R23-17 vacuous `prft` shall | confirmed | P2-R182 rebound by hand: "`media_time` shall not be truncated: version 1 if the media time is 2^32 or larger" (testable against the sample times); the non-negative clause is a Note (unsigned field). D-T-07 intent kept; C4 |
| R23-18 trailing `S@r<0` after Period end | confirmed (p11) | V2 reports `P2_UNNECESSARY_SEGMENT_REFERENCE` (P2-R163); example `timeline-negative-repeat-after-end`; C2 |
| R23-19 negative `S@r` cannot be finalised | confirmed | P2-R144 rebound: an update may replace a negative `S@r` of the last S by the equivalent non-negative value (with R4-32); C2 |
| R23-20 identical URLs in both Periods | confirmed (low impact) | `valid-on-demand-multiperiod.mpd`: p1 `startNumber="11"`; C5 |
| R4-11 SAET | confirmed (IOP v4.3 formula) | P2 `#segment-availability-general` dfn "Segment availability end time" = SAST + TSB + d (IOP v4.3; ISO recalled), Note: the availability window is the conservative client view; no keyword, no ID; C4 |
| R4-12 element-level `@timeShiftBufferDepth` (Part 2 side) | confirmed | Note no longer states what Part 4 does: both pinned schemas (2022, 2026) have the attribute on SegmentBase/SegmentTemplate/BaseURL; Part 2 uses only the MPD attribute, Part 4 `#time-shift-buffer` constrains it; C4 |
| R4-14 ATO on the low-latency BaseURL | confirmed | P2 Note: "on the Adaptation Set level or above as recommended above" (P2-R206), matching the Part 4 wording; C4 |
| R4-31 "low-latency service" | confirmed | P2 `#terms-definitions` dfn `#low-latency-service` (profile identifier, or MPD/Period ServiceDescription with `Latency@target`); `low_latency_service()` follows it; examples `utctiming-http-ntp-low-latency-profile` (+), `utctiming-http-ntp-latency-without-target` (−); `handoff-fix23-to-fix4.md` F-1; C1 |
| R4-32 removal at the end | confirmed | P2-R144 (see R23-19): S elements may be removed or `S@r` decreased for content removed from the end as Part 4 `#live-mpd-remove-content` permits; C2 |
| Part 13: UTCTiming in static MPDs (with R4-08) | implemented as directed | P2 `#clock-sync`: "should" for a static MPD with `@availabilityStartTime` (new P2-R214, IOP v4.3 4.7.2), "shall" only for dynamic MPDs (P2-R026); `P2_UTCTIMING_MISSING_STATIC_AST` (WARNING); examples `static-availability-start-time-utctiming` (+), `-no-utctiming` (−); P3 `#live-to-ondemand` refers to it; the V2 expectation of the Part 4 example `live2vod-scheduled-static.mpd` records the warning; C4 |
| Part 13: CMAF exclusions without a requirement | implemented | `profile-other-iso` is normative for the MPEG-2 TS profiles: new P2-R213 (`mp2t-main:2011`, `mp2t-simple:2011` not signalled; `P2_PROFILE_MP2T`; example `profile-mp2t`). `cmaf-video-profiles` (a statement about the scope of Part 7) and `profile-dashif-legacy` (earlier identifiers state conformance to earlier guidelines) are marked informative in the text; C4 |

## Answers to the reviewer's questions

| Question | Status |
|---|---|
| Q1 `$Number$` and `$Time$` | open (Part 2 open-issues; interim "should not", experimental check) |
| Q2 Adaptation Set without `@profiles` and several MPD profiles | settled by IOP v4.3 2.4.2 (inherited, so it is checked against every profile it claims) |
| Q3 Extended On-Demand identifier | not needed for the fix: the identifier lists are examples and the DASH-IF On-Demand Profile checks apply to every indexed Period of mixed content; the clause-number question stays in the Part 3 open-issues row |
| Q4 Scope of `ProducerReferenceTime@id` uniqueness | not changed: MPD-wide uniqueness (P2-R178, D-T-02) is stricter than either reading and is an editor decision; not a review finding |
| Q5 `prft` and edit lists | open (unchanged) |
| Q6 `@duration` with SegmentTimeline; negative `S@r` on a non-last S | first part open (new Part 2 open-issues row); the second follows the Timing Model (agreed) and is not changed |
| Q7 `@tolerance` | not needed: the attribute is excluded (P2-R185) |
| Q8 `Period@duration` shorter than the distance to the next `Period@start` | settled by IOP v4.3 (early terminated Period); Part 2 describes it, Part 3 forbids it for on-demand content (P3-R034) |

## Open questions remaining (plain language)

1. Does ISO/IEC 23009-1 allow `$Time$` and `$Number$` in the same `SegmentTemplate@media`? (Part 2)
2. Does ISO/IEC 23009-1 forbid `SegmentTemplate@duration` when a SegmentTimeline is present? (Part 2, new)
3. Does ISO/IEC 23009-1 require every `@profiles` value of an Adaptation Set or Representation to appear also at the higher level? (Part 2, new)
4. Is the `media_time` of a `prft` box before or after the edit list? (Part 2, unchanged)
5. Should each Adaptation Set of mixed on-demand content also list `http://dashif.org/guidelines/dash-if-mixed` in its `@profiles`, since IOP v4.3 2.4.2 otherwise leaves it out of the mixed-profile check? (Part 3, new; found while fixing R23-04, not raised by the reviewer)
6. ISO/IEC 23009-1 clause numbers still to be checked against the licensed text (Parts 2 and 3, unchanged).

## Not changed

- The Part 4 text and validator (handled by the Part 4 review fixes; see `handoff-fix23-to-fix4.md`).
- No dynamic check of unnecessary segment references (R23-09 "consider"): the exceptions need the MPD update history.
- MPD-update rules (P2-R144) have no single-MPD example: they compare two MPD versions (Part 12 cross check P12-2-XV-17).
