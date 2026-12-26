# Draft: consolidated clarification questions to MPEG Systems (E1)

Campaign 12 update of the Campaign 10 draft (`../c10/mpeg-clarification-package.md`) and of its
Campaign 11 state (decision document, item F-01). Status: 2026-12-25.

**Not for circulation. Not submitted.** The IOPv5 editor alone decides whether and when anything
is submitted to MPEG (instruction 7 E1). The draft contains no ISO text.

**No ISO text has been verified** (the standards library returns register metadata, not text, and the licensed text has not yet been read; see
`ISO-VERIFICATION-REPORT.md`). Every question is therefore marked:

> *To be confirmed after library verification; remove if the standard answers it.*

Clause numbers appear only where an earlier campaign recorded them from a named secondary source;
they are marked "to be verified". The verification task that may remove each question is named.

| No. | Topic | Priority | Standard (edition cited by IOP v5) | Removed if | IOP v5 decision in force |
|---|---|---|---|---|---|
| M-1 | `prft` `media_time` relative to the edit list | high | ISO/IEC 14496-12:2022; ISO/IEC 23009-1:2022 | V-20 answers it | Part 2/4 interim: no presentation-shifting edit list with producer reference times |
| M-2 | ProducerReferenceTime `@type` and the `prft` `flags` | low | ISO/IEC 14496-12:2022; ISO/IEC 23009-1:2022 | V-10 answers it | 2.8: `encoder` 0, `captured` 24, `application` unresolved |
| M-3 | `$Time$` and `$Number$` in one URL template | conditional | ISO/IEC 23009-1:2022 | V-08 answers it (expected) | P2-R211 "should not" |
| M-4 | MPD update constraints for the dynamic-to-static update | low | ISO/IEC 23009-1:2022 | V-22 answers it | Part 4 grace-period rule |
| M-5 | `@contentType` of timed metadata Adaptation Sets | medium | ISO/IEC 23009-1:2022 and :2026 (text and schema) | the text defines a value for timed metadata | Q3: `application` |
| M-6 | `#t=` MPD anchor in multi-Period and dynamic presentations | medium | ISO/IEC 23009-1:2022, MPD anchors annex | V-14 answers it | Part 11: by reference, Issue |

Suggested grouping if the editor sends anything: M-1, M-5 and M-6 first (they affect deployed
content or client behaviour), M-2 and M-4 at low priority, M-3 only if V-08 is unclear.

---

## M-1 Timeline of `prft` `media_time` when the track has an edit list

*To be confirmed after library verification; remove if the standard answers it.*

**Citations (to be verified).** ISO/IEC 14496-12, ProducerReferenceTimeBox: 8.16.5 according to the
DASH-IF CR Low-latency Modes r8. ISO/IEC 23009-1, ProducerReferenceTime: 5.12 according to a working
extraction (not a licensed source). Edit-list semantics of 14496-12: clause to be verified.

**Question.** A ProducerReferenceTimeBox pairs an NTP time with a `media_time` of the reference
track. If the track has an edit list that shifts its presentation timeline relative to its media
timeline (for example to hide audio priming samples), is `media_time`

- **A:** on the media timeline (the timeline of `tfdt` and of decode and composition times, before
  the edit list), or
- **B:** on the presentation timeline (after the edit list)?

And is ProducerReferenceTime `@presentationTime` in the MPD on the same timeline as the box, so that
the two can be compared directly?

**Minimal counterexample.** AAC at 48 kHz, `mdhd` timescale 48000, one edit with `media_time` 1024
(one priming frame). First sample: decode time 0 in `tfdt`, presented at 0 after the edit.

```xml
<AdaptationSet contentType="audio" mimeType="audio/mp4" codecs="mp4a.40.2">
  <ProducerReferenceTime id="1" type="encoder" inband="true"
      wallClockTime="2026-12-01T00:00:00Z" presentationTime="0">
    <UTCTiming schemeIdUri="urn:mpeg:dash:utc:http-iso:2014" value="https://time.example.com/"/>
  </ProducerReferenceTime>
  <SegmentTemplate timescale="48000" duration="96000" startNumber="1"
      media="a-$Number$.m4s" initialization="a-init.mp4"/>
  <Representation id="a" bandwidth="128000" audioSamplingRate="48000"/>
</AdaptationSet>
```

The first segment carries a `prft` with NTP time 2026-12-01T00:00:00Z and `media_time` either 0
(reading B) or 1024 (reading A). Under the other reading the client's latency estimate is off by
21.3 ms; for a 4096-sample edit by 85 ms. A checker comparing the MPD element with the box reports
a mismatch for one of the two encoders below on the same input.

**Implementation evidence** (public source, read 2026-12-24; re-checked unchanged 2026-12-25 for
FFmpeg `movenc.c`).

| Implementation | Reading |
|---|---|
| FFmpeg `libavformat/movenc.c` (`mov_write_prft_tag`) | writes the packet presentation timestamp (B); `tfdt` is written pre-edit |
| GPAC (`mux_isom.c`, `movie_fragments.c`, at 372ac036) | writes the composition time before its own shift; its reader matches `media_time` to DTS + CTS offset (A) |
| dash.js, Shaka Player | use `media_time` at face value, without edit-list handling |
| observed public streams (Campaign 6) | both conventions occur |

**IOP v5 interim position.** Part 2 and Part 4 recommend that Representations with producer
reference times do not use an edit list that shifts the presentation timeline, so both readings
coincide; checks report both readings and do not fail on a difference of the edit shift (Note
V-20).

**Proposed clarification.** State in ISO/IEC 14496-12 on which timeline `media_time` lies, and in
ISO/IEC 23009-1 that ProducerReferenceTime `@presentationTime` and the `prft` `media_time` of the
same Representation are on the same timeline (or how to convert between them).

---

## M-2 ProducerReferenceTime `@type` and the `prft` `flags`

*To be confirmed after library verification; remove if the standard answers it.*

**Citations (to be verified).** ISO/IEC 14496-12, ProducerReferenceTimeBox `flags`: 8.16.5 per r8.
ISO/IEC 23009-1, ProducerReferenceTime `@type` (`encoder`, `captured`, `application`): clause to be
verified.

**Question.** Which `prft` `flags` values correspond to each ProducerReferenceTime `@type`? In
particular, does any value correspond to `application`? Is a `flags` value outside the
correspondence (for example 1, "encoder output" in some libraries) an error when `@inband` is true?

**Minimal counterexample.**

```xml
<ProducerReferenceTime id="2" type="application" inband="true"
    applicationScheme="urn:example:clock" wallClockTime="2026-12-01T00:00:00Z" presentationTime="0"/>
```

The segments carry `prft` with `flags` 16. dash.js reads 16 as `application`; the r8 mapping and
IOP v5 recommendation 2.8 define no value for `application`, so a checker cannot say whether the
box matches the element.

**Implementation evidence.** r8: 0 = `encoder`, "flags 8 and 16 set" (24) = `captured`. FFmpeg
writes 24 by default and 0 from encoder side data; its DASH muxer maps any non-zero value to
`captured`. GPAC writes 0 and 4. mp4ff defines 0, 1, 2, 4, 8 and 24. dash.js maps 0, 16, 24 to
`encoder`, `application`, `captured`.

**IOP v5 position (recommendation 2.8).** `encoder` 0, `captured` 24; `application` unresolved;
other values are not called invalid until the standard is checked (Note V-10).

**Proposed clarification.** A table in ISO/IEC 23009-1 (or 14496-12) that maps each `@type` to the
`flags` values, including `application`.

---

## M-3 `$Time$` and `$Number$` in one `SegmentTemplate@media` (conditional)

*To be confirmed after library verification; remove if the standard answers it.* Expected to be
answered by V-08; send only if the text is unclear.

**Citation (to be verified).** URL template identifiers: cited by dashcheck as 5.3.9.4.

**Question.** May one `SegmentTemplate@media` contain both `$Time$` and `$Number$`? If yes, must
they identify the same Media Segment?

**Minimal counterexample.**

```xml
<SegmentTemplate timescale="1000" startNumber="1" media="v-$Number$-$Time$.m4s" initialization="v-init.mp4">
  <SegmentTimeline><S t="0" d="2000" r="9"/></SegmentTimeline>
</SegmentTemplate>
```

**Implementation evidence.** dash.js and Shaka substitute both consistently; dashcheck reports an
error; the DASH-IF Conformance Software has no rule; the DASH-IF Timing Model requires "either".

**IOP v5 position.** P2-R211 "should not" (open/editor-resolved), Note V-08.

**Proposed clarification.** One sentence stating whether the combination is permitted.

---

## M-4 MPD update constraints for the update that makes a dynamic MPD static

*To be confirmed after library verification; remove if the standard answers it.*

**Citation (to be verified).** MPD update constraints: 5.4.1 per the DASH-IF Timing Model.

**Question.** When a dynamic MPD is replaced at the same location by a static MPD (after the
update that removed `MPD@minimumUpdatePeriod`), is that replacement an MPD update subject to the
update constraints (Period identifiers, `@presentationTimeOffset`, Representation timing unchanged),
or is the static MPD a new description to which they do not apply?

**Minimal counterexample.** Dynamic MPD, last update:

```xml
<MPD type="dynamic" availabilityStartTime="2026-12-01T00:00:00Z" publishTime="2026-12-01T01:00:00Z"
     mediaPresentationDuration="PT1H" timeShiftBufferDepth="PT30M" maxSegmentDuration="PT2S" minBufferTime="PT2S"
     profiles="urn:mpeg:dash:profile:isoff-live:2011">
  <Period id="p0" start="PT0S"> ... SegmentTemplate presentationTimeOffset="0" ... </Period>
</MPD>
```

Then, at the same URL:

```xml
<MPD type="static" mediaPresentationDuration="PT50M" minBufferTime="PT2S"
     profiles="urn:mpeg:dash:profile:isoff-live:2011">
  <Period id="vod" start="PT0S"> ... SegmentTemplate presentationTimeOffset="540000000" ... </Period>
</MPD>
```

(Period identifier changed, start trimmed by 10 min, PTO changed: a live-to-VoD conversion in
place.)

**Implementation evidence and DASH-IF texts.** The DASH-IF Timing Model applies the update rules to
changes made together with the type change (A). DASH-IF IOP v4.3 4.6.4 and the DASH-IF live-to-VoD
document permit on-demand modifications together with, or after a grace period following, the type
change (B). dash.js applies the static MPD without checking; Shaka re-bases Period starts.

**IOP v5 position (Part 4, Note V-22).** In-place change without modification when the first
Period starts at 0 and nothing has left the time shift buffer; otherwise modifications only after a
grace period of `MPD@minimumUpdatePeriod` + `MPD@maxSegmentDuration`.

**Proposed clarification.** State whether the update constraints apply to the update that changes
`MPD@type`, and if they do not, what a client that has buffered content must do.

---

## M-5 `@contentType` of timed metadata Adaptation Sets

*To be confirmed after library verification; remove if the standard answers it.*

**Citation.** `AdaptationSet@contentType` semantics: clause to be verified. Schema evidence only
(not a substitute for the text, Q4): in the MPD schemas of the 2022 and 2026 editions
(MPEGGroup/DASHSchema, tags `5th-Ed` and `6th_Edition`), the type of `@contentType`
(`RFC6838ContentTypeType`) allows `text`, `image`, `audio`, `video`, `application` and `font`.

**Question.** Which `@contentType` value should an Adaptation Set of ISO BMFF timed metadata tracks
(handler `meta`, for example the DASH-IF event and metadata tracks) carry? Is `application` the
intended value, or should the text and schema define a value for timed metadata?

**Minimal counterexample** (the published DASH-IF IOP v5 Part 10 v5.0.0, examples 9-1 and 9-2):

```xml
<AdaptationSet contentType="meta" mimeType="application/mp4" codecs="evte">
  <EssentialProperty schemeIdUri="urn:dashif:events:metadataconfiguration:2022"/>
  ...
</AdaptationSet>
```

This MPD is not schema-valid.

**Implementation evidence.** Schema validators (the DASH-IF Conformance Software with the
5th-edition XSD, dashcheck with the embedded 6th-edition XSD) reject `meta`. dash.js identifies
these Adaptation Sets by the descriptor and `@codecs`.

**IOP v5 decision (Q3, alternative A).** Part 10 requires `contentType="application"` (separate
technical correction, Part 10 maintenance line), with a note that clients identify timed metadata
Adaptation Sets by the descriptor and `@codecs`.

**Proposed clarification.** Either confirm `application` for timed metadata in the
`@contentType` semantics, or add a value; in the latter case IOP v5 would follow in a later
revision.

---

## M-6 The `#t=` MPD anchor in multi-Period and dynamic presentations

*To be confirmed after library verification; remove if the standard answers it.*

**Citation (to be verified).** MPD anchors (`t` and `period` parameters): annex of ISO/IEC 23009-1,
as quoted in the public DASH-IF-IOP issue 416; annex number to be verified.

**Question.** For a presentation with several Periods, and for a dynamic MPD whose Periods carry
`Period@start`:

1. Is the time of `#t=` counted from the start of the presentation (for a dynamic MPD,
   `MPD@availabilityStartTime`) or from the start of a Period?
2. When `#t=` and `#period=` are both present, is `t` relative to that Period?
3. What does the client do when the time falls into a gap between Periods, or before the first
   Period's start?

**Minimal counterexample.**

```xml
<MPD type="dynamic" availabilityStartTime="2026-12-01T00:00:00Z" publishTime="2026-12-01T02:00:00Z"
     minimumUpdatePeriod="PT10S" timeShiftBufferDepth="PT2H" maxSegmentDuration="PT2S" minBufferTime="PT2S"
     profiles="urn:mpeg:dash:profile:isoff-live:2011">
  <Period id="p1" start="PT1H"> ... </Period>
  <Period id="p2" start="PT1H30M"> ... </Period>
</MPD>
```

URL `https://example.com/live.mpd#t=600`: playback at 00:10 after `availabilityStartTime` (before
the first Period: no content) or 10 min into a Period? `#period=p2&t=600`: 01:40 or 01:30 + 600 s?

**Implementation evidence.** The public issues DASH-IF-IOP#416 and IOPv5#77 report the conflict
from deployment. Client behaviour was not tested in this campaign.

**IOP v5 position.** Part 11 `#mpd-anchors`: MPD anchors by reference to ISO/IEC 23009-1, no IOP
rule, Issue and Note V-14.

**Proposed clarification.** State the reference point of `t` for static and dynamic MPDs, with and
without `period`, and the behaviour for a time outside every Period.

---

## Questions removed or not included

| Item | Reason |
|---|---|
| `@duration` with a SegmentTimeline | IOP design choice (recommendation 2.6); V-08 gives the ISO basis; no MPEG question needed |
| `@profiles` subset relation | V-09 reading; not an MPEG question (Campaign 10 recommendation) |
| ServiceDescription precedence | V-11 reading; DVB-DASH already cites the table; an MPEG question only if V-11 shows the text is silent |

None was removed because a standard answered it: no standard text has been read.
