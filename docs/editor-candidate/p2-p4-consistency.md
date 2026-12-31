# Part 2 / Part 4 consistency sweep (2026-12-24)

Branch `integration/work-p24` (base e6ab8a1). Part 2 (`specs/part02-core-cmaf/`, now revision
0.4) is the common reference; Part 4 (`specs/part04-live-low-latency/`, now revision 0.6)
references the Part 2 anchor and adds only live and low-latency specifics. The sweep covers
every rule that both parts state, and every rule that one part states and the other
references. Anchors are given without the file name: Part 2 anchors are in
`01-core-cmaf.inc.md`, Part 4 anchors in `00-live-services.inc.md` (live) and
`02-low-latency.inc.md` (`#ll-*`). IDs are those of `docs/reconciliation/part0{2,4}/requirements.yaml`
after this branch; "(was …)" gives the state at e6ab8a1. ISO/IEC clause numbers were not
checked (the standards library is not accessible); no licensed text is quoted.

Verdict: **consistent** (same rule, or one part only refers to the other), **duplicate**
(same rule stated twice; resolved by a reference), **contradiction** (different rules),
**gap** (a reference to text that did not exist, or a placeholder).

## Rule-by-rule sweep

| # | Topic | Part 2 (anchor, ID) | Part 4 (anchor, ID) | Verdict at e6ab8a1 | Fix applied |
|---|---|---|---|---|---|
| 1 | Definitions "available" and "availability window" | `#segment-availability-general` (exported `<dfn>`) | `#availability-window` (second exported `<dfn>` of both terms) | duplicate | Part 4 definitions removed; Part 4 refers to Part 2 |
| 2 | Computation of the availability window | `#segment-availability-general`: `now − TSBD` (or effective AST) to `now + ATO` | `#availability-window` steps 1 to 4, ATO "from SegmentBase, SegmentTemplate, SegmentList and BaseURL", placeholder link | duplicate, gap (placeholder; SegmentList not in the Part 2 list) | Part 4 states the live form in one paragraph and links Part 2 `#availability-time-offset`; placeholder and SegmentList removed |
| 3 | Clients may acquire signalled Segments, shall not acquire others, should retry | `#segment-availability-general` (P2-R166..R168) | `#availability-window` (P4-R021..R023) | duplicate | P4-R021..R023 retired; Part 4 refers to Part 2 and to `#live-robustness` |
| 4 | Availability attributes on the Representation level | `#segment-availability-general` P2-R169: shall not (Timing Model statement 41) | `#availability-window` P4-R020: same effective value shall, Adaptation Set level should (directions D and E, r8 9.X.4.5 item 5) | **contradiction** | Part 2 adopts the Part 4 rule: P2-R169 rebound (same effective values, shall), P2-R206 new (Adaptation Set level or above, should); listed in `#timing-model-differences`; P4-R020 rebound to the live-specific part (`MPD@timeShiftBufferDepth`) |
| 5 | Effective `@availabilityTimeOffset` | `#availability-time-offset` P2-R171: at most one applying element; effective value = that value (superseded 2026-12-26 by ED-12 supplement D5: offsets additive, P2-R171 retired, effective value of a delivery path defined, P2-R217; one shared computation for both validators) | `#availability-window`, `#ll-chunked-as` P4-R260, R262 (placeholder, H-1); validator sums BaseURL levels | gap (placeholder); consistent in substance (under P2-R171 the sum equals the single value) | links to `#availability-time-offset`; P4-R260 links the Part 2 term; validator docstring updated |
| 6 | `@availabilityTimeComplete` | `#availability-time-complete` P2-R172..R174 (only with ATO on the same element; `false` only with ATO > 0 finite; `true` not signalled) | `#ll-chunked-as` P4-R261 (effective `false`), P4-R262 (should on the Adaptation Set SegmentTemplate) | consistent | P4-R261 links Part 2 "chunked availability"; Part 4 example `ll-availability-not-on-adaptation-set.mpd` corrected (it put ATC without ATO on one element, which Part 2 forbids) |
| 7 | Low-latency Segment Adaptation Set: ATO and ATC absent | (permits absence) | `#ll-segment-as` P4-R106 | consistent | — |
| 8 | Forbidden techniques: `@availabilityTimeComplete` exception | `#forbidden-techniques` note cited r8 | `#ll-chunked-as` (H-2) | consistent, wrong source | Part 2 cites Part 4 `#ll-chunked-as` |
| 9 | Segment availability end time, time shift buffer | `#segment-availability-general` (refers to ISO/IEC 23009-1 only) | `#time-shift-buffer` P4-R025..R028, R180, R181 | consistent | Part 2 links Part 4 `#time-shift-buffer` |
| 10 | Necessary segment references in a dynamic MPD | `#necessary-references-dynamic` | `#time-shift-buffer`, `#live-mpd-snapshot-validity` | consistent | Part 2 note links both Part 4 clauses |
| 11 | UTCTiming presence | `#clock-sync` P2-R026: shall in a dynamic MPD; static not stated | `#live-sync-service` P4-R061, R063: shall if dynamic or `MPD@availabilityStartTime` present | consistent (Part 4 adds static with AST) | Part 2: a static MPD needs no UTCTiming, scheme rules apply if present; Part 4 states that the static case is its own addition |
| 12 | UTCTiming schemes | `#clock-sync` P2-R137, R159, R165: four schemes, `http-ntp` in low-latency services | `#live-sync-service` P4-R063 (Part 2 list), `#ll-so-requirements` P4-R083 (`http-xsdate`, `http-iso`, `http-ntp`) | consistent; validators differed (Part 4 had no scheme check) | Part 4 validator: `P4_UTC_TIMING_SCHEME_NOT_PERMITTED` (P4-R063), `P4_LL_UTC_TIMING_SCHEME` (P4-R083); same low-latency test as Part 2 |
| 13 | Client clock synchronization | `#clock-sync` P2-R027: client shall synchronize | `#live-sync-client` P4-R068: should use at least one method | **contradiction** | P4-R068 rebound: the Part 2 "shall" is referenced for dynamic presentations; "should" only for static presentations with AST |
| 14 | No default time source; report failure | `#clock-sync` P2-R028 | `#live-sync-client` P4-R066 | consistent | — |
| 15 | Leap seconds | `#dynamic-services` (effective AST); Timing Model statements 39, 40 handed to Part 4 | `#live-sync-service` P4-R208: should provide; `#ll-so-requirements` P4-R084: should | **contradiction** with the Timing Model "shall" (statement 39) that Part 2 handed over | P4-R208 rebound: shall unless the presentation does not remain accessible across a possible leap second; P4-R269 new (clients process it); P4-R084 retired as covered |
| 16 | `MPD@publishTime` presence and update | `#mpd-updates` | `#live-so-requirements` P4-R016 (presence and update) | duplicate | P4-R016 rebound to presence; update rule referenced in Part 2 |
| 17 | `#dynamic-services` reference to time synchronization | "time-synchronization rules in Part 4" | `#live-time-sync` | wrong reference (the rules are in Part 2) | Part 2 refers to its own `#clock-sync` |
| 18 | `@suggestedPresentationDelay` versus `@timeShiftBufferDepth` | validator `P2_DYNAMIC_TIMESHIFT_DELAY_CONFLICT` WARNING (no Part 2 rule) | `#presentation-delay` P4-R182 shall not; `P4_SUGGESTED_PRESENTATION_DELAY_TOO_LARGE` ERROR | validator verdicts differ | Part 2 code is now ERROR, basis P4-R182 |
| 19 | Live timing model: Segment availability start | `#segment-availability-general` (adjusted SAST = SAST − ATO) | `#live-timing-model` third bullet (no ATO) | consistent, incomplete | Part 4 bullet subtracts the effective ATO with a Part 2 link |
| 20 | Last Period duration and `MPD@mediaPresentationDuration` | `#first-last-period-timing`: either or both; if present it shall match the end of the last Period | `#live-to-vod-offering`: "when both are present, `MPD@mediaPresentationDuration` takes precedence" | **contradiction** (precedence implies the two may differ) | Part 4: when both are present they agree, as Part 2 requires |
| 21 | Dynamic MPD without MUP, duration and last Period duration | `#first-last-period-timing` | `#live-so-requirements` (P4-R017, not supported) | consistent | — |
| 22 | First Period start | `#first-last-period-timing` | `#live-period-timing` (P4-R004 retired in 0.5); `P4_FIRST_PERIOD_START_NEGATIVE` names Part 2 | consistent | — |
| 23 | Signalled gaps and the gap-free constraint set | `#signalled-gaps`, `#gap-free-constraints` (P2-R198, R202, R203) | `#live-segment-derivation`, `#live-robust-encoder-failure` (placeholders, H-3) | gap (placeholders) | real Part 2 anchors |
| 24 | Client behaviour for missing media | `#gap-client-behaviour` (P2-R199..R201, R204) | `#live-robust-encoder-failure` | consistent | Part 4 links `#gap-client-behaviour` (was `#gap-handling`) |
| 25 | Negative `S@r` | `#explicit-addressing` P2-R141 | `#live-segment-derivation`, `#live-mpd-add-content` | consistent | — |
| 26 | Segment duration variation | `#simple-addressing-inaccuracy` P2-R194, R195; `#segment-durations` | `#ll-adaptation-set` P4-R102 (linked the addressing clauses only) | consistent, imprecise link | P4-R102 also links `#simple-addressing-inaccuracy` and `#segment-durations` |
| 27 | Template identifiers | `#template-variables`: at least one of `$Time$`, `$Number$` | `#ll-adaptation-set` P4-R101 ("or"); `#live-to-vod-offering` P4-R230 | consistent; combination unsettled | Part 2 states that it adds no rule on combining them and records an Issue (see below) |
| 28 | ProducerReferenceTime placement | `#producer-reference-time` P2-R175 | `#ll-adaptation-set` P4-R094 (restated placement) | duplicate | P4-R094 rebound: at least one element, placed per Part 2 |
| 29 | Same-`@type` mappings on Adaptation Set and Representation | P2-R176 | P4-R256 | duplicate | P4-R256 retired |
| 30 | `ProducerReferenceTime@id` unique | P2-R178 | P4-R253 | duplicate | P4-R253 retired |
| 31 | `@wallClockTime` format | P2-R179 (shall, `xs:dateTime` with time zone) | P4-R254 (same shall, plus UTC should) | duplicate | P4-R254 rebound to the low-latency UTC recommendation |
| 32 | `@presentationTime` = PTO | P2-R181 (should) | P4-R098 (should) | duplicate | P4-R098 retired |
| 33 | Mapping offsets and consistency with the Segments | P2-R180: offsets `W − P/TS`, `U − m/TS`, same within one sample (shall) | `#ll-prft-linkage` restated the offsets; "differ only by rounding and by encoder drift"; P4-R255 (shall be consistent) | **contradiction** (drift is not within one sample) and duplicate | Part 4 paragraph replaced by a reference; P4-R255 retired |
| 34 | `@inband` true and `prft` boxes | P2-R180 (shall be the same mapping) | P4-R258: shall carry boxes, boxes "should" describe the same mapping | **contradiction** (should versus shall) | P4-R258 rebound to "shall carry boxes with the corresponding flags"; the mapping rule is Part 2's |
| 35 | `prft` `media_time` non-negative, version 1 | P2-R182 | P4-R259 | duplicate | P4-R259 retired |
| 36 | Edit lists with producer reference time (D-T-05) | P2-R183 (should not, every Representation with PRFT); Issue: field uses both readings | P4-R257 (should not, Low-Latency Adaptation Sets); Issue; resolution log said implementations "do not differ observably" | duplicate; the log contradicted the campaign 8 evidence (O-10) | P4-R257 retired; the Part 4 Issue refers to the Part 2 Issue; the Part 4 log wording corrected |
| 37 | Mapping tolerance in the validators | `P2_PRFT_MAPPING_DIFFERS` WARNING, 1 ms | `P4_LL_PRFT_MAPPING_DIFFERS`, `_CONFLICT` ERROR, 2 ms | validator verdicts differ | both WARNING above 2 ms (D-T-03 working value; D-T-01 recommendation to warn until the tolerance is agreed) |
| 38 | UTCTiming inside ProducerReferenceTime | `#clock-sync`: Part 2 schemes apply | `#ll-adaptation-set` P4-R096: identical to one in the MPD | consistent (Part 4 stricter for low latency) | — |
| 39 | HTTP status codes and redirections | `#segment-loss-handling`: no general text (H-6) | `#live-robust-general` refers to it; `#live-robust-http` live reactions | gap | Part 2 P2-R207 (RFC 9110 status codes), P2-R208 (follow redirections), from IOP v4.3 4.8.2.1; Part 2 links `#live-robustness` |
| 40 | Static presentation at the live MPD URL | Timing Model statement 85 (may remain at the same URL) | `#live-to-vod-transition` P4-R238, R240 (new URL should; same URL only under conditions, live2vod) | difference to the Timing Model not listed | Part 2 `#timing-model-differences` row added |
| 41 | Availability attributes in a static MPD | `#segment-availability-general` P2-R170 (should not) | `#live-to-vod-offering` (no statement) | consistent | — |
| 42 | Element-level `@timeShiftBufferDepth` (later editions) | not addressed | `#availability-window` note (only `MPD@timeShiftBufferDepth`) | consistent | — |
| 43 | Cross-part links | Part 2 links to Part 4: 7 | Part 4 links to Part 2: 40 | 3 placeholders | every cross-part link with an anchor in either part (45) resolves to an anchor of the target source (script check) |

## Contradictions found and fixed

1. Representation-level availability attributes (row 4): Part 2 forbade them, Part 4 required
   only equal values. Part 2 now has the Part 4 rule and lists the change from the Timing
   Model. This is a change of a Timing Model statement (41) on the authority of editor
   directions D and E and the r8 and packager evidence; it is flagged for editor review.
2. Client clock synchronization "should" in Part 4 against "shall" in Part 2 (row 13).
3. LeapSecondInformation "should" in Part 4 against the Timing Model "shall" handed to Part 4
   (row 15).
4. "`MPD@mediaPresentationDuration` takes precedence" in Part 4 against "shall match" in
   Part 2 (row 20).
5. Encoder drift allowed between the element and the box mapping in Part 4 against "within one
   sample" in Part 2 (row 33).
6. "Should describe the same mapping" in Part 4 against "shall be the same" in Part 2 (row 34).
7. D-T-05 evidence wording in the Part 4 log against the Part 2 Issue (row 36).
8. Validator verdicts on shared rules (rows 12, 18, 37), and the Part 4 example that Part 2
   rejected (row 6).

## Validator consistency

`tests/mpd-expectations.yaml` lists the Part 4 examples of shared rules under the Part 2
validator and the Part 2 examples under the Part 4 validator. On every shared rule both
validators now accept, warn or reject together:

| Rule | Examples (positive / negative) | Part 2 code | Part 4 code |
|---|---|---|---|
| same effective availability values | P2 `availability-representation-level-same` / P2 and P4 `availability-window-differs` | `P2_AVAILABILITY_WINDOW_DIFFERS` (ERROR) | `P4_AVAILABILITY_WINDOW_DIFFERS` (ERROR) |
| Adaptation Set level recommended | P2 `availability-representation-level`, `-same`, P4 `availability-on-representation` | `P2_AVAILABILITY_REPRESENTATION_LEVEL` (WARNING) | `P4_AVAILABILITY_ON_REPRESENTATION` (WARNING) |
| ATC only with ATO; low-latency AS level | P4 `ll-availability-not-on-adaptation-set` (Part 2 valid, Part 4 warning) | — | `P4_LL_AVAILABILITY_NOT_ON_ADAPTATION_SET` (WARNING) |
| PRFT mapping | P2 `prft-mapping-within-tolerance` / P2 `prft-mapping-differs`, P4 `ll-prft-mapping-differs`, `ll-prft-mapping-conflict` | `P2_PRFT_MAPPING_DIFFERS` (WARNING) | `P4_LL_PRFT_MAPPING_DIFFERS`, `_CONFLICT` (WARNING) |
| PRFT `@id`, `@wallClockTime`, `@presentationTime` | P4 `ll-prft-id-not-unique`, `ll-prft-wall-clock-time-format`, `ll-prft-presentation-time` | `P2_PRFT_ID_DUPLICATE`, `P2_PRFT_WALLCLOCK_FORMAT` (ERROR), `P2_PRFT_PRESENTATION_TIME_NOT_PTO` (WARNING) | `P4_LL_PRFT_ID_NOT_UNIQUE`, `_WALL_CLOCK_TIME_FORMAT` (ERROR), `_PRESENTATION_TIME` (WARNING) |
| UTCTiming schemes | P4 `ll-utc-timing-http-ntp` / P2 `utctiming-scheme-ntp`, `utctiming-http-ntp-not-low-latency`, P4 `utc-timing-scheme-not-permitted` | `P2_UTCTIMING_SCHEME_INVALID` (ERROR) | `P4_UTC_TIMING_SCHEME_NOT_PERMITTED` (ERROR) |
| low-latency scheme subset (Part 4 only) | P4 `ll-utc-timing-scheme` (Part 2 valid) | — | `P4_LL_UTC_TIMING_SCHEME` (ERROR) |
| `@suggestedPresentationDelay` < TSBD | P4 `suggested-presentation-delay-too-large` | `P2_DYNAMIC_TIMESHIFT_DELAY_CONFLICT` (ERROR) | `P4_SUGGESTED_PRESENTATION_DELAY_TOO_LARGE` (ERROR) |
| `MPD@publishTime` | P4 `publish-time-missing` | `P2_DYNAMIC_PUBLISHTIME_MISSING` (ERROR) | `P4_PUBLISH_TIME_MISSING` (ERROR) |
| valid services | P4 `valid-live`, `valid-low-latency-chunked`, `valid-low-latency-segment` | accepted | accepted |

Rules that only one part states (for example the low-latency service description, segment
duration limits, Adaptation Set `@id` in updated MPDs, or the Part 2 addressing rules) are
checked only by the validator of that part; the other validator is silent on them, which is
not a conflicting verdict. All new examples are schema-valid under the 5th and 6th edition
schemas (`tests/mpd-schema-expectations.yaml`).

## `$Number$` and `$Time$` in one template

Question: may a `SegmentTemplate@media` contain both `$Number$` and `$Time$`?

- The Timing Model (statements 120 and 124) requires "either the `$Time$` or `$Number$`
  template variable".
- IOP v4.3 derives the Segment URL with `$Number$` if present and otherwise `$Time$`, which
  presumes at most one in use.
- r8 9.X.4.3 reads "`$Number$` and `$Time$`" in one place and "or" elsewhere; Part 4 resolved it
  as "or" (r8 reconciliation item 4, P4-R101).
- The MPD schema (5th and 6th edition) types `@media` as a string and cannot decide it; the
  public DASH-IF Conformance schematron has no rule on it.
- The dashcheck documentation states that ISO/IEC 23009-1 forbids the combination; the
  standard text could not be checked, so this is unverified.

The public sources do not settle it. Part 2 states that at least one is required, adds no
rule on combining them, and records the question in an Issue in `#template-variables`
(P2-R188, which would have permitted both, stays retired). Part 4 uses one identifier.

## Open questions kept (plain language)

1. **Edit lists and `prft` media time (D-T-05).** Is the `media_time` of a `prft` box
   counted before or after the track's edit list? The public text does not say and packagers
   do both. Recorded once, in Part 2 `#producer-reference-time`; Part 4 refers to it.
2. **`$Time$` and `$Number$` together** (above). Needs the licensed ISO/IEC 23009-1 text or
   an MPEG answer.
3. **Unchecked ISO/IEC 23009-1 clause numbers.** Marked "number unchecked" in both parts.
4. **Low-latency profile identifier registration.** Whether
   `http://www.dashif.org/guidelines/low-latency-live-v5` (from r8) is registered, and whether
   it should use the `dashif.org` host like the other DASH-IF identifiers (Part 1).

The ProducerReferenceTime comparison tolerance (2 ms) is a working value of D-T-03, not an open
question of this sweep; it is recorded in both validators and in `handoff-p24-to-p12.md`.
