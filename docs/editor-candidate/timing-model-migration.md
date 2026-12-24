# DASH-IF Timing Model: migration into IOP v5

Editor direction A (2026-12-24): Part 2 becomes the authoritative common technical
reference for the DASH-IF Timing Model; genuinely live-specific provisions go to Part 4.
This document shows the migration of every normative statement of the Timing Model and
of every Timing Model clause, and prepares (does not execute) the deprecation of the
separate Timing Model publication.

Source: `Guidelines-TimingModel` commit `6202416` (62024169ceab4272667bd08a0e2bf5973cefc402),
`_assets/iopv5/public-sources/timing-model-6202416/`. Statement numbering and extraction
method: `docs/reconciliation/part04/timing-model-coverage.md` (131 statements). Part 2
anchors refer to `specs/part02-core-cmaf/01-core-cmaf.inc.md` on branch
`integration/work-p2` (revision 0.3).

## Coverage summary

| Home | Statements |
|---|---:|
| Part 4 (handoff) | 48 |
| carried over | 76 |
| carried over, changed | 7 |
| **Total** | **131** |

No statement is dropped. The 7 changed statements are the deliberate differences
listed in Part 2 `#timing-model-differences`. The 48 Part 4 statements are listed with their
proposed Part 4 home in `handoff-p2-to-p4.md`; Part 2 provides the common model they
refer to. Part 4 is edited on its own branch; this table does not claim that the Part 4
text already contains them.

## Clause-level coverage

| Timing Model clause | Content | IOP v5 home | Status |
|---|---|---|---|
| `#why-does-this-document-exist, #interpretation, #legal` | Purpose, interpretation, disclaimer | not carried over | Document-specific; IOP v5 Part 1 defines interpretation of keywords. |
| `#dash-is-important, #what-is-dash` | DASH and related standards; structure of a presentation | Part 2 `#overview`, `#mpd-timeline` | informative |
| `#terms-cross-reference` | Terminology cross-reference | Part 2 `#terminology-cross-reference` | carried over |
| `#confusing-terms` | Terminology choices | Part 2 `#terminology-choices` | carried over |
| `#timing` | Goal of the timing model | Part 2 `#timing-model-general` | carried over (informative) |
| `#mpd-general-timeline` | MPD timeline | Part 2 `#mpd-timeline` | carried over |
| `#timing-and-presentation-types` | Static and dynamic presentations; effective availability start time | Part 2 `#static-services`, `#dynamic-services`, `#first-last-period-timing` | carried over |
| `#period-timing, #timing-period-static, #timing-period-dynamic` | Period timing | Part 2 `#period-timing-general`, `#first-last-period-timing` | carried over; static last Period changed |
| `#representation-timing, #timing-sampletimeline` | Representation timing, sample timeline, edit lists, wrap-around, PTO default | Part 2 `#representation-timing-general`, `#timing-sampletimeline` | carried over |
| `#timing-segment-references, #necessary-references-*, #unnecessary-segment-references` | Segment references | Part 2 `#timing-segment-references`, subclauses, `#signalled-gaps` | carried over; gaps changed |
| `#timing-period-representation-alignment` | Alignment of Periods and Representations | Part 2 `#samples-on-period-boundaries` | carried over |
| `#no-clock-drift, #clock-drift-ugly-hacks` | Clock drift | Part 2 `#no-clock-drift` | carried over |
| `#timing-mediasegment` | Media segments (definitions, exact match, nominal timing, alignment) | Part 2 `#timing-segment-references-general` | carried over (P2-R162) |
| `#timing-connectivity, #connectivity-duplicates, #timing-continuity` | Period connectivity and continuity | Part 2 `#period-connectivity` | carried over |
| `#timing-dynamic` | Dynamic presentations (introduction) | Part 2 `#dynamic-services` | carried over (informative) |
| `#clock-sync` | Clock synchronization | Part 2 `#clock-sync` | carried over; http-ntp added |
| `#leap-seconds` | Leap seconds | Part 4 (definition of effective availability start time in Part 2 `#dynamic-services`) | handoff |
| `#timing-availability` | Availability, availability window | Part 2 `#segment-availability` | carried over; ATO/ATC rules added |
| `#timing-timeshift, #timing-delay` | Time shift buffer, presentation delay | Part 4 | handoff |
| `#timing-mpd-updates and subclauses` | MPD updates, validity, in-band events, add/remove content, end of live | Part 4 (Part 2 `#mpd-updates`, `#explicit-addressing` for S updates) | handoff |
| `#timing-mpd-refreshes, #conditional-mpd-downloads` | MPD refreshes | Part 4 | handoff |
| `#missing-segments` | Segment loss handling | Part 2 `#segment-loss-handling` | carried over; signalled gaps added |
| `#standalone-text-timing` | Stand-alone text timing | Part 2 `#standalone-text-timing` | carried over; listed CMAF exception |
| `#timing-nonos` | Forbidden techniques | Part 2 `#forbidden-techniques` | carried over; ATC changed |
| `#timing-examples (not same length, split, default_KID)` | Examples | Part 2 `#non-equal-length-tracks`, `#period-splitting`, note in `#period-splitting` | carried over (informative) |
| `#addressing` | Addressing modes | Part 2 `#segment-information-general` | carried over |
| `#addressing-indexed, #addressing-indexed-indexstructure, #addressing-indexed-startpoint` | Indexed addressing | Part 2 `#indexed-addressing`, `#index-segment-structure`, `#indexed-period-start` | carried over |
| `#addressing-explicit, #addressing-explicit-startpoint` | Explicit addressing | Part 2 `#explicit-addressing`, `#explicit-period-start` | carried over |
| `#addressing-simple, #addressing-simple-inaccuracy, #addressing-simple-startpoint, #addressing-simple-to-explicit` | Simple addressing | Part 2 `#simple-addressing`, `#simple-addressing-inaccuracy`, `#simple-period-start`, `#simple-to-explicit` | carried over |
| `#timescale-constraints` | Large timescales | Part 2 `#timescale-constraints` | carried over; 2^53 − 1 |
| `#xml-duration-constraints` | Durations in XML | Part 2 `#xml-duration-constraints` | carried over |

## Per-statement migration

| # | TM line / anchor | Statement start | IOP v5 home | Status | Remark |
|---|---|---|---|---|---|
| 1 | 21:39 `#timing-and-presentation-types` | MPD@mediaPresentationDuration MAY be present in an MPD. | Part 2 `#first-last-period-timing` | carried over |  |
| 2 | 21:39 `#timing-and-presentation-types` | If present, it SHALL accurately match the duration between the zero point on the MPD … | Part 2 `#first-last-period-timing` | carried over | XLink Period durations covered by a Note |
| 3 | 21:39 `#timing-and-presentation-types` | Clients SHALL calculate the total duration of a static presentation by adding up the durations … | Part 2 `#first-last-period-timing` | carried over |  |
| 4 | 21:54 `#period-timing` | Periods are self-contained - a service SHALL NOT require a client to know the contents … | Part 2 `#period-timing-general` | carried over |  |
| 5 | 21:54 `#period-timing` | Knowledge of the contents of different periods MAY be used by a client to achieve … | Part 2 `#period-timing-general` | carried over |  |
| 6 | 21:80 `#period-timing` | A period SHALL NOT have a duration of zero. MPD generators are expected to remove … | Part 2 `#period-timing-general` | carried over |  |
| 7 | 21:80 `#period-timing` | Clients SHALL ignore periods with a duration of zero. | Part 2 `#period-timing-general` | carried over |  |
| 8 | 21:84 `#timing-period-static` | In a static presentation, the first period SHALL start at the zero point of the … | Part 2 `#first-last-period-timing` | carried over |  |
| 9 | 21:86 `#timing-period-static` | In a static presentation, the last period SHALL have a Period@duration. | Part 2 `#first-last-period-timing` | carried over, changed | last Period duration by `Period@duration` or `MPD@mediaPresentationDuration` (live2vod); listed in `#timing-model-differences` |
| 10 | 21:90 `#timing-period-dynamic` | In a dynamic presentation, the first period SHALL start at or after the zero point … | Part 2 `#first-last-period-timing` | carried over |  |
| 11 | 21:92 `#timing-period-dynamic` | In a dynamic presentation, the last period MAY have a Period@duration, in which case it … | Part 2 `#first-last-period-timing` | carried over |  |
| 12 | 21:156 `#timing-sampletimeline` | The same sample timeline is shared by all representations in the same adaptation set [DASH-CMAF]. … | Part 2 `#timing-sampletimeline` | carried over |  |
| 13 | 21:162 `#timing-sampletimeline` | This value (the timescale) SHALL be present in the MPD as SegmentTemplate@timescale or SegmentBase@timescale (depending … | Part 2 `#timing-sampletimeline` | carried over |  |
| 14 | 21:179 `#timing-segment-references` | All representations in the same adaptation set SHALL use the same addressing mode. | Part 2 `#segment-information-general` | carried over |  |
| 15 | 21:181 `#timing-segment-references` | Advisement: The sequence of segment references provided for a representation SHALL NOT leave gaps between … | Part 2 `#signalled-gaps` | carried over, changed | overlaps still forbidden; signalled gaps permitted; gap-free constraint set keeps the rule (P2-R160, P2-R198, P2-R203); listed in `#timing-model-differences` |
| 16 | 21:187 `#necessary-references-static` | In a static presentation, a representation SHALL provide enough media segments to cover the entire … | Part 2 `#necessary-references-static` | carried over |  |
| 17 | 21:196 `#necessary-references-dynamic` | In a dynamic presentation, a representation SHALL provide enough media segments to cover the time … | Part 2 `#necessary-references-dynamic` | carried over |  |
| 18 | 21:211 `#unnecessary-segment-references` | In a static presentation, the MPD SHALL NOT contain unnecessary segment references, except for representations … | Part 2 `#unnecessary-segment-references` | carried over |  |
| 19 | 21:213 `#unnecessary-segment-references` | In a dynamic presentation, the MPD SHALL NOT contain unnecessary segment references except when any … | Part 2 `#unnecessary-segment-references` | carried over |  |
| 20 | 21:229 `#timing-period-representation-alignment` | Clients SHALL NOT present any samples from media segments that are entirely outside the period, … | Part 2 `#samples-on-period-boundaries` | carried over |  |
| 21 | 21:231 `#timing-period-representation-alignment` | If a media segment overlaps a period boundary, clients SHOULD NOT present the samples that … | Part 2 `#samples-on-period-boundaries` | carried over |  |
| 22 | 21:235 `#timing-period-representation-alignment` | As perfect alignment between sample and period boundaries cannot be expected, clients MAY incur small … | Part 2 `#samples-on-period-boundaries` | carried over |  |
| 23 | 21:252 `#no-clock-drift` | Therefore, a DASH service SHALL NOT publish content that suffers from clock drift. | Part 2 `#clock-drift-general` | carried over |  |
| 24 | 21:260 `#clock-drift-ugly-hacks` | DASH packagers SHOULD implement workarounds to ensure the presentation is conforming to targeted standards and … | Part 2 `#clock-drift-workarounds` | carried over |  |
| 25 | 21:298 `#timing-connectivity` | Adaptation sets SHALL NOT be signaled as period-connected if the set of representations in them … | Part 2 `#period-connectivity-general` | carried over |  |
| 26 | 21:302 `#timing-connectivity` | An MPD MAY contain unrelated periods between periods that contain period-connected adaptation sets.Period connectivity MAY … | Part 2 `#period-connectivity-general` | carried over |  |
| 27 | 21:304 `#timing-connectivity` | Period-connected adaptation sets content SHOULD be signaled in the MPD as period-connected. | Part 2 `#period-connectivity-general` | carried over |  |
| 28 | 21:311 `#timing-connectivity` | The sample timelines of representations in period-connected adaptation sets MAY be discontinuous between two periods … | Part 2 `#period-connectivity-general` | carried over |  |
| 29 | 21:330 `#connectivity-duplicates` | Clients SHOULD NOT present a media segment twice when it occurs on both sides of … | Part 2 `#segment-overlap-period-connectivity` | carried over |  |
| 30 | 21:332 `#connectivity-duplicates` | Clients SHOULD ensure seamless playback of period-connected adaptation sets in consecutive periods. | Part 2 `#segment-overlap-period-connectivity` | carried over |  |
| 31 | 21:332 `#connectivity-duplicates` | Clients unable to ensure seamless playback MAY incur some amount of time shift at the … | Part 2 `#segment-overlap-period-connectivity` | carried over |  |
| 32 | 21:340 `#timing-continuity` | Continuity SHALL NOT be signaled if the first/last sample in the media segment on the … | Part 2 `#period-continuity` | carried over |  |
| 33 | 21:344 `#timing-continuity` | Period continuity MAY be signaled in the MPD when the above condition is met, in … | Part 2 `#period-continuity` | carried over |  |
| 34 | 21:348 `#timing-continuity` | Clients MAY take advantage of any platform-specific optimizations for seamless playback that knowledge of period … | Part 2 `#period-continuity` | carried over |  |
| 35 | 21:394 `#clock-sync` | The MPD of a dynamic presentation SHALL include at least one UTCTiming element that defines … | Part 2 `#clock-sync` | carried over |  |
| 36 | 21:396 `#clock-sync` | A client presenting a dynamic presentation SHALL synchronize its local clock according to the UTCTiming … | Part 2 `#clock-sync` | carried over |  |
| 37 | 21:398 `#clock-sync` | A DASH client SHALL NOT use a synchronization method that is not listed in the … | Part 2 `#clock-sync` | carried over |  |
| 38 | 21:402 `#clock-sync` | The set of time synchronization mechanisms SHALL be restricted to the following subset of schemes … | Part 2 `#clock-sync` | carried over, changed | four schemes, plus `http-ntp` in low-latency services (r8); listed in `#timing-model-differences` |
| 39 | 21:415 `#leap-seconds` | The MPD of a dynamic presentations SHALL publish leap second offset information in the MPD, … | Part 4 (live-service leap-second rules) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#dynamic-services` for the common model |
| 40 | 21:417 `#leap-seconds` | Clients SHALL process leap second offset information (and any updates received due to MPD refreshes) … | Part 4 (live-service leap-second rules) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#dynamic-services` for the common model |
| 41 | 21:425 `#timing-availability` | Services SHALL NOT define MPD attributes that affect the availability window on the representation level. | Part 2 `#segment-availability-general` | carried over | Part 2 P2-R169; Part 4 uses it |
| 42 | 21:452 `#timing-availability` | Clients MAY at any point attempt to acquire any media segments that the MPD signals … | Part 2 `#segment-availability-general` | carried over |  |
| 43 | 21:452 `#timing-availability` | Clients SHALL NOT attempt to acquire media segments that the MPD does not signal as … | Part 2 `#segment-availability-general` | carried over |  |
| 44 | 21:454 `#timing-availability` | To ensure robust behavior even in the face of imperfect services, clients SHOULD NOT assume … | Part 2 `#segment-availability-general` | carried over |  |
| 45 | 21:476 `#timing-timeshift` | Clients MAY present samples from media segments that overlap (either in full or in part) … | Part 4 (time shift buffer) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#segment-availability-general` for the common model |
| 46 | 21:476 `#timing-timeshift` | Clients SHALL NOT present samples from media segments that are entirely outside the time shift … | Part 4 (time shift buffer) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#segment-availability-general` for the common model |
| 47 | 21:478 `#timing-timeshift` | The start of the time shift buffer MAY be before the start of the first … | Part 4 (time shift buffer) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#segment-availability-general` for the common model |
| 48 | 21:483 `#timing-timeshift` | A dynamic presentation SHALL contain a period that ends at or overlaps the end point … | Part 4 (time shift buffer) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#segment-availability-general` for the common model |
| 49 | 21:485 `#timing-timeshift` | Clients SHALL NOT allow seeking into regions of the time shift buffer that are not … | Part 4 (time shift buffer) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#segment-availability-general` for the common model |
| 50 | 21:495 `#timing-delay` | Clients SHALL calculate a suitable presentation delay to ensure that the media segments it schedules … | Part 4 (presentation delay) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#segment-availability-general` for the common model |
| 51 | 21:499 `#timing-delay` | Services MAY define the MPD@suggestedPresentationDelay attribute to provide a suggested presentation delay. | Part 4 (presentation delay) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#segment-availability-general` for the common model |
| 52 | 21:499 `#timing-delay` | Clients SHOULD use MPD@suggestedPresentationDelay when provided by the MPD, ignoring any calculated value. | Part 4 (presentation delay) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#segment-availability-general` for the common model |
| 53 | 21:505 `#timing-delay` | Services SHALL NOT define a value for MPD@suggestedPresentationDelay that results in an effective time shift … | Part 4 (presentation delay) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#segment-availability-general` for the common model |
| 54 | 21:512 `#timing-delay` | Clients SHALL constrain seeking to the effective time shift buffer. | Part 4 (presentation delay) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#segment-availability-general` for the common model |
| 55 | 21:512 `#timing-delay` | Clients SHALL NOT attempt to present media segments that fall entirely outside the effective time … | Part 4 (presentation delay) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#segment-availability-general` for the common model |
| 56 | 21:539 `#timing-mpd-updates` | MPD@availabilityStartTime SHALL NOT change. | Part 4 (MPD update invariants) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 57 | 21:541 `#timing-mpd-updates` | Period@start SHALL NOT change. | Part 4 (MPD update invariants) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 58 | 21:542 `#timing-mpd-updates` | Period@duration SHALL NOT change except when explicitly allowed by other statements in this document. | Part 4 (MPD update invariants) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 59 | 21:543 `#timing-mpd-updates` | AdaptationSet@id SHALL be present on every AdaptationSet element. | Part 4 (MPD update invariants) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 60 | 21:544 `#timing-mpd-updates` | The set of adaptation sets present in an existing period (i.e. the set of AdaptationSet@id … | Part 4 (MPD update invariants) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 61 | 21:545 `#timing-mpd-updates` | The relative order of AdaptationSet elements in a Period element SHALL NOT change. | Part 4 (MPD update invariants) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 62 | 21:546 `#timing-mpd-updates` | The representations present in an existing adaptation set (i.e. the set of Representation@id values) SHALL … | Part 4 (MPD update invariants) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 63 | 21:547 `#timing-mpd-updates` | The relative order of Representation elements in an AdaptationSet element SHALL NOT change. | Part 4 (MPD update invariants) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 64 | 21:551 `#timing-mpd-updates` | Clients SHALL use @id to track period, adaptation set and representation identity across MPD updates … | Part 4 (MPD update invariants) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 65 | 21:553 `#timing-mpd-updates` | Services SHOULD perform changes well in advance of the changed data being processed by clients. | Part 4 (MPD update invariants) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 66 | 21:561 `#timing-mpd-mup` | Clients SHALL process state changes that occur during the MPD validity duration. | Part 4 (MPD validity) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 67 | 21:565 `#timing-mpd-mup` | The presence or absence of MPD@minimumUpdatePeriod SHALL be used by DASH services to signal whether … | Part 4 (MPD validity) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 68 | 21:568 `#timing-mpd-mup` | In such a situation, the client SHALL acquire a new MPD whenever it wants to … | Part 4 (MPD validity) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 69 | 21:575 `#timing-mpd-inband` | In addition to the MPD@minimumUpdatePeriod mechanism for defining the MPD validity duration, a DASH service … | Part 4 (in-band MPD validity events) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 70 | 21:581 `#timing-mpd-inband` | Services SHALL NOT require clients to support in-band events - it is an optional optimization … | Part 4 (in-band MPD validity events) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 71 | 21:590 `#timing-mpd-updates-add-content` | Segment references SHALL NOT be added to any period other than the last period. | Part 4 (adding content) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 72 | 21:592 `#timing-mpd-updates-add-content` | An MPD update MAY combine adding segment references to the last period with adding of … | Part 4 (adding content) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 73 | 21:592 `#timing-mpd-updates-add-content` | An MPD update that adds content MAY be combined (ref). | Part 4 (adding content) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 74 | 21:601 `#timing-mpd-updates-add-content` | Such self-extending reference sequences are equivalent to explicitly defined segment reference sequences that extend to … | Part 4 (adding content) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 75 | 21:612 `#timing-mpd-updates-remove-content` | Multiple content removal mechanisms MAY be combined in a single MPD update. | Part 4 (removing content) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#unnecessary-segment-references` for the common model |
| 76 | 21:612 `#timing-mpd-updates-remove-content` | An MPD update that removes content MAY be combined (ref). | Part 4 (removing content) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#unnecessary-segment-references` for the common model |
| 77 | 21:628 `#timing-mpd-updates-remove-content` | Therefore, an MPD update removing content SHALL NOT remove any segment references to media segments … | Part 4 (removing content) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#unnecessary-segment-references` for the common model |
| 78 | 21:635 `#timing-mpd-updates-remove-content` | Clients SHALL NOT fail catastrophically if an MPD update removes already buffered data but MAY … | Part 4 (removing content) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#unnecessary-segment-references` for the common model |
| 79 | 21:639 `#timing-mpd-updates-remove-content` | Explicitly defined segment references (S elements) SHALL be removed when they have expired (i.e. the … | Part 4 (removing content) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#unnecessary-segment-references` for the common model |
| 80 | 21:640 `#timing-mpd-updates-remove-content` | A repeating explicit segment reference (S element with @r != 0) SHALL NOT be removed … | Part 4 (removing content) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#unnecessary-segment-references` for the common model |
| 81 | 21:641 `#timing-mpd-updates-remove-content` | Periods with their end points before the time shift buffer SHALL be removed. | Part 4 (removing content) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#unnecessary-segment-references` for the common model |
| 82 | 21:649 `#timing-mpd-updates-theend` | When an MPD is updated to a state that describes the final content of a … | Part 4 (end of live) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#static-services` for the common model |
| 83 | 21:651 `#timing-mpd-updates-theend` | Upon detecting the removal of MPD@minimumUpdatePeriod clients SHOULD present a user experience suitable for end … | Part 4 (end of live) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#static-services` for the common model |
| 84 | 21:655 `#timing-mpd-updates-theend` | If the ending live service is to be converted to a static presentation for on-demand … | Part 4 (end of live) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#static-services` for the common model |
| 85 | 21:655 `#timing-mpd-updates-theend` | The resulting static presentation MAY remain accessible on the same URL as the original dynamic … | Part 4 (end of live) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#static-services` for the common model |
| 86 | 21:659 `#timing-mpd-updates-theend` | Clients SHALL NOT lose track of the playback position if a dynamic presentation becomes a … | Part 4 (end of live) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#static-services` for the common model |
| 87 | 21:661 `#timing-mpd-updates-theend` | The MPD of a dynamic presentation in which all content has expired (and which is … | Part 4 (end of live) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#static-services` for the common model |
| 88 | 21:667 `#timing-mpd-refreshes` | Clients presenting dynamic presentations SHALL execute the following MPD refresh logic: | Part 4 (MPD refreshes) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 89 | 21:671 `#timing-mpd-refreshes` | The clients MAY refresh the MPD at any point. | Part 4 (MPD refreshes) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 90 | 21:681 `#conditional-mpd-downloads` | Clients using HTTP to perform MPD refreshes SHOULD use conditional GET requests as specified in … | Part 4 (conditional MPD downloads) | Part 4 (handoff) | live-specific; Part 4 refers to Part 2 `#mpd-updates` for the common model |
| 91 | 21:692 `#missing-segments` | Therefore, DASH services SHALL NOT publish periods that have missing segments, whether the segment loss … | Part 2 `#segment-loss-handling` | carried over |  |
| 92 | 21:699 `#missing-segments` | Instead, DASH services SHOULD start a new period that does not include the representation that … | Part 2 `#segment-loss-handling` | carried over |  |
| 93 | 21:706 `#missing-segments` | Advisement: Some DASH clients experience difficulties when transitioning to/from a very short period ... Implementations … | Part 2 `#segment-loss-handling` | carried over |  |
| 94 | 21:708 `#missing-segments` | Alternatively, given a sufficiently capable DASH packager and provided that technical constraints of representations are … | Part 2 `#segment-loss-handling` | carried over |  |
| 95 | 21:716 `#standalone-text-timing` | Timecodes in stand-alone text files SHALL be relative to the period start point. | Part 2 `#standalone-text-timing` | carried over |  |
| 96 | 21:718 `#standalone-text-timing` | @presentationTimeOffset SHALL NOT be present and SHALL be ignored by clients if present. | Part 2 `#standalone-text-timing` | carried over |  |
| 97 | 21:739 `#timing-nonos` | The @presentationDuration attribute SHALL NOT be used. | Part 2 `#forbidden-techniques` | carried over |  |
| 98 | 21:740 `#timing-nonos` | The @availabilityTimeComplete attribute SHALL NOT be used. | Part 2 `#availability-time-complete` | carried over, changed | `@availabilityTimeComplete` permitted under level and value rules (P2-R172 to P2-R174); listed in `#timing-model-differences` |
| 99 | 21:741 `#timing-nonos` | There SHALL NOT be "missing content segments" ([DASH] 6.2.6) in the content. | Part 2 `#forbidden-techniques` | carried over |  |
| 100 | 22:5 `#addressing` | Addressing modes not defined in this chapter SHALL NOT be used by DASH services. | Part 2 `#segment-information-general` | carried over |  |
| 101 | 22:5 `#addressing` | Clients SHOULD support all addressing modes defined in this chapter. | Part 2 `#segment-information-general` | carried over |  |
| 102 | 22:7 `#addressing` | All representations in the same adaptation set SHALL use the same addressing mode. Representations in … | Part 2 `#segment-information-general` | carried over |  |
| 103 | 22:9 `#addressing` | You SHOULD choose the addressing mode based on the nature of the content: | Part 2 `#segment-information-general` | carried over |  |
| 104 | 22:21 `#addressing` | A service MAY use simple addressing which enables the packager logic to be very simple. | Part 2 `#segment-information-general` | carried over |  |
| 105 | 22:45 `#addressing-indexed` | Multiple representations SHALL NOT be stored in the same CMAF track file (i.e. no multiplexed … | Part 2 `#indexed-addressing` | carried over |  |
| 106 | 22:47 `#addressing-indexed` | At least one Representation/BaseURL element SHALL be present in the MPD, containing a URL pointing … | Part 2 `#indexed-addressing` | carried over |  |
| 107 | 22:49 `#addressing-indexed` | The SegmentBase@indexRange attribute SHALL be present in the MPD. | Part 2 `#indexed-addressing` | carried over |  |
| 108 | 22:51 `#addressing-indexed` | The SegmentBase@timescale attribute SHALL be present and its value SHALL match the value of the … | Part 2 `#indexed-addressing` | carried over, changed | Media Header Box (`mdhd`) instead of `tkhd`; listed in `#timing-model-differences` |
| 109 | 22:53 `#addressing-indexed` | The SegmentBase/Initialization@range attribute SHALL identify the byte range of the initialization segment in the CMAF … | Part 2 `#indexed-addressing` | carried over |  |
| 110 | 22:53 `#addressing-indexed` | The Initialization@sourceURL attribute SHALL NOT be used. | Part 2 `#indexed-addressing` | carried over |  |
| 111 | 22:80 `#addressing-indexed-indexstructure` | The index segment SHALL consist of a single Segment Index Box (sidx) as defined by … | Part 2 `#index-segment-structure` | carried over |  |
| 112 | 22:111 `#addressing-indexed-indexstructure` | The values of the fields SHOULD be determined as follows: | Part 2 `#index-segment-structure` | carried over |  |
| 113 | 22:172 `#addressing-explicit` | The MPD SHALL contain a SegmentTemplate/SegmentTimeline element, containing a set of segment references that satisfies … | Part 2 `#explicit-addressing` | carried over |  |
| 114 | 22:180 `#addressing-explicit` | The value of S@r is nonnegative, except for the last S element which MAY have … | Part 2 `#explicit-addressing` | carried over |  |
| 115 | 22:182 `#addressing-explicit` | (ref) MAY add more S elements, remove expired S elements, increment SegmentTemplate@startNumber, add the S@t … | Part 2 `#explicit-addressing` | carried over |  |
| 116 | 22:184 `#addressing-explicit` | The S@n attribute SHALL NOT be used - segment numbers form a continuous sequence starting … | Part 2 `#explicit-addressing` | carried over |  |
| 117 | 22:186 `#addressing-explicit` | The SegmentTemplate@eptDelta attribute SHALL NOT be present. | Part 2 `#explicit-addressing` | carried over |  |
| 118 | 22:188 `#addressing-explicit` | The SegmentTemplate@media attribute SHALL contain the URL template for referencing media segments. | Part 2 `#explicit-addressing` | carried over |  |
| 119 | 22:188 `#addressing-explicit` | The SegmentTemplate@initialization attribute SHALL contain the URL template for referencing initialization segments. | Part 2 `#explicit-addressing` | carried over |  |
| 120 | 22:190 `#addressing-explicit` | Either the $Time$ or $Number$ template variable SHALL be present in SegmentTemplate@media to uniquely identify … | Part 2 `#explicit-addressing` | carried over |  |
| 121 | 22:288 `#addressing-simple` | The @eptDelta attribute SHALL be present if its value is not zero. | Part 2 `#simple-addressing` | carried over |  |
| 122 | 22:294 `#addressing-simple` | The SegmentTemplate@media attribute SHALL contain the URL template for referencing media segments. | Part 2 `#simple-addressing` | carried over |  |
| 123 | 22:294 `#addressing-simple` | The SegmentTemplate@initialization attribute SHALL contain the URL template for referencing initialization segments. | Part 2 `#simple-addressing` | carried over |  |
| 124 | 22:296 `#addressing-simple` | Either the $Time$ or $Number$ template variable SHALL be present in SegmentTemplate@media to uniquely identify … | Part 2 `#simple-addressing` | carried over |  |
| 125 | 22:327 `#addressing-simple-inaccuracy` | When using simple addressing, the samples contained in a media segment MAY cover a different … | Part 2 `#simple-addressing-inaccuracy` | carried over |  |
| 126 | 22:338 `#addressing-simple-inaccuracy` | The maximum deviation of either edge is 50% of the nominal media segment duration and … | Part 2 `#simple-addressing-inaccuracy` | carried over, changed | normative limit (was an advisement in the Part 2 baseline); listed in `#timing-model-differences` |
| 127 | 22:346 `#addressing-simple-inaccuracy` | The [=media segment] that starts at or overlaps the period start point SHALL contain a … | Part 2 `#simple-addressing` | carried over |  |
| 128 | 22:347 `#addressing-simple-inaccuracy` | The [=media segment] that ends at or overlaps the period end point SHALL contain a … | Part 2 `#simple-addressing` | carried over |  |
| 129 | 29:5 `#timescale-constraints` | All timescales are start times used in a DASH presentations SHALL be sufficiently small that … | Part 2 `#timescale-constraints` | carried over, changed | 2^53 − 1 instead of 2^53; listed in `#timing-model-differences` |
| 130 | 29:19 `#xml-duration-constraints` | All units expressed in MPD fields of datatype xs:duration SHALL be treated as fixed size: | Part 2 `#xml-duration-constraints` | carried over |  |
| 131 | 29:27 `#xml-duration-constraints` | MPD fields having datatype xs:duration SHALL NOT use the year and month units and SHOULD … | Part 2 `#xml-duration-constraints` | carried over |  |

## Prepared deprecation notice (not executed)

Not to be published before the IOP v5 release that contains Part 2 revision 0.3 or later
is approved. The existing publication at https://dashif.org/Guidelines-TimingModel/ stays
unchanged and is not redirected until then.

> **Notice.** The DASH-IF implementation guidelines "The DASH Timing Model" are
> superseded by DASH-IF IOP v5, Part 2 (Core Principles and CMAF Mapping), which
> incorporates all of their provisions that apply to all services, and Part 4 (Live and
> Low-Latency Services), which incorporates the provisions specific to live services.
> Part 2, clause "Differences from the DASH-IF Timing Model", lists the points in which
> IOP v5 deliberately differs, among them signalled gaps in a SegmentTimeline, the use
> of `@availabilityTimeComplete`, the duration of the last Period of a static MPD, the
> Media Header Box as the source of the timescale and the largest time value
> 2<sup>53</sup> − 1. This document is kept for reference and is no longer maintained.
> New implementations should follow DASH-IF IOP v5.

Release steps (for the approved release only): add the notice at the top of the Timing
Model page; add a link from Part 2 `#timing-model-differences` to the archived copy;
keep the URL and the existing anchors; announce on the DASH-IF reflector.
