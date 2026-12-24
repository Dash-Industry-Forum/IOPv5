# Handoff: Part 4 review fixes (fix4), 2026-12-24

Branch `integration/fix-p4` (worktree `IOPv5-int-p12`, base 758338b), Part 4 revision 0.7.
Details per finding are in `review-fixes-p4.md`; the identifier changes for Part 12 are in
`handoff-fix4-to-p12.md`. Nothing here has been filed or circulated.

## 1. Erratum candidate for DASH-IF live2vod (R4-07), not filed

Source: DASH-IF "Live-to-VoD" guidelines, commit 5618939, Period timing of the on-demand MPD
(source lines 155-177).

- Problem 1: the duration and start rules subtract media presentation times *T0* and *T1*
  (in Adaptation Set timescale, relative to the media timeline) from *PeriodStart* values on
  the MPD timeline. This is only correct if `@presentationTimeOffset`/`@timescale` equals
  *PeriodStart*, which is rarely true. Example: Period *P0* starts at 3600 s, PTO 0,
  timescale 90000, content starts 10 s into it (*T0* = 900000), next Period at 3700 s.
  The correct first-Period duration is 90 s. The source formula gives 3690 s.
- Proposed correction: define the MPD times
  *τ0* = *PeriodStart*(*P0*) + (*T0* − *PTO0*)/*TS* and
  *τ1* = *PeriodStart*(*P1*) + (*T1* − *PTO1*)/*TS*. Set PTO of the first on-demand Period to
  *T0*. Its duration is *τ1* − *τ0* if *P0* = *P1*, otherwise *PeriodStart*(second) − *τ0*. The
  last Period's duration is *τ1* − *PeriodStart*(*P1*).
- Problem 2 (editorial): the last-Period rule repeats the first-Period rule, and *P1* is described as
  "not earlier than Period *P1*" (intended: not earlier than *P0*).
- Part 4 0.7 applies the correction in `#live-to-vod-offering` and keeps a source note.

## 2. R4-08: Part 4 UTCTiming wording, for the Part 2/3 alignment

Part 4 `#live-sync-service` (P4-R063 and P4-R274) now reads:

> The MPD of a dynamic presentation **shall** contain at least one UTCTiming element with
> `@schemeIdUri` set to one of the schemes permitted by [Part 2, Clock synchronization](#clock-sync),
> which also specifies the client behaviour when none of the signalled methods can be used. This
> restates the Part 2 requirement. A static MPD with `MPD@availabilityStartTime` **should** contain
> at least one such UTCTiming element [[DASHIF-IOP43]].

Part 4 `#live-to-vod` adds: "A UTCTiming element is kept if `MPD@availabilityStartTime` is kept".
The example `live2vod-scheduled-static.mpd` keeps both.

The validator has no "should" check for static MPDs (P4-R274 is catalogued as P12-4-MPD-82
without a code). Requested alignment:

- P2 `#clock-sync`: "recommends" for static MPDs with AST is now correct. "Shall" applies only to dynamic MPDs.
- P3 `#live-to-ondemand`: when `availabilityStartTime` is kept, a UTCTiming element should be
  kept. The rule is in P4 `#live-sync-service`.

## 3. Dependencies on the fix23 (Part 2) branch

- Part 4 links `part02-core-cmaf.html#low-latency-service` twice (`#ll-so-general` and the
  http-ntp UTCTiming rule in `#ll-so-requirements`). The anchor exists only on fix23 (03e19d8). Until that is
  merged, the link is dangling in the integrated build. `check_links.py` does not check
  cross-part anchors.
- The Part 4 function `low_latency_service()` copies the fix23 definition: the low-latency profile
  identifier, or `Latency@target` in a ServiceDescription. It must stay identical to the Part 2
  validator function.
- Some Part 4 references point to Part 2 text that fix23 still has to finish:
  - SAET `#segment-availability-general` (R4-11)
  - element-level `@timeShiftBufferDepth` (R4-12)
  - ATO on the low-latency BaseURL `#availability-time-offset` (R4-14)
  - removing S elements at the end `#explicit-addressing` (R4-32)

  These anchors exist on the base, and only the Part 2 wording is pending. The fix23 handoff
  sections F-2..F-5 were still marked "see the final section" when read.
- `tests/mpd-expectations.yaml` has a Part 2 group entry for a Part 4 example:
  `ll-availability-not-on-adaptation-set` expects the warning P2_AVAILABILITY_REPRESENTATION_LEVEL.
  - If fix23 changes the Part 2 validator, the Part 2 results for the new Part 4 per-rule examples
    may change. Those examples are `ll-availability-on-baseurl`, `ll-availability-on-period`,
    `availability-boolean-forms` and `utc-timing-http-ntp-latency-*`.
  - Re-run `tests/run_mpd_tests.py` after the merge.
