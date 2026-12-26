# Part 2 resolution log (editor directions of 2026-12-24)

Reconciles the Part 2 items of the decision register and the WG discussion package
(`_assets/iopv5/campaign3/WG-DISCUSSION-PACKAGE-PART2-PART4.md`, campaign 8
`TIMING-DECISIONS.md`, the Part 13 review `handoff-p13.md`) with the IOPv5 editor
directions A to H. "Commit" refers to branch `integration/work-p2`; C1 = the commit
"Part 2: implement editor directions A to H in the Bikeshed sources", C2 = the commit
with this log. Anchors are in `specs/part02-core-cmaf/01-core-cmaf.inc.md`; IDs in
`docs/reconciliation/part02/requirements.yaml` (each changed record carries the
direction in its `history` or `retired_because`).

Status: **resolved** (closed with traceability), **open** (kept as a plain-language
Issue in Part 2), **handoff** (resolution needs another part; recorded in a handoff file).

## Part 2 decision items

| Item | Question | Resolution | Direction | Where implemented | Status |
|---|---|---|---|---|---|
| D-P2-01 / PC-P2-01 | `@availabilityTimeComplete` forbidden (TM) or allowed for chunked delivery (r8) | Allowed under general MPEG-DASH semantics: only with `@availabilityTimeOffset` on the same element, `false` only with a positive finite effective offset, `true` not signalled; no dependency on a Part 4 Adaptation Set type; P2-R132 retired | D | `#availability-time-complete` (P2-R172 to R174), `#forbidden-techniques` note; C1 | resolved; Part 4 handoff item 2.3 |
| #41 (and P1 item 5, #60) | Several `@availabilityTimeOffset` values: sum or deepest level | MPEG-DASH semantics described (inheritance within segment information, addition with BaseURL; clause number unchecked); interoperability rule: one value per path, so both readings give the same effective value (option iii, implementation evidence shaka/dash.js) | D | `#availability-time-offset` (P2-R171), validator `P2_AVAILABILITY_TIME_OFFSET_MULTIPLE`; C1 | resolved; **superseded 2026-12-26 by ED-12 supplement D5** (row below) |
| ED-12 supplement D5 (2026-12-26) | Editor direction: availability time offsets are additive, not overwritten | Restriction to one value per path removed (P2-R171 retired). Effective value of a delivery path = segment information contribution (inheritance; a repeated or lower-level value replaces, not adds) + the values of the BaseURL elements used to resolve the URL (alternatives not combined); INF absorbing; 0 adds nothing. One shared computation for the Part 2 and Part 4 validators (`tools/validation/availability_offset.py`). Client rule P2-R217. Unverified details as notes V-55 to V-59; findings that depend on them are `P2_AVAILABILITY_TIME_OFFSET_READING` / `P4_AVAILABILITY_TIME_OFFSET_READING` warnings (P12-2-CLI-29, experimental). `P2_AVAILABILITY_TIME_OFFSET_MULTIPLE` is an INFO observation | D (as revised by D5) | `#availability-time-offset` (P2-R217, notes V-55 to V-59), `#timing-model-differences`; Part 4 0.9; Part 12 0.13; `docs/editor-candidate/c12/final-d5-report.md` | resolved, ISO pending |
| P1 items 1 to 4 | Elements and levels of the availability attributes; value rules | Revision 0.4: same effective values for every Representation of an Adaptation Set (P2-R169, shall) and Adaptation Set level or above (P2-R206, should), in place of the TM 41 prohibition; listed in `#timing-model-differences`; attributes on SegmentTemplate/SegmentBase/BaseURL as in the schema; value rules above | D, E | `#segment-availability-general`; C1, revision 0.4 | resolved; Part 4 applies the low-latency values |
| D-P2-02 / PC-P2-02 | UTCTiming shall or should; scheme list; inside ProducerReferenceTime | Option (a): shall in dynamic MPDs; four TM schemes; `http-ntp` in low-latency services only; no `ntp:2014`; no default time source; the scheme rule applies also to UTCTiming inside ProducerReferenceTime (open point closed, Part 13 finding 5) | E | `#clock-sync` (P2-R026 to R028, R137, R159, R165); C1 | resolved; Part 4 handoff 2.1 |
| D-P2-03 / PC-P2-03 | Gaps in segment references | Option (b) as directed: signalled gaps permitted with explicit addressing; overlaps forbidden; missing segments still forbidden; client behaviour for gaps and missing media defined; stricter gap-free constraint set with identifier `http://dashif.org/guidelines/gap-free-v5` after evaluating existing identifiers (ISO profiles, CMAF brands, earlier DASH-IF identifiers, Part 4 low-latency identifier, DVB, period-continuity descriptor) | C | `#signalled-gaps`, `#gap-client-behaviour`, `#gap-free-constraints`, `#necessary-references-*`, `#segment-loss-handling` (P2-R022, R023, R126, R127, R160, R198 to R204); validator; C1 | resolved; identifier to be entered in the DASH-IF identifier catalogue at publication |
| D-P2-04 / PC-P2-04 | Period connectivity text | Option (a): TM text; connectivity and continuity are the only inter-Period signalling (existing MPD descriptors) | C | `#period-connectivity-general` note; C1 | resolved |
| D-P2-05 / PC-P2-05 | Samples on Period boundaries; new decodability rule P2-R158 | Client rules of the TM kept; P2-R158 retired: no decoding-dependency restriction beyond the established model (self-contained Periods, SAP signalling, the overlapping segment is referenced by the Period, seamless decoding only via connectivity/continuity) (Part 13 finding 6) | C | `#samples-on-period-boundaries` note; C1 | resolved |
| D-P2-06 / PC-P2-06 | Period splitting normative or informative | Option (a): informative; random access and splitting constrained only by the derived rules (coverage, addressing-mode start/end rules, connectivity); no blanket RAP restriction; `default_KID` example | C | `#period-splitting`, `#good-multi-period`; C1 | resolved |
| D-P2-07 / PC-P2-07 | Addressing restrictions; later-edition features | TM rules kept; SegmentList named; `@endNumber`, `@k`, `S@p`, `Pattern`, `$SubNumber$`/`@endSubNumber`, `@pdDelta` not used unless another part permits them (Part 5 permits `@pdDelta`); inheritance, template identifiers, durations, unnecessary references, index segment structure, inaccuracy, start-point moves, conversion, parameter table added | B | `#segment-list`, `#segment-addressing-features`, `#segment-information-inheritance`, `#template-variables`, `#segment-durations`, `#unnecessary-segment-references`, `#index-segment-structure`, `#simple-addressing-inaccuracy`, `#segment-list-computation`; C1 | resolved (Part 13 open question 2 closed) |
| D-P2-08 Q1 / PC-P2-08 | Which parts require CMAF; container or media profile | Container compliance sufficient; media profiles only where Parts 7 to 9 require them; all exceptions and exclusions listed (Part 13 finding 1: nine features) | A | `#cmaf-structural-model` (P2-R002), `#cmaf-exceptions` (P2-R205); C1 | resolved |
| D-P2-08 Q2 | Replace or reference the TM | Replace: Part 2 is the common reference, Part 4 live-specific; migration of all 131 statements and all clauses, prepared deprecation notice (not executed) | A | `#scope`, `#timing-model-differences`; `timing-model-migration.md`; C1, C2 | resolved; Part 4 handoff section 1 |
| D-P2-09 | Stand-alone text timing | Option (a): kept in Part 2 as a listed CMAF exception; Part 9 still excludes sidecar files | A | `#cmaf-exceptions`, `#standalone-text-timing` (P2-R129, R130); C1 | resolved |
| D-P2-10 | Multi-Period profile signalling | `Period@profiles` does not exist: identifiers in `MPD@profiles` or Adaptation Set/Representation `@profiles`; mixed on-demand per Adaptation Set in Part 3; earlier identifiers not redefined | A, F | `#multi-period-profile-signalling` (P2-R106); C1 | resolved; Part 3 handoff 5 |
| D-P2-11 | Confirm restrictions stricter than DASH | Confirmed as part of the directions: P2-R012 (changed), R020, R026, R031, R041, R131 kept; R132 replaced (D); the group (coverage with gap exception, no multiplexing, `@indexRange`, no static MUP, no missing segments, 2^53 − 1, no Y/M units) kept | A to E | inventory dispositions `keep`; C1 | resolved |
| D-P2-12 | References and clause numbers | Option (a): stay on ISO/IEC 23009-1:2022 and 14496-12:2022 (ISOBMFF date corrected from "2024"); `mdhd` and 2^53 − 1 confirmed; unchecked clause numbers marked "number unchecked" | A | `.bs` biblio, `#scope`, P2-R039, R134; C1 | open (clause numbers need the licensed text; see `#open-issues`) |

## Timing decisions (campaign 8) and register items

| Item | Resolution | Where | Status |
|---|---|---|---|
| D-T-01 / I-3 | PRFT on the Adaptation Set, or on every Representation with the same mapping | `#producer-reference-time` P2-R175 | resolved |
| D-T-01a | No conflicting same-`@type` mappings on AS and Representation | P2-R176 | resolved |
| D-T-02 | Linkage by Representation, `reference_track_ID`, flags/`@type`; one PRFT per `@type` and level; unique `@id` | P2-R177, R178 | resolved |
| D-T-03 | Offset arithmetic in seconds, consistency within one sample | P2-R180 | resolved (validator tolerance 2 ms, shared with Part 4, is a working value; differences above it are warnings) |
| D-T-04 | `@presentationTime` = PTO as "should"; replaces proposed P4-R098 | P2-R181 | resolved; Part 4 handoff 2.8 |
| D-T-05 | `prft` `media_time` before or after the edit list | Interim "should not" use timeline-shifting edit lists with PRFT (P2-R183) | **open** (Issue in `#producer-reference-time`) |
| D-T-06 | `@wallClockTime` as `xs:dateTime` with time zone | P2-R179 | resolved |
| D-T-07 | `media_time` non-negative, version 1 when 2^32 can be reached | P2-R182 | resolved |
| D-P3-06 | Static first Period start for converted content | No exception: live2vod sets `Period@start` to 0 and PTO to the start time | resolved; Part 3 handoff 7 |
| D-P3-10 | Client synchronization rule | Moved to Part 2 (P2-R196) | resolved; Part 3 handoff 3 |
| Part 4 P3 ("and" or "or" in P4-R101) | Part 4 uses "or". Part 2 requires at least one of `$Time$`/`$Number$` and adds no rule on combining them; whether ISO/IEC 23009-1 permits both is unchecked | `#template-variables` (Issue) | **open** (question 3 below) |
| Part 4 P4 | Measurable simple-addressing variation | ±50 % normative in Part 2 (P2-R195) | resolved; Part 4 handoff 2.6 |
| Part 4 P2, P10 | PTA and WCA formulas | Part 2 defines the mapping; corrected formula given in the Part 4 handoff | handoff |
| Part 4 P7 | Low-latency scheme restriction | Consistent with Part 2 (`http-ntp` only in low latency) | handoff |
| Part 4 P11 | ATO in r8 9.X.4.4 item 3 | Out of Part 2 scope; the effective value of Part 2 applies | handoff |
| W0 | Source status of r8 | Part 2 cites r8 only for `http-ntp` and as background for chunked availability; the status is documented by Part 4 | handoff |
| Part 13 finding 3 | Static last Period duration | P2-R012/R017 per ISO/IEC 23009-1 semantics and live2vod | resolved |
| Part 13 finding 4 | Addressing details (SegmentList, template identifiers, `@pdDelta`, later features, ContentComponent) | see D-P2-07 and D-P2-08 Q1 | resolved |
| Part 5 IF-5 `Period@duration` (Part 13 open question 4) | A static MPD may give the last Period duration by `MPD@mediaPresentationDuration` only, so the Part 5 rule no longer conflicts with Part 2 | P2-R012 | resolved |
| live2vod | Incorporated: static MPD result (`#static-services`, P2-R012, R017, R114, R197), signalled gaps kept, client gap behaviour; conversion procedure and transition to Part 4 | `#static-services`, `#gap-handling`; Part 4 handoff 2.10 | resolved / handoff |

## Open questions kept in Part 2 (plain language)

1. **Edit lists and producer reference time.** It is not settled whether the
   `media_time` of a `prft` box is measured before or after the track's edit list.
   The public texts of ISO/IEC 14496-12 and 23009-1 available to the editors do not
   say, and packagers in the field use both readings, so the computed offset differs by
   the edit-list shift. Only MPEG can confirm the intended reading.
2. **Clause numbers of ISO/IEC 23009-1.** Several cited clause numbers come from
   earlier editions and could not be checked because the licensed text of the cited
   edition was not available; they are marked "number unchecked".
3. **`$Time$` and `$Number$` in one template.** The Timing Model says "either", the
   IOP v4.3 derivation uses `$Number$` if present and otherwise `$Time$`, and neither the
   MPD schema nor the public conformance rules decide whether both may appear in one
   `@media` template. Only the licensed text of ISO/IEC 23009-1 or MPEG can answer it.
   Services that want the widest interoperability use one of them.

Process item (not a technical question): the new identifier
`http://dashif.org/guidelines/gap-free-v5` is to be entered in the DASH-IF identifier
catalogue when Part 2 is published.

## Revision 0.4: reconciliation with Part 4 (2026-12-24)

Branch `integration/work-p24`; details in `p2-p4-consistency.md`, identifier changes in
`handoff-p24-to-p12.md`. Part 4 now references the Part 2 anchors for availability, the
effective availability time offset, chunked availability, ProducerReferenceTime, gaps,
clock synchronization, MPD updates and the duration of the last Period.

| Change | Where | IDs |
|---|---|---|
| Representation-level availability attributes accepted with the same effective values; Adaptation Set level recommended; Timing Model difference added | `#segment-availability-general`, `#timing-model-differences` | P2-R169 (rebound), P2-R206 (new) |
| Static presentation at the live URL listed as a Timing Model difference | `#timing-model-differences` (link to Part 4 `#live-to-vod-transition`) | — |
| Static MPDs need no UTCTiming; scheme rules apply if present | `#clock-sync` | — |
| No rule on combining `$Time$` and `$Number$`; Issue | `#template-variables`, `#open-issues` | P2-R188 rationale |
| HTTP status codes and redirections (IOP v4.3 4.8.2.1; H-6) | `#segment-loss-handling` | P2-R207, P2-R208 (new) |
| Links to Part 4 `#time-shift-buffer`, `#live-mpd-snapshot-validity`, `#ll-chunked-as`, `#live-robustness` | `#segment-availability-general`, `#necessary-references-dynamic`, `#availability-time-complete`, `#forbidden-techniques`, `#segment-loss-handling` | — |
| Validator: `P2_AVAILABILITY_WINDOW_DIFFERS` (new, error), `P2_AVAILABILITY_REPRESENTATION_LEVEL` (warning), PRFT tolerance 2 ms, `P2_DYNAMIC_TIMESHIFT_DELAY_CONFLICT` (error, Part 4 P4-R182) | `validate_part2_core_cmaf_mpd.py` | P2-R169, P2-R206, P2-R175, P2-R176 |

Handoff items of `handoff-p2-to-p4.md`: all done in Part 4 revision 0.6; the status of
each item and its Part 4 anchor are recorded in that file.

## Campaign 12: editor decisions (revision 0.6)

The IOPv5 editor's Campaign 12 instruction (blocks A to E, 2026-12-25), profiles stream. Report:
`docs/editor-candidate/c12/profiles-report.md`.

- Recommendation 2.3 (OQ-21): `#cmaf-exceptions` item 4 (P2-R216) covers absence at all levels
  of the segment information; an inherited `@timescale` applies; the CMAF track constraints do
  not apply to image Segments.
- Recommendation 2.6 (OQ-03): the strength depends on Q4 (V-08), so P2-R212 is "should not" with
  the note "ISO verification pending (V-08)", the check P2_TIMELINE_WITH_DURATION is a warning and
  P12-2-MPD-86 is experimental. The note separates an ISO-derived requirement from an additional
  IOP constraint.
- Q4 items 1, 2, 3 and 7: notes "ISO verification pending" for P2-R211 (V-08), P2-R212 (V-08),
  P2-R215 (V-09) and P2-R111, P2-R112, P2-R189, P2-R191, P2-R197 (V-01). Source-agreement status
  unchanged.
- Recommendation 2.32: `#open-issues` removed; its rows are OQ-01, OQ-02, OQ-04 and V-01 in
  `OPEN-QUESTIONS.md`. The Issue on edit lists and `prft` in `#producer-reference-time` (OQ-01,
  Q4 items 4 and 5) is replaced by the live stream with the note "ISO verification pending
  (V-20)"; that change comes with the live branch.
