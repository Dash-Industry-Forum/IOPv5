# Part 4: differences from change request r8

Clause names without a number are clauses of the draft. `requirements-r8.csv` has every sentence with both texts.

## 1. Restored: lost by mistake

| r8 clause | Draft clause | What is back |
|---|---|---|
| 9.X.3 | Definitions | Low-Latency DASH Client: "and can meet the target latency requirements". Chunked and Segment Adaptation Set: "that follow the requirements of this specification, namely providing" |
| 9.X.4.2, item 1 | General Service Offering Requirements | Target latency depends on the type of the producer reference time; `Latency@max` and `@min`; `PlaybackRate`; other parameters of Annex K |
| 9.X.4.2, items 2 to 7 | same | `UTCTiming` in the MPD (`shall`, three schemes); `LeapSecondInformation`; MPD validity expiration events; one Low-Latency Adaptation Set for each media type; identical `UTCTiming` in all `ProducerReferenceTime` elements; Event Message Streams |
| 9.X.4.3, item 3 | Low-Latency Adaptation Set | `SegmentTimeline` option; `$Number$` for `@duration` |
| 9.X.4.5, item 6 | Low-Latency Chunked Adaptation Set | Position of `emsg` boxes |
| 9.X.4.5, item 7 | same | Segment duration or Resync Representation for downswitching; with the second option: no overlap (`shall`) and alignment of chunks across Representations (`shall`); notes 1 and 2 |
| 9.X.5, items 1 to 3 | Low-Latency Client | Both types of Adaptation Set at the same time (`shall`); legacy and DVB content |
| 9.X.5, items 5, 5b, 5c, 5d | same | Service description: maximum and minimum latency, playback rate |
| 9.X.5, items 6 to 12 | same | Availability time offset, joining, Resynchronization Points, bandwidth estimation, failover, drift, content protection |
| 9.X.6.2.3 | Producer Reference Time | Information in the MPD recommended; several elements possible |
| 9.X.6.2.8 | Resynchronization Points | `@dT`, `@dImax`, `@dImin`, `@type` for chunks and for random access Representations |
| 9.X.6.2.10 | Leap Second Information (new clause) | Reference to DVB-DASH |

### SegmentTimeline, before and after

- Before: "One of the following shall be present: the SegmentTemplate@duration attribute, or SegmentTemplate@media with $Number$ and $Time$."
- After: "One of the two shall be present: the SegmentTemplate@duration attribute and the SegmentTemplate@media with $Number$, or the SegmentTimeline element and the SegmentTemplate@media with $Number$ and $Time$."

## 2. Words changed in the restored text

Apart from these, the restored words are those of r8.

| r8 | Draft |
|---|---|
| Typed clause numbers of r8 | Links to the same clause of the draft |
| clause 4.5 (MPD validity expiration events) | Link to "MPD- and Segment-based Live Service Offering". r8 means a clause of IOP v4.3, which was not available. The linked clause is the only one in Part 4 that describes these events |
| clause X (content protection) | Part 6 |
| Annex K of the ISO/IEC 23009-1, 4th edition [X6] | to Annex K of ISO/IEC 23009-1 |
| [X7] after ISO/IEC 23009-1:2020/Amd.1 | Removed; r8 has no entry [X7] |
| EEL or EDL | End-to-End Latency or Encoder-Display Latency, as links to the definitions |
| at least one the following | at least one of the following |
| with the value be millisecond accurate and shall be restricted to one of the followings @schemeIdUri set to one of the following | with the value being millisecond accurate and shall be restricted to @schemeIdUri set to one of the following |
| in the Adaptation Set and the and it contains | in the Adaptation Set and it contains |
| then in additional the following applies | then in addition the following applies |
| It should be able / It shall implement (client, items 2, 3 and 5) | The client should be able / The client shall implement |
| see below item 8 | see the item on Resynchronization Point information below |
| Note 1: This permits | The second option permits |
| "On Adaptation Set level", "On Representation level" as separate lines | In the sentence before the list |

The draft uses lists without numbers where r8 has numbers.

## 3. Existing editorial differences

The CSV file marks them as editorial or moved. Three deserve a look:

- "Low-Latency Segment Adaptation Sets are identified by the setting in 2 and 4 above" (r8) became "by the settings above". r8 means only the single `moof` and the Segment duration.
- r8 calls the second type "Low-Latency Segmented Adaptation Set" in the definition and "Segment" elsewhere. The draft uses "Segment" everywhere.
- "the segment should be broken after a multiple of 4-5 frames" (r8) became "the chunk should therefore be broken". The draft is right; r8 speaks about chunks there.

## 4. Open differences

| Class | r8 | Question |
|---|---|---|
| weakened | 9.X.4.3, item 4: reference to the rules for the variation of the segment duration | P4 |
| weakened | 9.X.7.1.1, item 4: list of sources for the client configuration | P9 |
| strengthened | 9.X.4.4, item 3: `@availabilityTimeOffset` | P11 |
| missing | 9.X.4.5, item 5 | P1 |
| missing | 9.X.5, items 4 and 5a | P2 |
| missing | 9.X.4.2, item 8 | P5 |
| missing | informative text | P9, P10 |

## 5. Numbers, names and formulas

**Low-latency clauses without the example clauses.** Every attribute, element name, URN and number in code or text was looked up in r8. All are there. The only exceptions are references to files and to r8 itself. Checked by eye as well:

| Value | r8 | Draft |
|---|---|---|
| Profile | `http://www.dashif.org/guidelines/low-latency-live-v5` | same |
| Target latency | typically 2 to 10 seconds | same |
| Start-up delay | 1-2 seconds | same |
| Segment duration, Segment Adaptation Set | at most 50 % (`shall`), 30 % (`should`) | same |
| Segment duration that needs an added Representation | larger than 50 % of the target latency | same |
| Video chunks | 4-5 frames, 160-200 ms at 25 Hz | same |
| Audio | 200 ms at 64 kbps is 1.6 kB; 0.5 s chunks | same |
| Subtitles | about 2 kB; 2 s segment in 10 chunks; segments every 1 s | same |
| DVB identifiers | `urn:dvb:dash:lowlatency:scope:2019`, `urn:dvb:dash:lowlatency:critical:2019` | same |
| Frame order example | `I0 B1 B2 B3 P4 ...`, `I0 P4 B1 B2 B3 ...` | same; the draft shows two groups, r8 four |

**Not in the draft:** the formulas for PL (P2) and WCA (P10), and Tables 1 to 4 with the default values (P9). The issue in the clause "Service Configuration Parameters" leaves out one value of 9.X.6.3.3: with chunks shorter than 500 ms, the distance of the random access points is between 500 ms and 1 s.

**FFmpeg command.** The first command equals r8, apart from spaces and `CD[V]`, which is `CD[v]` in the draft. The other FFmpeg and livesim2 examples are not in r8. Several contradict its rules, see `defects.md`.

## 6. Other corrections in the draft

| Place | Before | After |
|---|---|---|
| FFmpeg list, four entries | `&lt;TargetLatency&gt;`, `&lt;UTCTime&gt;`, `&lt;SD[i]&gt;`, `&lt;CD[i]&gt;` printed literally | `<TargetLatency>` and so on |
| Key Parameter Trade-offs, five entries | `**` printed literally | bold |
| Note on FFmpeg 9.0 | "in lines 388–411", "(line 403)": line numbers of an old source file | "above"; removed |
| Issue on the Broadcast TV Profile | "r8 (clause 6.6.4.4) and r9 (clause 9.X.6.4.4)" | "r8 (clause 9.X.6.4.4) and r9". The clause number in r9 was not checked |
| Change history | | Entry 0.4 |
