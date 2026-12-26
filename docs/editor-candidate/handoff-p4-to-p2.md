# Handoff: Part 4 to Part 2 (editor's candidate 0.5, 2026-12-24; all items done in Part 2 revision 0.4)

Part 4 references the Part 2 anchors below. The rules marked "needed" are not in Part 2 on
branch `integration/work-p4` (base bc76d78); Part 4 links to the placeholder anchor named in the
item and marks the link with an HTML comment `PLACEHOLDER anchor`. When Part 2 adds the rule,
keep the anchor name or tell the Part 4 editor the new one. Clause numbers of ISO/IEC 23009-1
were not checked (the standards library was not available) and are marked [STD unchecked].

## H-1 Effective `@availabilityTimeOffset` and `@availabilityTimeComplete` (needed, anchor `#availability-time-offset`)

Used by Part 4 `#availability-window` (P4-R020), `#ll-chunked-as` (P4-R260 to P4-R262) and the
validator. Rule text needed in Part 2, with the general semantics of ISO/IEC 23009-1 [STD
unchecked]:

1. `@availabilityTimeOffset` and `@availabilityTimeComplete` can be present on `BaseURL`,
   `SegmentBase`, `SegmentTemplate` and `SegmentList` on the MPD (BaseURL only), Period,
   Adaptation Set and Representation levels.
2. The effective `@availabilityTimeOffset` of a Representation is the value of the segment
   information in effect (lowest level wins) plus the values of the `BaseURL` elements in effect
   on each level (the reading of the Timing Model, "sum of all values that apply"). If Part 2
   finds that ISO/IEC 23009-1 defines a different combination, state it; Part 4 needs only "the
   effective value", and its validator (`validate_part4_live_mpd.py`,
   `effective_availability`) has to follow.
3. The effective `@availabilityTimeComplete` is the value on the lowest level that has it;
   absent means `true`.
4. Segment availability start time = the computed value minus the effective
   `@availabilityTimeOffset`; with `@availabilityTimeComplete` `false` the Segment is
   available for chunked transfer from that time, not complete.

## H-2 `@availabilityTimeComplete` exception in Forbidden Techniques

Part 2 `#forbidden-techniques` permits `false` on SegmentTemplate/BaseURL for a Low-Latency
Chunked Adaptation Set and cites r8. Part 4 now states the rule: P4-R261 (effective value
`false` for every Representation of a Low-Latency Chunked Adaptation Set) and P4-R262 (should
be on the SegmentTemplate of the Adaptation Set, one element only). Please cite
`part04-live-low-latency.html#ll-chunked-as` instead of r8. No contradiction remains if Part 2
permits `false` wherever Part 4 requires it (any level, since P4-R262 is a "should").

## H-3 Gap-free constraint set (needed, anchor `#gap-free-constraints`)

Direction C: live services may signal gaps (`#gap-handling`). Part 4 `#live-segment-derivation`
and `#live-robust-encoder-failure` refer to a gap-free constraint set of Part 2 that services
can claim. Needed: the anchor, the constraint text, and the profile identifier decision.
Part 4 adds no identifier of its own.

## H-4 Simple addressing tolerance (needed, anchor `#simple-addressing`)

P4-R102 refers to Part 2 `#simple-addressing` and `#explicit-addressing` for how much a
Segment duration may vary. Part 4 needs a normative statement in `#simple-addressing` of the
tolerance (the r8 reference to IOP v4.3 4.11.3.x; recommendation P4 of the decision package:
each Segment duration within ±50 % of `@duration`, with the drift not accumulating).

## H-5 Last Period duration of a static MPD

`validate_part2_core_cmaf_mpd.py` reports `P2_STATIC_LAST_PERIOD_DURATION` when the last
Period of a static MPD has no `@duration`, also when `MPD@mediaPresentationDuration` is
present. ISO/IEC 23009-1 [STD unchecked] and live2vod accept `MPD@mediaPresentationDuration`
alone, and the live2vod procedure of Part 4 `#live-to-vod-offering` and `#live-to-vod-scheduled`
uses it. Part 4's example `live2vod-scheduled-static.mpd` sets both. Please confirm whether
Part 2 intends the stricter rule; if not, relax the check.

## H-6 Generic HTTP handling

Part 4 `#live-robustness` keeps the live-specific reactions of IOP v4.3 4.8.2 and refers to
Part 2 `#segment-loss-handling` for the general handling of HTTP responses (redirections 301,
307; 4xx and 5xx for any service). If Part 2 has no such text, add it there (issue #87).

## H-7 Clock synchronization

Part 4 now follows Part 2 `#clock-sync`: UTCTiming "shall" with the Part 2 scheme list
(P4-R063), no system-clock default (P4-R066), and the low-latency subset `http-xsdate`,
`http-iso`, `http-ntp` (P4-R083). The Issue box PC-P2-02 in Part 2 that describes the old
Part 4 text ("should", six schemes, system clock) is out of date and can be closed. The open
point of that box (UTCTiming inside ProducerReferenceTime) is settled in Part 4: P4-R096 requires
it to be identical to one of the MPD.

## H-8 References used, existing anchors

`#first-last-period-timing`, `#period-connectivity`, `#period-continuity`, `#period-splitting`,
`#explicit-addressing`, `#gap-handling`, `#segment-loss-handling`, `#mpd-updates`, `#clock-sync`.
Part 4 removed its duplicates of `#first-last-period-timing` (P4-R004, P4-R005 retired) and
`#mpd-updates` publish-time rule (P4-R034 retired).

## Status after the Part 2/4 reconciliation (2026-12-24)

Branch `integration/work-p24`, Part 2 revision 0.4, Part 4 revision 0.6
(`p2-p4-consistency.md`). Every item is done; no placeholder anchor remains in Part 4.

| Item | Status | Part 2 anchor (requirement IDs) | Note |
|---|---|---|---|
| H-1 | done | `#availability-time-offset` (P2-R171), `#availability-time-complete` (P2-R172..R174), `#segment-availability-general` (P2-R169, P2-R206) | Part 2 permits `@availabilityTimeOffset` on at most one applying element, so the sum of the Part 4 validator equals the effective value; item 1 of this handoff named SegmentList, which Part 2 does not list (its use is constrained by `#segment-list`) |
| H-2 | done | `#forbidden-techniques`, `#availability-time-complete` | both cite Part 4 `#ll-chunked-as` instead of r8 |
| H-3 | done | `#gap-free-constraints`, `#signalled-gaps`, `#gap-client-behaviour` (P2-R198..R204) | identifier `http://dashif.org/guidelines/gap-free-v5`, catalogue entry at publication (Part 1) |
| H-4 | done | `#simple-addressing-inaccuracy` (P2-R194, P2-R195), `#segment-durations` | P4-R102 links both |
| H-5 | done | `#first-last-period-timing` | `P2_STATIC_LAST_PERIOD_DURATION` fires only without both `Period@duration` and `MPD@mediaPresentationDuration` |
| H-6 | done | `#segment-loss-handling` (P2-R207, P2-R208) | |
| H-7 | done | `#clock-sync` | the PC-P2-02 Issue is no longer in Part 2 |
| H-8 | done | all listed anchors exist | cross-part links of Parts 2 and 4 checked against the sources |
