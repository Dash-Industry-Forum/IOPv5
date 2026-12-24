# Part 4: questions for the Working Group

> **Status 2026-12-24 (editor's candidate 0.5):** the questions and contradictions on this page are resolved by the editor directions of 2026-12-24; see `docs/editor-candidate/part04-resolution-log.md` for each item, its resolution and the remaining open questions. This page is kept as the record of the analysis.


Nothing on this page is decided. The specification text contains none of the open r8 wording, except where a question says "restored". The numbers `LL...` are the lines in `requirements-r8.csv`.

Order of importance: P1, P2, P3, then the others.

## P1. Rules for `@availabilityTimeOffset` and `@availabilityTimeComplete`

LL077 to LL085, LL224 to LL226. **Not restored.** A visible issue in the chunked Adaptation Set clause marks the gap.

| r8, clause 9.X.4.5, item 5 | Draft |
|---|---|
| Every Representation is offered as low-latency chunked Representation. For this, the following two hold: | Nothing in the clause on the Low-Latency Chunked Adaptation Set |
| a) the AdaptationSet@availabilityTimeOffset should be present. If not present on Adaptation Set level, it shall be present for every Representation in the Adaptation Set as Representation@availabilityTimeOffset and in both cases, it shall be set as follows: greater than zero, / smaller than the maximum segment duration for this Representation, / such that the difference of the value of the @availabilityTimeOffset and the maximum segment duration for this Representation is smaller than the target latency. / the same for every Representation | Clause "Availability Window": "Services shall not define MPD attributes that affect the availability window on the Representation level." and "Let TotalAvailabilityTimeOffset be the sum of all @availabilityTimeOffset values that apply to the Adaptation Set, either via SegmentBase, SegmentTemplate, or BaseURL elements [MPEGDASH]." |
| b) the AdaptationSet@availabilityTimeComplete should be present and be set to 'FALSE'. If not present on Adaptation Set level, then Representation@availabilityTimeComplete shall be present for each Representation of the Adaptation Set and shall be set to 'FALSE' | Part 2, "Forbidden Techniques": "The @availabilityTimeComplete attribute shall not be used." Part 12 plans a check for this. |

Why it was not restored:

- The fallback on Representation level contradicts the clause "Availability Window" of Part 4.
- r8 writes the attributes on `AdaptationSet` and `Representation`. The draft names `SegmentBase`, `SegmentTemplate` and `BaseURL` as their places. So does Table 3 of r8 (`SegmentBase@availabilityTimeOffset`). DASH-IF-IOP issue 389 asks the same question for v4.3.
- r8 contradicts itself: item 5b says `FALSE`, Table 3 says "Set to TRUE".

Questions:

1. On which elements and levels are the two attributes allowed?
2. Do the four value rules of item 5a apply as they are?
3. Is `@availabilityTimeComplete` set to `false`, as item 5b says?
4. Does Part 2 get an exception for low-latency services? Without it, no chunked offering can follow both parts.
5. Issue #41 (#60 was closed as its duplicate) asks whether several offsets are added or the lowest level wins. The answer affects item 5a.

## P2. Computation of the presentation latency in the client

LL117 to LL124 and LL126 to LL128. **Not restored.** A visible issue in the client clause marks the gap.

| r8, clause 9.X.5 | Draft |
|---|---|
| 4. For DASH-IF low-latency clients shall compute the presentation latency within each Period based on a wall clock anchor WCA and a presentation time anchor PTA. WCA and PTA are determined as follows: | Nothing |
| a. If the ProducerReferenceTime element is present as defined in clause 9.X.4.2, then the / i. The information of a UTCTiming element contained in this ProducerReferenceTime shall be used for clock-synchronization. / ii. WCA is the value of the @wallClockTime in a format as specified by depending on the scheme of any UTCTiming element contained in this ProducerReferenceTime. / iii. PTA is the value of the @presentationTime contained in this ProducerReferenceTime minus the value of the @presentationTimeOffset of the corresponding Representation. Note that this value is 0 for the first element, which may be the only element. / iv. TS is the @timescale of the corresponding Representation. / v. If the @inband attribute is set to TRUE, then the client should parse the Segments to re-verify the difference of PTA/TS and WCA based on the information in a 'prft' box included in Segments. | Nothing |
| b. Else / i. WCA is the value of the PeriodStart, i.e., the sum of MPD@availailityStartTime and Period@start, / ii. PTA is the value of the @presentationTimeOffset | Clause "Legacy Setup", for a missing ProducerReferenceTime: "the Period Start time is assumed to be used as the wall-clock time and the value of @presentationTimeOffset is assumed as the corresponding presentation time." |
| c. Then the presentation latency PL of a presentation time PT presented at wall clock time WC in seconds is determined as PL = (WC – WCA) - (PT – PTA)/TS. | Nothing |
| 5a. The client when consuming in live mode, it should play the content within 500ms tolerance of the target latency taking into account the above computation for latency. However, the client should consider meeting the latency target also by taking into account knowledge of its own capabilities, the network conditions, and any relevant knowledge of past streaming performance. DASH-IF low latency clients should implement the Presentation time target and constraints in clause 10.20.4 of the DVB-DASH specification. | Nothing |

Why it was not restored: r8 gives two values for PTA. Item 4a.iii subtracts `@presentationTimeOffset`, so PTA is 0 at the start of the Period. Item 4b and the example use PTA = `@presentationTimeOffset`. The difference is not small. With the numbers of the example (`@timescale` 20, offset 1000, sample time 4740, 190.5 s after the anchor):

- PTA = 1000: 190.5 − (4740 − 1000)/20 = 3.5 s. This is the result in r8.
- PTA = 0: 190.5 − 4740/20 = −46.5 s. This is not possible.

Item 4a.iii would be right only if PT also had the offset subtracted. r8 does not say so. Item 5a depends on this computation.

Questions:

1. Is PTA the value of `@presentationTime`, without the subtraction? Then items 4a, 4b, the example and the clause "Legacy Setup" agree.
2. If yes, may items 4 and 5a be restored with this one correction?

## P3. `$Number$` "and" `$Time$` with SegmentTimeline

LL064. **Restored** with r8's words.

| r8, clause 9.X.4.3, item 3 | Draft before | Draft now |
|---|---|---|
| the SegmentTimeline element and the SegmentTemplate@media with $Number$ and $Time$ | SegmentTemplate@media with $Number$ and $Time$ | as r8 |

The word "and" would require both identifiers in one template. Other places in r8 say "or": clause 9.X.2, item 4 ("either $Number$ or $Time$") and Table 1 ("SegmentTimeline + $Number$, SegmentTimeline + $Time$"). Part 2 of the draft says "Either the $Time$ or $Number$ template variable shall be present".

Question: change "and" to "or"?

## P4. How much may the segment duration vary?

LL065. Not changed.

| r8, clause 9.X.4.3, item 4 | Draft |
|---|---|
| The segment duration shall not vary more than indicated in the MPD applying the rules defined in clause 4.11.3.7. | The segment duration shall not vary more than indicated in the MPD. |

The draft has no clause 4.11.3.7. Without it, the sentence has no measurable limit. Clause 9.X.6.4.2 of r8 uses ± 0.5 of `@duration`, and Part 2 mentions ± 50 % of the nominal duration.

Question: which clause contains the rule now? Should the sentence refer to Part 2, "Simple Addressing"?

## P5. Robustness and failover

LL052: not restored. LL149: restored, but its reference leads to no content.

| r8 | Draft |
|---|---|
| 9.X.4.2, item 8: Operational robustness is expected to be provided by the means documented in clause 4.4. | Nothing. The draft has no clause on robust operation. `rag/reports/migration-gap-v43-live.md` lists "Tools for Robust Operations" as not migrated. |
| 9.X.5, item 10: Clients should implement appropriate failover mechanisms to resume to the target latency. For more details, refer to clause 9.X.7. | Restored. But neither r8 nor the draft describes failover in the clause it refers to. |

r8 names clause 4.4 here and clause 4.8 in 9.X.6.2.5.

Question: which clause is meant, and will it be migrated?

## P6. Restored text that does not fit other parts

LL086 to LL088, LL134 and LL135. **Restored** in Part 4.

| Restored from r8 | Other parts of the draft |
|---|---|
| Any 'emsg' box shall be placed as follows: It may be placed in between any 'mdat' and 'moof' box or before the first 'moof' box | Part 10 draft, "DASH Events Overview": "The emsg boxes shall be placed at the very beginning of the Segment, i.e. prior to any media data". A text search found no such rule in the published Part 10 v5.0.0. |
| Clients shall parse the @availabilityTimeComplete, and if set to false, clients should request the next segment after the last HTTP chunk of the previous Segment is received. | Part 2, "Forbidden Techniques": "The @availabilityTimeComplete attribute shall not be used." |

Question: do Parts 2, 10 and 12 get an exception for low-latency services?

## P7. UTCTiming schemes

LL041. **Restored.**

| r8, clause 9.X.4.2, item 2 | Draft |
|---|---|
| At least one UTCTiming element description shall be present with the value be millisecond accurate and shall be restricted to one of the followings @schemeIdUri set to one of the following: http-xsdate, http-iso, http-ntp (all 2014) | General live clause: "The MPD should contain at least one UTCTiming element" with one of six schemes; `ntp`, `http-head` and `direct` are allowed too. |

This is a narrower rule for the low-latency profile, not a contradiction. But livesim2 Example 5 uses `utc_direct` and calls it "Required for proper low-latency synchronization". The FFmpeg examples use `https://time.akamai.com/?iso`; Table 2 of r8 uses `http://time.akamai.com/?iso&ms` with "ms precision".

Questions: does the restriction to three schemes still hold? If yes, the examples must change.

## P8. Examples that contradict the rules

These examples came into the draft later (commits 0c6b6eb and c8dd99c). They are not from r8. The editor has corrected them as a proposal (see `defects.md`, part B, for what was changed and how it was tested); the question below is whether the Working Group accepts the corrections.

| r8 | Draft example text |
|---|---|
| @availabilityTimeOffset: smaller than the maximum segment duration for this Representation | "The availability time offset (ato) should be set to approximately 2× the target latency". The examples use 7 s, 4 s and 10 s. The examples with `testpic_2s` have Segments of 2 s. |
| The Segment duration shall not exceed 50% of the value of the target latency (Low-Latency Segment Adaptation Set) | FFmpeg Example 6: audio without chunks, Segments of 2.0 s, target latency 3.5 s. This is 57 %. |

Question: may the editor correct the examples to follow the rules?

## P9. Informative text of r8 that the draft does not have

**Not restored.** The draft gives a short version of clauses 9.X.1, 9.X.2, 9.X.6 and 9.X.7. It says that tables and figures wait for a later step. It does not say that the other text was left out on purpose. The table at the end of this page shows each sentence.

Questions:

1. Should the full informative text of r8 come back, or is the short version wanted?
2. If the short version is wanted: which of these recommendations stay? Candidates are HTTPS for all requests (LL010), one Representation with more frequent random access points (LL171), and the rule that a client should not rely on nominal segment durations with `$Time$` (LL251). The last one matters more now, because `SegmentTimeline` is back.
3. Table 2 (default values) and the example MPD contain errors, see `defects.md`. Who corrects them?

## P10. Producer reference time: inband signalling and formula

LL178, LL180 and LL181. **Not restored.**

| r8, clause 9.X.6.2.3 | Draft |
|---|---|
| If the CMAF Switching Set contains ('prft') information and the flags is set to 0 or the flags 8 and 16 are set, then the value of the timestamp in the producer reference time expresses the encoding time | Nothing |
| If the CMAF Switching Set contains ('prft') information and flags 8 and 16 are set, then the value of the timestamp in the producer reference time expresses the capture time | Nothing |
| derive the wall-clock time WCA that corresponds to the PTO, namely WCA = WC + (PT – PTO) | Nothing |

- Flags 8 and 16 mean encoding time in one sentence and capture time in the other.
- The formula has the wrong sign and no timescale. WC belongs to PT. PTO is earlier, so its wall-clock time is WCA = WC − (PT − PTO)/TS. This also follows from the formula for PL with PL = 0.

Question: may the clause be restored with both corrections?

## P11. Two smaller differences

| r8 | Draft | Question |
|---|---|---|
| 9.X.4.4, item 3 (LL069): the @availabilityTimeComplete and the @availabilityTimeComplete for all Representations shall be absent | @availabilityTimeComplete and @availabilityTimeOffset for all Representations shall be absent | r8 names the same attribute twice. Is `@availabilityTimeOffset` the second one? The draft assumes it. |
| 9.X.1: Seek Start-up Delay (SSD): The time between a user action (service access or service join) and the time until the first media sample of the service is perceived by the user when seeking to a time shift buffer. | The time between a user action and the time until the first media sample of the service is perceived by the user when seeking to a position other than the live edge. | Which definition is wanted? The origin of the new wording is not known. |

## Sentences for P9

"–" means that the draft has no such sentence.

| Line | r8 clause | r8 | Draft |
|---|---|---|---|
| LL001 | 9.X.1 | In the remainder, primarily the Encoder-Display Latency (EDL) and the Live Edge Start-up Delay are considered, but for some use cases also the End-to-End Latency (EEL) may be relevant. | – |
| LL002 | 9.X.1 | The Low Latency DASH scenario is a variant of the Live Services recommended approach focused on ensuring that the Encoder-Display Latency of the DASH Media Presentation is comparable to the latency when distributing over terrestrial, cable or satellite broadcast. | – |
| LL003 | 9.X.1 | Latency in broadcast is not a unique universal value, as it is influenced by many factors such as the duration of the broadcast encoding pipeline, the latency of the transport channel which can slightly differ per type (satellite, cable, IPTV or, DTT...), or the artificial delays introduced by local content moderation regulations. | – |
| LL006 | 9.X.2 | when a Low Latency DASH Client does the calculation, it should do the same calculation but request the next segment when its first chunk becomes available on the origin, signaled by the @availabilityTimeOffset parameter from the DASH MPD. | – |
| LL007 | 9.X.2 | Every media segment can be added to the playback buffer in one or several steps, as the CDN is delivering the Live Edge Segment in HTTP chunked transfer encoding mode. | – |
| LL008 | 9.X.2 | The decryption and decoding processes are identical for both Client types, with the difference that their scope can be a full segment or a partial segment. | – |
| LL009 | 9.X.2 | When the request for a DASH MPD comes to the CDN, it can leverage an intermediate manifest manipulation service instead of requesting the manifest straight from the Origin Server. | – |
| LL010 | 9.X.2 | Ideally, all requests for all stream components (manifests and media segments) should be done in HTTPS on the DASH Client side, and forwarded in HTTPS to all downstream services (e.g., Manifest manipulation), in order to avoid protocol downgrade from an initial request in HTTPS to downstream requests in plain HTTP. | – |
| LL011 | 9.X.2 | In order to protect DRM services, all requests should be sent by the DASH Client to the CDN, possibly using a tokenization mechanism such as the one defined in the TAC specification [X1], so that no illegitimate request reaches the DRM License server during the playback session. | – |
| LL012 | 9.X.2 | When chunked MP4/CMAF is used in the Low Latency DASH scenario to enable such latency levels to be reached, the stream structure should be backward compatible with DASH players that rely on the reception of a full media segment before the playback of the stream can start. | – |
| LL013 | 9.X.2 | But HTTP chunked transfer encoding must at least be supported up from the ingest into the packager up to the CDN edge, whereas the last mile delivery is expected happen using HTTP chunked transfer encoding or HTTP in regular mode. | – |
| LL014 | 9.X.2 | By no means, the client should assume that this 1-to-1 mapping is preserved to the client. | – |
| LL015 | 9.X.2 | HTTP Chunked Transfer Encoding, of partially available Segments is used such that clients can access the Segments before they are completed. | – |
| LL016 | 9.X.2 | Generally, Inband event messages may be present, but clients are only expected to recover those at the start of Segments, not at arbitrary chunks. | – |
| LL017 | 9.X.2 | DASH packagers however may receive notifications from the encoder at chunk boundaries or completely asynchronously using timed metadata tracks. | – |
| LL018 | 9.X.2 | A certain amount of playback control of DASH client on the media pipeline may be available and should be used for robustness of DASH clients, for example the playback may be accelerated or decelerated for some period of time or may do a seek into Segments. | – |
| LL019 | 9.X.2 | The system is designed to be workable with the standard HTTP/1.1, but also should be applicable to HTTP extensions and other protocols for improved low-latency operation. | – |
| LL020 | 9.X.2 | This specification recommends the use of HTTP Chunked Transfer Encoding for reduced latency which is a mandatory client part of HTTP/1.1. | – |
| LL021 | 9.X.2 | This specification may benefit from improved network protocols, such as HTTP/2 or HTTP/3, but does not require any of those. | – |
| LL022 | 9.X.2 | This specification relies on existing MPD compactness based on segment templates using the same approach as for regular DASH live services, i.e., no changes on MPD processing and generation are required. | – |
| LL023 | 9.X.2 | This knowledge can be used by the DASH client to request the proper Segment at startup and at the right time (i.e., when it becomes available) and also maintain consistent end-to- end latency. | – |
| LL024 | 9.X.2 | In addition, fast joining may be supported by the combination of knowledge on segment availability and accelerated decoding. | – |
| LL152 | 9.X.6.2.1 | Despite such contribution encoders and links are not a matter of this document, the following is recommended for contribution encoders and links: | – |
| LL153 | 9.X.6.2.1 | They should avoid adding unnecessary latency | – |
| LL154 | 9.X.6.2.1 | Ad insertion markers and other messages requiring changes in the encoding configuration should be provided in advance to the actual change. | – |
| LL155 | 9.X.6.2.1 | The encoding should avoid providing virtual segmentation, this should be the duty of the ABR encoder. | – |
| LL156 | 9.X.6.2.1 | If provided and important, this virtual segmentation should be consistent in terms of segment durations. | – |
| LL157 | 9.X.6.2.1 | Regular encoding patterns such as IDR frames should be signaled and be consistent. | – |
| LL158 | 9.X.6.2.1 | An example for an encoder CMAF stream can be found in the DASH-IF Ingest Protocol specification interface 1 [X]. | – |
| LL159 | 9.X.6.2.1 | For the ABR encoder generating CMAF chunks and CMAF fragments, the following is recommended: | – |
| LL160 | 9.X.6.2.1 | The ABR encoder should be aware of the MP4/CMAF logic for chunk generation. | – |
| LL161 | 9.X.6.2.1 | If there is a desire for running specific latencies and configuration, an ABR encoder for low latency streaming should permit to configure the following parameters: | – |
| LL162 | 9.X.6.2.1 | Note that this duration may be chosen from a set of selected parameters and may depend on, for example the frame rate of content. | – |
| LL163 | 9.X.6.2.1 | Note that this duration may be chosen from a set of selected parameters and may depend on for example the frame rate of content. | – |
| LL164 | 9.X.6.2.1 | For each media segment in each Representation the MPD start time of the segment should approximately be EPT - PTO. | – |
| LL165 | 9.X.6.2.1 | The ABR encoder should be able to produce CMAF Tracks within a Switching Set for which chunks start | – |
| LL166 | 9.X.6.2.2 | One reason for using chunks instead of shorter Segments is that Segments must start with an SAP type 1 or 2, i.e., for video a closed GOP. | – |
| LL168 | 9.X.6.2.2 | A content author should carefully offer content such that the client can meet the desired parameters provided in the service description. | – |
| LL171 | 9.X.6.2.2 | Furthermore, it is recommended to generate at least one Representation for which more frequent Random Access points are added, for example for each chunk or every second at least. | – |
| LL172 | 9.X.6.2.2 | Such Representations, if properly announced, may be used by clients for multiple purposes: | – |
| LL185 | 9.X.6.2.7 | This is defined as an abstract set of APIs that can be used by the application, regardless on how the application received this information. | – |
| LL186 | 9.X.6.2.7 | The usage of the service description information may be left to client implementations, but it may also be the case that application standards formulate stronger requirements on the client in order to fulfil such service parameters. | – |
| LL187 | 9.X.6.2.7 | Service Descriptions can also be scoped for specific clients, for example those implementing specific rules, or clients in specific environments. | – |
| LL188 | 9.X.6.2.7 | The information may origin from the service provider and may be delivered by application defined signaling, may be generated in the application or may be delivered by the MPD as defined in Annex K.4 of ISO/IEC 23009-1. | – |
| LL189 | 9.X.6.2.7 | In the context of LL-DASH applications, it is recommended that the MPD or the controlling application contains at least the following information with respect to latency targets for the client: | – |
| LL190 | 9.X.6.2.7 | This information is strongly recommended. | – |
| LL191 | 9.X.6.2.7 | If this applies for the service, then this information should be added | – |
| LL192 | 9.X.6.2.7 | The latency should refer to a producer reference time in the MPD. | – |
| LL193 | 9.X.6.2.7 | With respect to permitting DASH clients to do accelerated or decelerated playback, the PlaybackSpeed element may be present to provide a permission on the boundaries for this service. | – |
| LL208 | 9.X.6.3, 9.X.6.3.1 | This clause provides an informative overview on how service configuration parameters may be defined for an encoding and packaging workflow. | – |
| LL209 | 9.X.6.3, Table 1 | This can be used for determining the minimum update period. | – |
| LL210 | 9.X.6.3, Table 1 | Indicates that the prft must be present in the media stream and that the ntp_time provides | – |
| LL211 | 9.X.6.3, Table 1 | Then, if the MP4/CMAF Track is continuously delivered at this bitrate, starting at any Fragment Boundary a client can be assured of having enough data for continuous playout providing playout begins after RBD[i] \* RBW[i] bits have been received (i.e. at time RBI[i] after the first bit is received). | – |
| LL216 | 9.X.6.3, Table 3 | MPD@minBufferTime Mandatory Set to RDB | – |
| LL218 | 9.X.6.3, Table 3 | Period@start mandatory | – |
| LL221 | 9.X.6.3, Table 3 | Representation@bandwidth Mandatory Set to RBW[i] | – |
| LL222 | 9.X.6.3, Table 3 | Representation@qualityRanking recommended | – |
| LL223 | 9.X.6.3, Table 3 | LeapSecondInformation Recommended | – |
| LL227 | 9.X.6.3, Table 3 | this field is mandatory for a continuous live service in order to indicate that the MPD may change on the server. | – |
| LL228 | 9.X.6.3, Table 3 | This value needs to be set low enough such that with the CLT you can announce MPD updates fast enough. | – |
| LL230 | 9.X.6.3, 9.X.6.3.7 | @dImin and @dImax may be absent, if unknown. | – |
| LL231 | 9.X.6.3, 9.X.6.3.7 | As the @marker flag is set to true, a DASH client may apply algorithm documented in clause A.12.3 of ISO/IEC 23009-1 [X2] to find the Resynchronization Point. | – |
| LL233 | 9.X.6.4.1 | The DASH packager communicates with the origin such that it can transfer Segments into the CDN as follows: | – |
| LL234 | 9.X.6.4.1 | The Segment can be delivered in a progressive manner or chunked manner whereby the packager controls the chunk size. | – |
| LL235 | 9.X.6.4.1 | An example is HTTP Transfer Encoding, but also other ingest protocols may fulfil this property. | – |
| LL237 | 9.X.6.4.2 | Note that this configuration should not be an assumption by the client implementation. | – |
| LL238 | 9.X.6.4.2 | Then the initial MPD parameters may be generated as shown in Table 3. | – |
| LL239 | 9.X.6.4.2 | If a prft if present, the media time and the corresponding wall-clock time are stored in the packager such that at a new period, this information can be added to the manifest | – |
| LL240 | 9.X.6.4.2 | The MPD start time of the new segment must be in the range of EPT - PTO - 0.5\*DUR and EPT - PTO + 0.5\*DUR with DUR the value of @duration. | – |
| LL241 | 9.X.6.4.2 | The emsg may be kept in the chunk if it is targeted for the client. | – |
| LL242 | 9.X.6.4.2 | However, when an encoder fails for one or more specific Representations to generate the next chunk, then the DASH content generator may apply appropriate means as documented in clause X.X. | – |
| LL243 | 9.X.6.4.3 | the DASH client can either use MPD updates following @minimumUpdatePeriod or may rely on MPD validity expirations sent inband. | – |
| LL244 | 9.X.6.4.3 | Note that this configuration should not be an assumption by the client implementation. | – |
| LL245 | 9.X.6.4.3 | Then the initial MPD parameters may be generated as shown in Table 3. | – |
| LL246 | 9.X.6.4.3 | If a prft if present, the media time and the corresponding wall-clock time are stored in the packager such that at a new period, this information can be added to the manifest | – |
| LL247 | 9.X.6.4.3 | The emsg may be kept in the chunk if it is targeted for the client. | – |
| LL248 | 9.X.6.4.3 | However, when an encoder fails for one or more specific Representations to generate the next chunk, then the DASH content generator may apply appropriate means as documented in clause X.X. | – |
| LL249 | 9.X.6.4.3 | The @d attribute shall represent the accurate presentation duration of the Segment except for the following case: | – |
| LL250 | 9.X.6.4.3 | This means that for such a Segment, the @d attribute may be updated with a new version of the MPD, or a new S element may be added to reflect a different duration of the Segment than the nominal one. | – |
| LL251 | 9.X.6.4.3 | A DASH Client should not rely on nominal segment durations for the derivation of Segment addresses in the case the $Time$ identifier is present, but instead the duration of the Segment may be derived by parsing the Segment and determining the value or by updating the MPD after the non-adjusted segment availability time. | – |
| LL255 | 9.X.7.1.1 | The client, if requested to act as low-latency client, is preferably configured with the Low-Latency Service Parameters as follows and in the following priority | If requested to act as a low-latency client, the client is preferably configured with the Low-Latency Service Parameters, using parameters from different sources of information in priority order (MPD Service Description first, then other MPD information such as the legacy service offering, then the client’s own logic). |
| LL257 | 9.X.7.1.2 | If the HTTP chunk/frame structure is not visible (e.g., in a browser-based client using the Fetch API) or the chunks or frames are very short, data throughput might be measured over the course of individual CMAF chunks (by incrementally parsing the data). | – |
| LL258 | 9.X.7.1.2 | Another approach could involve probing occasionally to determine if additional capacity is available. | – |
