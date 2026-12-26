# Draft: questions to MPEG on ISO/IEC 23009-1 and ISO/IEC 14496-12

Local draft, Campaign 10. **Not for circulation.** It is not to be sent, posted or filed without
the IOPv5 editor's approval. It contains no ISO text. Clause numbers marked "to be verified" come
from secondary sources and have not been checked against the licensed text.

Only questions that the public DASH-IF texts, the implementation evidence and a reading of the
licensed text are unlikely to settle are included. The other open questions of the IOPv5 editor's
candidate are IOP design choices or verification tasks. Their details are in
`docs/editor-candidate/c10/questions/SUMMARY.md`.

| No. | Topic | Priority | Standard |
|---|---|---|---|
| M-1 | Timeline of `prft` `media_time` when the track has an edit list | high | 14496-12, 23009-1 |
| M-2 | Correspondence between `prft` `flags` and ProducerReferenceTime `@type` | low | 14496-12, 23009-1 |
| M-3 | `$Time$` and `$Number$` in one `SegmentTemplate@media` (conditional) | conditional | 23009-1 |
| M-4 | MPD update constraints for the update that changes `MPD@type` to `static` | low | 23009-1 |

---

## M-1 Timeline of `prft` `media_time` in the presence of an edit list

**Clauses**

- ISO/IEC 14496-12, ProducerReferenceTimeBox: 8.16.5 according to the DASH-IF CR Low-Latency
  Modes r8, to be verified.
- ISO/IEC 23009-1, ProducerReferenceTime: 5.12 according to a working extraction, to be verified.

**Question.** A ProducerReferenceTimeBox pairs an NTP timestamp with a `media_time` of the
reference track. The track can have an edit list that shifts its presentation timeline relative to
its media timeline, for example to hide the priming samples of an audio codec. Is `media_time`:

- **Reading A:** a time on the media timeline of the track, the timeline of `tfdt` and of the
  decode and composition times, before the edit list is applied; or
- **Reading B:** a time on the presentation timeline, after the edit list is applied?

**Why it matters.**

- A DASH client that compares the in-band mapping with an MPD ProducerReferenceTime, or that
  computes latency from `prft`, obtains results that differ by the edit-list shift. That is about
  21 ms for one AAC frame at 48 kHz, and 85 ms for a 4096-sample edit.
- ProducerReferenceTime `@presentationTime` is on the Representation's presentation timeline, so
  the same question decides how the MPD element and the box are compared.

**Implementation evidence** (public source code, read 2026-12-24)

| Implementation | Reading |
|---|---|
| FFmpeg `libavformat/movenc.c` (commit 271954a4f86e, l. 6623-6671) | Writes the packet presentation timestamp, post-edit (B); `tfdt` is written pre-edit |
| GPAC `src/filters/mux_isom.c`, `src/isomedia/movie_fragments.c` (commit 372ac036e368) | Writes the packet composition time before its own timestamp shift; its reader matches `media_time` to DTS + CTS offset (A) |
| dash.js, Shaka Player | Read `media_time` at face value, without edit-list handling |
| Observed streams (DASH-IF campaign data) | Both conventions occur |

**IOP interim position.** IOP v5 Part 2 recommends that Representations with producer reference
times do not use an edit list that shifts the presentation timeline. Producers use `tfdt` and
composition offsets instead, so both readings coincide. Conformance checks report both readings
and do not fail on a difference of the size of the edit shift.

---

## M-2 Correspondence between `prft` `flags` and ProducerReferenceTime `@type`

**Clauses**

- ISO/IEC 14496-12, ProducerReferenceTimeBox, `flags` semantics: 8.16.5 per r8, to be verified.
- ISO/IEC 23009-1, ProducerReferenceTime `@type` (`encoder`, `captured`, `application`): to be
  verified.

**Question.** Does ISO/IEC 23009-1, or ISO/IEC 14496-12, define which values of the `prft` `flags`
correspond to each ProducerReferenceTime `@type`? In particular, does any value correspond to
`application`? Two readings are possible:

- **Reading A:** the correspondence is defined only for `encoder` (`flags` 0, encoder input) and
  `captured` (24); `application` has none.
- **Reading B:** further values correspond, for example 16 to `application`, or 1 (encoder output)
  to `encoder`.

**Implementation evidence**

- The DASH-IF CR r8 maps 0 to `encoder` and "flags 8 and 16 set" to `captured`.
- FFmpeg writes 24 by default, and 0 from encoder side data. Its DASH muxer maps any non-zero
  value to `captured`.
- GPAC writes 0 and 4.
- The mp4ff library defines 0, 1, 2, 4, 8 and 24.
- dash.js maps 0, 16 and 24 to `encoder`, `application` and `captured`.

**IOP interim position.** As proposed in Campaign 10: 0 is `encoder`, 24 is `captured`, and other
values correspond to neither. A low priority, because the correspondence for 0 and 24 is
consistent everywhere.

---

## M-3 `$Time$` and `$Number$` in one `SegmentTemplate@media` (conditional)

**Condition.** Send only if the reading of the URL-template clause of ISO/IEC 23009-1 by the IOPv5
editor (verification task V-08) does not settle it. dashcheck cites the clause as 5.3.9.4; the
number is to be verified.

**Question.** May one `SegmentTemplate@media` contain both `$Time$` and `$Number$`?

- **Reading A:** no, only one of them.
- **Reading B:** yes, and both then identify the same Media Segment.

**Implementation evidence**

- dash.js and Shaka Player substitute both consistently.
- dashcheck reports an error.
- The DASH-IF Conformance Software has no rule.
- The DASH-IF Timing Model requires "either" of them.

**IOP interim position.** "Should not" (Part 2).

---

## M-4 MPD update constraints for the update that makes a dynamic MPD static

**Clause.** ISO/IEC 23009-1, MPD update constraints (5.4.1 per the DASH-IF Timing Model, to be
verified).

**Question.** When a dynamic MPD is replaced at the same URL by a static MPD, after the last update
that removed `MPD@minimumUpdatePeriod`, does that replacement count as an MPD update subject to the
update constraints? Two readings are possible:

- **Reading A:** yes. Period identifiers, `@presentationTimeOffset` and the timing of
  Representations must not change.
- **Reading B:** no. The static MPD is a new Media Presentation description, and clients that have
  stopped updating are not affected.

**Implementation evidence and DASH-IF texts**

- The DASH-IF Timing Model applies the update rules to content changes made together with the type
  change (reading A).
- DASH-IF IOP v4.3 4.6.4 and the DASH-IF live-to-VoD document permit on-demand modifications
  together with, or after a grace period following, the type change (reading B).
- dash.js applies the static MPD without checking.
- Shaka Player re-bases Period starts on the transition.

**IOP interim position** (Part 4). An in-place change without modification is permitted when the
first Period starts at 0 and nothing has left the time shift buffer. Otherwise, modifications only
after a grace period of `MPD@minimumUpdatePeriod` + `MPD@maxSegmentDuration`.
