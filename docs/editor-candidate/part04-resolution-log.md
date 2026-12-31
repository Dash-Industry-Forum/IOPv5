# Part 4 resolution log (editor's candidate 0.5, 2026-12-24; revision 0.6 reconciled with Part 2)

Branch `integration/work-p4` (base bc76d78). This log covers every earlier register item that
touches Part 4 and how the editor directions of 2026-12-24 (`EDITOR-DIRECTIONS.md`, directions
A to H) resolve it. "Where" names the Part 4 anchor and the requirement identifiers of
`docs/reconciliation/part04/requirements.yaml`. Status: **resolved** (implemented),
**handoff** (implemented in Part 4; another part has to act), **open** (the sources cannot
settle it). Clause numbers of ISO/IEC 23009-1 were not checked (no access to the standards
library).

## Source status

- **r8** ("Low-latency Modes for DASH", https://dashif.org/docs/CR-Low-Latency-Live-r8.pdf,
  SHA-256 0f2c2421…81ad2): technical starting point (direction G). Public, cover status
  "Agreed", listed by DASH-IF as agreed additions for the next version. Approving body beyond
  the Live Task Force and IPR review are not recorded. Stated in `#live-sources` and
  `#ll-r8-reconciliation`, and in the inventory agreement string for source `r8`.
- **r9**: not public, draft status; not used as a source. Mentioned only where the existing
  text noted deferrals (fast switching, Broadcast TV).
- **IOP v4.3**, **Timing Model** (commit 6202416), **live2vod** (commit 5618939): agreed or
  pre-published DASH-IF text; recorded as sources `v43`, `tm`, `l2v`.

## Register items

| Item | Topic | Resolution | Dir. | Where | Status |
|---|---|---|---|---|---|
| W0 | Who agreed r8 | Not determinable from public sources; r8 used as starting point with that status stated, no WG question kept | G | `#live-sources`, `#ll-r8-reconciliation`, inventory `agreement.r8` | resolved |
| P1 / #41 / C7 | ATO/ATC on Representation level; several ATO values | Same effective value for every Representation (shall), Adaptation Set level or above (should), one element only (should, #41 option iii); effective value defined in Part 2 | D | Part 2 `#segment-availability-general` P2-R169 (shall), P2-R206 (should), `#availability-time-offset`; Part 4 `#availability-window` P4-R020 (`MPD@timeShiftBufferDepth` only), `#ll-chunked-as` P4-R260..R262; validators | resolved (H-1 done in 0.6) |
| D-P2-01 / C4 | `@availabilityTimeComplete` | `false` required (effective) for Chunked Adaptation Sets; absent for Segment Adaptation Sets; client rule of r8 kept | D | P4-R106, R143, R261; Part 2 `#availability-time-complete` links `#ll-chunked-as` | resolved (H-2 done in 0.6) |
| P2 | Presentation time anchor | PTA = `@presentationTime` (option a); r8 example gives 3.5 s; legacy anchors kept | E | `#ll-client` P4-R263..R265 | resolved |
| P3 / C8 | `$Number$` and `$Time$` | "or". Whether ISO/IEC 23009-1 permits both identifiers in one template could not be checked [STD unchecked]; r8 elsewhere, Part 2 ("either") and every implementation use one of them, so "or" is the only reading consistent with the sources | B | `#ll-adaptation-set` P4-R101 | resolved; Part 12 P12-2-MPD-22 in handoff-p4-to-p12 |
| P4 | Segment duration variation | Refers to Part 2 simple/explicit addressing tolerance | B | P4-R102; Part 2 `#simple-addressing-inaccuracy` (P2-R195), `#segment-durations` | resolved (H-4 done in 0.6) |
| P5 / #87 | Robustness and failover | IOP v4.3 4.8.2–4.8.6 restored; v4.3 4.8.7/4.8.8 replaced by one requirement; LL failover guidance | G | `#live-robustness` P4-R213..R223, `#ll-failover` | resolved (H-6 done in 0.6: Part 2 `#segment-loss-handling` P2-R207, P2-R208) |
| P6 | emsg placement and ATC vs Part 2/10 | Kept for Low-Latency Chunked Adaptation Sets; Part 10 v5.0.0 has no contrary rule; ATC see D-P2-01 | D, G | P4-R113..R115, R143 | resolved |
| P7 | LL UTCTiming schemes | Three millisecond-accurate schemes kept; equal to the Part 2 low-latency set | E | P4-R083 | resolved |
| P8 | Examples contradicting rules | Examples follow the rules (done in 0.4); FFmpeg skeleton and Example 1 corrected (C52) | G | `#ll-ffmpeg-config`, `#ll-ffmpeg-examples` | resolved |
| P9 | Informative r8 text | LL010 (HTTPS), LL171 (frequent RAP Representation), LL251 (`$Time$`, no nominal durations) restored as guidance | G | `#ll-guidelines-general` | resolved |
| P10 | prft flags and WCA formula | flags 0 = encoder, 24 = captured; WCA = WC − (PT − PTO)/TS | E | `#ll-prft`, `#ll-prft-linkage` P4-R258 | resolved |
| P11 | ATC named twice; SSD definition | Second attribute is ATO (P4-R106); SSD wording of the draft kept (editorial, no requirement) | G | P4-R106, `#ll-introduction` | resolved |
| D-P2-02 / D-P2-11 / C1–C3 | UTCTiming presence, schemes, system clock | "shall" with the Part 2 list; no system-clock default; v4.3 4.7.2/4.7.3 rules restored | E | `#live-sync-service` P4-R063, R207, `#live-sync-client` P4-R066, R209..R212 | resolved; P4-R064 retired |
| D-P2-03 / C5 | Gaps | Signalled gaps permitted in live (direction C overrides option a); gap-free set in Part 2 | C | `#live-segment-derivation`, `#live-robust-encoder-failure` P4-R220; Part 2 `#signalled-gaps`, `#gap-free-constraints` | resolved (H-3 done in 0.6) |
| D-P2-07 item 6 / C6 | SegmentTimeline changes, negative `@r` | Changes follow Part 2 explicit addressing; negative `@r` constrained by Part 2 | B | P4-R193, `#live-segment-derivation` | resolved |
| D-P2-07 item 11 | `@endNumber` / last Segment number | Last Segment signalling restored (MPD update preferred, lmsg, last-segment-number descriptor); `@endNumber` semantics stay with Part 2 | G | `#live-mpd-last-segment` P4-R201..R206 | resolved |
| D-P2-08 | Home of the Timing Model live statements | Live-specific statements 47–49, 52–65, 69, 70, 72, 74, 75, 78, 80, 85, 87 placed in Part 4 | A, G | P4-R180..R200, `#live-mpd-update-constraints` | resolved |
| I-3 / D-T-01 / D-T-01a | PRFT level | Adaptation Set or every Representation with the same mapping; AS+Rep of same `@type` agree | E | P4-R094 (references Part 2 P2-R175, P2-R176; P4-R256 retired in 0.6); validators | resolved |
| D-T-02 | PRFT ↔ prft linkage, `@id`, referenceId | Linkage defined; `@id` unique in MPD; `Latency@referenceId` resolves | E | `#ll-prft-linkage`, P4-R251, R252, R258; Part 2 P2-R177, P2-R178 (P4-R253 retired in 0.6) | resolved |
| D-T-03 | Timescale arithmetic | Offsets W − P/TS and U − m/TS_m stated in Part 2; the working tolerance (2 ms) is the same in the Part 2 and Part 4 validators, and a difference above it is a warning until the tolerance is agreed | E | Part 2 `#producer-reference-time` P2-R180; `#ll-prft-linkage` | resolved |
| D-T-04 | R098 | `@presentationTime` = PTO is a "should"; consistency rule "shall" | E | Part 2 P2-R181, P2-R180 (P4-R098, P4-R255 retired in 0.6) | resolved |
| D-T-05 | Edit lists | Interim "should not"; Issue box kept | E | Part 2 P2-R183 and Issue in Part 2 `#producer-reference-time`, referenced by the Issue in `#ll-adaptation-set` (P4-R257 retired in 0.6) | **open** (Q1) |
| D-T-06 | `@wallClockTime` format | xs:dateTime with time zone (shall), UTC (should) | E | Part 2 P2-R179 (format, shall); P4-R254 (UTC, should) | resolved |
| D-T-07 | Negative/large media times | no negative media time; version 1 when ≥ 2^32 possible | E | Part 2 P2-R182 (P4-R259 retired in 0.6) | resolved |
| D-P3-03 | Live-only attributes in static MPDs | TSBD/MUP "should not"; AST may stay | C, F | P4-R226, R227 | handoff P3 item 1–2 |
| D-P3-06 | Owner of the live-to-VoD transition | Part 4 owns the live-side procedure; static MPD per Part 2/3 | C, F | `#live-to-vod` P4-R224..R248 | handoff P3 |
| live2vod | Incorporation | Scenarios, content offering, Period timing, scheduled/bounded, same-URL transition (reconciled with the Timing Model update constraints: in-place type change only with first Period@start 0, otherwise after the grace period), client behaviour; three example MPDs | C | `#live-to-vod*` | resolved |
| #50 | Seeking in the effective TSB | Timing Model rule restored | G | P4-R183 | resolved |
| #56 | `lmsg` role | IOP v4.3 4.4.3.5 rules restored (may / should / shall) | G | P4-R203, R204, R206 | resolved |
| #83 | TSBD interpretation | Timing Model semantics kept (window relative to now), not "minimum guaranteed window" | G | `#time-shift-buffer` | resolved |
| #84 | Client rules for dynamic MPD processing | Update constraints, `@id` tracking, removal robustness, refresh logic | G | P4-R194, R198, `#live-mpd-refreshes` | resolved |
| #85 | Last-segment-number placement | Descriptor on Adaptation Set or Representation | G | `#live-mpd-last-segment` | resolved |
| #86 | Not offering the last Segment | MPD update preferred; other means listed | G | P4-R201, R202 | resolved |
| #87 | 404 handling | Live reactions restored; refresh MPD before treating a 404 after the end as error | G | `#live-robust-http`, P4-R205 | resolved (H-6) |
| #88 | Broadcast TV profile | Deferred in r8; not specified (note) | G | `#ll-multicast` region | resolved (out of scope of this edition) |
| C52 | Part 4 Example 1 | `-re` added (real-time pacing), GOP 45 at 30 fps for 1.5 s Segments kept, `&` escaped, skeleton uses `-write_prft 1` without `-export_side_data`, `wallClockTime` spelling in the restored r8 procedure | G | `#ll-ffmpeg-config`, `#ll-ffmpeg-examples`, `#ll-prft` | resolved |
| Part 13 P4-1..9 | Review findings | 1 UTCTiming: done; 2 `$Number$`/`$Time$`: done; 3 ATO Representation level: done; 4 ATC rule: stated; 5 per-Representation PRFT: added; 6 gap/MPD duration: follow Part 2; 7 duplicates: P4-R004/R005/R034 retired, references to Part 2; 8 coverage: MPD updates, robustness, end of live, LL client and latency computation done; MPD Patch out of this edition (note), `MPD@availabilityEndTime` and element-level `@timeShiftBufferDepth` noted; 9 profile identifier: handoff to Part 1 | A–G | as listed | resolved / handoff |
| MPD Patch | In or out | Out of this edition: no source of Part 4 specifies it and no interoperability evidence was available | G | note in `#live-mpd-updates` | resolved |

## r8 contradictions and resolutions

1. PTA "@presentationTime − PTO" vs example (PTA = PTO): PTA = `@presentationTime`.
2. WCA = WC + (PT − PTO): WCA = WC − (PT − PTO)/TS.
3. prft flags 8|16 for both encoder and capture time: 0 = encoder, 24 = captured.
4. "`$Number$` and `$Time$`": "or".
5. ATO/ATC per Representation vs no Representation-level availability attributes: same effective value, AS level recommended.
6. ATC "FALSE" in text vs "TRUE" in Table 3: `false`.
7. Item 3 of 9.X.4.4 names ATC twice: ATC and ATO absent.
8. UTCTiming "shall"/3 schemes vs live clause "should"/6 schemes: "shall" in both; Part 2 list plus LL subset.
9. Segment duration "shall not vary more than indicated": Part 2 addressing tolerance.
10. PRFT on Adaptation Set only vs encoders per Representation: either arrangement.
11. Robustness references to v4.3 4.8 that the draft lacked: restored.

## Open questions

- **Q1 (D-T-05) Edit lists and `prft` media time.** It is not established whether the
  `media_time` of a `prft` box is on the track's media timeline before or after its edit list.
  ISO/IEC 14496-12 and ISO/IEC 23009-1 can be read either way in the text available to the
  editor. Packagers in the field use both readings (campaign 8 evidence, observation O-10); the
  FFmpeg and GPAC artefacts examined have no effective edit list, so they give the same result
  for both readings and cannot settle the question. Part 2 avoids the case with a "should not"
  (P2-R183, which replaces P4-R257); conformance checks report both readings. Needs an MPEG
  clarification. The question is recorded once, in the Part 2 Issue; Part 4 refers to it.
- **Q2 Low-latency profile identifier registration.** `http://www.dashif.org/guidelines/low-latency-live-v5`
  is taken from r8; whether it is registered, and whether its host should be `dashif.org` like
  other DASH-IF identifiers, cannot be determined from the sources (handoff to Part 1).

- **Q3 `$Time$` and `$Number$` in one template.** Part 4 requires one of them ("or",
  P4-R101) and does not use both. Whether ISO/IEC 23009-1 permits both in one template is not
  settled by the public sources; the question is recorded in the Part 2 Issue in
  `#template-variables` and needs the licensed text or an MPEG answer.

The placeholder Part 2 anchors of 0.5 (`#availability-time-offset`, `#gap-free-constraints`)
were replaced by real Part 2 anchors in 0.6.

## Validator and examples

`tools/validation/validate_part4_live_mpd.py`: 15 new requirement checks; UTCTiming missing is
now ERROR; P4_LL_PRFT_PRESENTATION_TIME is WARNING; P4_FIRST_PERIOD_START_NEGATIVE now names
Part 2 as its basis. Examples: 15 per-rule MPDs and 3 live2vod MPDs added; all PRFT `@id`
values made unique; chunked examples now signal ATO and ATC on the Adaptation Set
SegmentTemplate. All are schema-valid under the 5th and 6th edition schemas.

## Revision 0.6: reconciliation with Part 2 (2026-12-24)

Branch `integration/work-p24`; details in `p2-p4-consistency.md`, identifier changes in
`handoff-p24-to-p12.md`.

| Handoff item (`handoff-p4-to-p2.md`) | Status | Part 2 anchor |
|---|---|---|
| H-1 effective `@availabilityTimeOffset` / `@availabilityTimeComplete` | done | `#availability-time-offset`, `#availability-time-complete`, `#segment-availability-general` |
| H-2 `@availabilityTimeComplete` in forbidden techniques | done | `#forbidden-techniques`, `#availability-time-complete` (link to `#ll-chunked-as`) |
| H-3 gap-free constraint set | done | `#gap-free-constraints`, `#signalled-gaps`, `#gap-client-behaviour` |
| H-4 simple addressing tolerance | done | `#simple-addressing-inaccuracy`, `#segment-durations` |
| H-5 last Period duration of a static MPD | done | `#first-last-period-timing` (validator relaxed) |
| H-6 generic HTTP handling | done | `#segment-loss-handling` |
| H-7 clock synchronization | done | `#clock-sync` (PC-P2-02 Issue closed) |
| H-8 references used | done | all anchors exist; checked by script |

Changes in Part 4: the general definitions (available, availability window, effective
availability time offset, chunked availability) and the common ProducerReferenceTime and
`prft` rules are referenced in Part 2; P4-R021..R023, R084, R098, R253, R255..R257 and R259
retired; P4-R020 keeps `MPD@timeShiftBufferDepth`; P4-R208 restores the Timing Model
"shall" for LeapSecondInformation (with P4-R269 for clients); validator codes of rules now in
Part 2 name the Part 2 identifier, with the severity of the Part 2 validator.
