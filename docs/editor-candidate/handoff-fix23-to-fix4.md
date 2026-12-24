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

Status: see the final section of this file.

## F-3 `@availabilityTimeOffset` on the low-latency BaseURL (R4-14), anchor `#availability-time-offset`

Status: see the final section of this file.

## F-4 Element-level `@timeShiftBufferDepth` (R4-12, Part 2 side), anchor `#segment-availability-general`

Status: see the final section of this file.

## F-5 Removal of content at the end with explicit addressing (R4-32), anchor `#explicit-addressing`

Status: see the final section of this file.
