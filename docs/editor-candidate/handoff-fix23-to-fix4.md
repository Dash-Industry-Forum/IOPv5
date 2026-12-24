# Handoff: Part 2 review fixes (fix23) to the Part 4 review fixes (fix4)

Branch `integration/fix-p2p3` (base 758338b). Part 2 revision 0.5 adds the items below for the
Part 4 findings of `campaign9/review/REVIEW-P4.md` that need a Part 2 change. Anchors are in
`specs/part02-core-cmaf/01-core-cmaf.inc.md`
(`https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#<anchor>`). This file is written
first and completed as the fixes land; the item status says whether the text is committed.

## F-1 Definition of "low-latency service" (R4-31), anchor `#low-latency-service`

Status: committed (Part 2 `#terms-definitions`, validator function
`low_latency_service()` of `tools/validation/validate_part2_core_cmaf_mpd.py`).

Definition (Part 2 `#terms-definitions`, `<dfn export id=low-latency-service>`):

> **low-latency service**: a Media Presentation whose MPD signals the Part 4 low-latency
> profile identifier `http://www.dashif.org/guidelines/low-latency-live-v5` in `MPD@profiles`,
> or contains, as a child of the MPD element or of a Period element, a ServiceDescription
> element with a Latency element that has a `@target` attribute.

Validator test (both validators should use the same test; Part 2 code below):

```python
LL_PROFILE = "http://www.dashif.org/guidelines/low-latency-live-v5"

def low_latency_service(root) -> bool:
    if LL_PROFILE in (root.get("profiles") or "").replace(",", " ").split():
        return True
    return any(latency.get("target") is not None
               for level in [root, *children(root, "Period")]
               for sd in children(level, "ServiceDescription")
               for latency in children(sd, "Latency"))
```

Part 2 uses the term in `#clock-sync` (`http-ntp` is permitted only in a low-latency service).
Part 4 is expected to (a) link the term to `part02-core-cmaf.html#low-latency-service`,
(b) use the same test in `validate_part4_live_mpd.py` for `http-ntp`, and (c) decide whether
its Low-Latency Service Offering checks run for every low-latency service or only with the
profile identifier (a Part 4 decision; Part 2 needs only the definition). Note the change
against the earlier Part 2 validator: a Latency element without `@target` no longer makes a
service low-latency, and the profile identifier alone now does.

## F-2 SAET (R4-11), anchor `#segment-availability-general`

Status: committed. Part 2 defines `<dfn>Segment availability end time</dfn>` (SAET): the
Segment availability start time without adjustment plus `MPD@timeShiftBufferDepth` plus the
duration of the Media Segment (IOP v4.3, the formula SAET = SAST + TSB + d); without
`MPD@timeShiftBufferDepth` a Media Segment does not cease to be available. A Note states that
the availability window (segment end point inside the time shift buffer) ends availability one
Media Segment duration before SAET, so it is the conservative client view, and that a service
keeps Media Segments available until SAET (Part 4). Part 4 can link "SAET" to
`part02-core-cmaf.html#segment-availability-general` (Bikeshed dfn id
`segment-availability-end-time`). No Part 2 requirement ID: the definition has no keyword.

## F-3 `@availabilityTimeOffset` on the low-latency BaseURL (R4-14, and R23-12), anchor `#availability-time-offset`

Status: committed. The Part 2 Note now reads: the low-latency BaseURL carries the offset "on
the Adaptation Set level or above as recommended above" (P2-R206). This matches the Part 4
wording "Adaptation Set level or above, including the low-latency BaseURL". In addition
(R23-12) the effective availability time offset is defined per Representation and per BaseURL
(delivery path), and P2-R169 (same effective values for every Representation) applies per
delivery path; `validate_part2_core_cmaf_mpd.py effective_availability()` now returns the
sorted offsets of all paths (a path takes one BaseURL on each level that has BaseURL elements),
not only the first BaseURL per level. The Part 4 validator has the same first-BaseURL
shortcut (R4-20).

## F-4 Element-level `@timeShiftBufferDepth` (R4-12, Part 2 side), anchor `#segment-availability-general`

Status: committed. The Part 2 Note no longer claims what Part 4 does. It says that the 2022 and
2026 MPD schemas have `@timeShiftBufferDepth` on SegmentBase, SegmentTemplate and BaseURL (checked
in both pinned schemas), that it changes the start of the availability window of the
Representations to which it applies, that Part 2 uses only `MPD@timeShiftBufferDepth`, and that
Part 4 `#time-shift-buffer` specifies the constraints. Either Part 4 resolution of R4-12
(prohibition, or same effective value per Adaptation Set) is consistent with this Note.

## F-5 Removal of content at the end with explicit addressing (R4-32, and R23-19), anchor `#explicit-addressing`

Status: committed (P2-R144 rebound). MPD updates may now also replace a negative `S@r` of the
last S by the equivalent non-negative value, and, "where content is removed from the end of the
presentation as permitted by Part 4 `#live-mpd-remove-content`, remove S elements or decrease
`S@r` for the removed Media Segments". A Note says that Part 4 permits this only for Media
Segments that start after the EarliestRemovalPoint. Part 4 can cite this sentence instead of an
exception.

## F-6 UTCTiming in static MPDs (Part 13 coverage refresh, with R4-08), anchor `#clock-sync`

Status: committed. Part 2: "A static MPD that contains `MPD@availabilityStartTime` should contain
at least one UTCTiming element" (P2-R214, IOP v4.3 4.7.2); the "shall" (P2-R026) stays for
dynamic MPDs only. Validator warning `P2_UTCTIMING_MISSING_STATIC_AST`. Part 3
`#live-to-ondemand` refers to it. The Part 4 example
`specs/part04-live-low-latency/examples/live2vod-scheduled-static.mpd` has
`@availabilityStartTime` and no UTCTiming, so its `validate_part2_core_cmaf_mpd.py` expectation
is now the warning; if Part 4 adds a UTCTiming element to that example, set the entry back
to `{}`.

## F-7 Other Part 2 changes Part 4 may cite

- Definition "early terminated Period" (`#period-timing-general`, dfn): a Period whose
  `@duration` ends before the next `Period@start` (IOP v4.3); Part 4
  `#live-robust-encoder-failure` uses it. The gap-free constraint set excludes it (P2-R210).
- `@eptDelta` range with simple addressing (P2-R209).
