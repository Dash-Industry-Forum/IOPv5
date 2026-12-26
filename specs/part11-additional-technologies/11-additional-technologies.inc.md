<!--
  Part 11: Additional Functionalities.
  Revision 0.3 (editor's candidate, 2026-12-25; Campaign 12 editor decisions). Sources: DASH-IF IOP v4.3 clauses
  3.2.9, 3.2.14, 3.9.5.2, 4.10 and 6.2.6 (trick modes, thumbnail tiles); published
  IOP v5 Part 10 (timed metadata tracks); ETSI TS 103 998 V1.1.1 (Content Steering);
  CTA-5004 (CMCD); the MPD schemas and examples of MPEGGroup/DASHSchema (element
  names only); the DASH-IF-IOP feature drafts specs/mpd-patch, specs/cmcd,
  specs/content-steering and specs/varsub at f5b3b22. Resolutions:
  docs/editor-candidate/part11-resolution-log.md (D-P11-01 to D-P11-14).
-->

# Scope # {#scope}

This document specifies DASH-IF IOP v5 Part 11: <b>Additional Functionalities</b>.
It collects DASH-IF interoperability functionalities that are not core DASH and
CMAF mapping (Part 2), service types (Parts 3 and 4), media profiles (Parts 7 to
9), content protection (Part 6), ad insertion (Part 5) or events and timed
metadata (Part 10).

This part specifies:

- <b>trick modes</b>: the signalling of trick-mode Adaptation Sets and the
    corresponding client behaviour, for on-demand and live services
    ([[#trick-mode]]);
- <b>thumbnail tracks</b>: Adaptation Sets of image tiles for seek preview and
    scrub-bar navigation ([[#thumbnail-tracks]]).

For the following functionalities, this part states where they are specified and
how they relate to IOP v5. The authoritative specifications are referenced, not
restated:

- metadata tracks, which Part 10 specifies ([[#specific-metadata-tracks]]);
- MPD Patch, Common Media Client Data (CMCD), Content Steering, URL query and
    header parameters (including variable substitution and token mechanisms),
    MPD anchors (temporal fragments), and the restart of a presentation
    ([[#by-reference]]);
- the documentation that DASH-IF expects for an additional technology
    ([[#registration-process]]).

Part 2 is the common technical reference for timing, Segment addressing and
content annotation; this part states only the constraints that are specific to
the functionalities above.

# References # {#doc-references}

The following referenced documents are necessary for the application of this
part:

- ISO/IEC 23009-1 [[!MPEGDASH]].
- ISO/IEC 23000-19 [[!MPEGCMAF]].
- DASH-IF IOP v5 Part 2, *Core Principles and CMAF Mapping*.
- DASH-IF IOP v5 Part 4, *Live and Low-Latency Services*, for trick modes in live
    services.
- ETSI TS 103 998 [[!DASHIF-STEERING]], for Content Steering.
- CTA-5004 [[!CTA5004]], for Common Media Client Data.

The following documents are informative: DASH-IF IOP v4.3 [[DASHIF-IOP43]], from
which the trick-mode and thumbnail clauses are derived; DASH-IF IOP v5 Part 10,
*Events and Timed Metadata*; DASH-IF IOP v5 Part 12, *Conformance and Reference
Tools*; the JPEG [[JPEG]] and PNG [[PNG]] image formats; and the DASH-IF feature
drafts for MPD Patch, CMCD, Content Steering and variable substitution
[[DASHIF-IOP-FEATURES]].

# Terms and Definitions # {#terms}

Terms and definitions are inherited from ISO/IEC 23009-1, ISO/IEC 23000-19, and
Part 2. In addition:

: <dfn export>Trick-Mode Adaptation Set</dfn>
:: An Adaptation Set that contains only Representations intended for trick modes
    (fast forward, fast rewind, seek), annotated as specified in
    [[#trick-mode-adaptation-sets]].
: <dfn export>Main Adaptation Set</dfn>
:: An Adaptation Set for regular playout to which a Trick-Mode Adaptation Set
    belongs.
: <dfn export>Thumbnail Tile</dfn>
:: One image that combines a rectangular grid of temporally equidistant
    thumbnails; one Segment of a Thumbnail Tile Adaptation Set.
: <dfn export>Thumbnail Tile Adaptation Set</dfn>
:: An Adaptation Set with `@contentType` `image` whose Segments are Thumbnail
    Tiles, whose Representations are annotated as specified in
    [[#thumbnail-tile-signalling]].

# Additional Technologies # {#additional-technologies}

## General ## {#additional-technologies-general}

The following table lists the functionalities of this part, where they are
specified, and what this part adds. A more detailed statement of the boundaries
with Parts 3, 4 and 10 is kept with the editor's candidate.

<table class="data">
  <caption>Additional functionalities and their specifications.</caption>
  <thead><tr><th>Functionality<th>Specified in<th>This part
  <tbody>
    <tr><td>Trick modes<td>This part (from IOP v4.3 3.2.9 and 4.10)<td>Signalling and client behaviour, on-demand and live ([[#trick-mode]])
    <tr><td>Thumbnail tiles<td>This part (from IOP v4.3 6.2.6); timing and addressing of Part 2<td>Signalling, timing and layout ([[#thumbnail-tracks]])
    <tr><td>Timed metadata tracks<td>Part 10<td>No additional rule ([[#specific-metadata-tracks]])
    <tr><td>MPD Patch<td>ISO/IEC 23009-1; MPD updates in Part 4<td>Not profiled in this edition ([[#mpd-patch]])
    <tr><td>Common Media Client Data<td>CTA-5004<td>Reference ([[#cmcd]])
    <tr><td>Content Steering<td>ETSI TS 103 998<td>Reference ([[#content-steering]])
    <tr><td>URL query and header parameters, variable substitution, tokens<td>ISO/IEC 23009-1 (flexible insertion of URL parameters)<td>Reference ([[#url-parameters]])
    <tr><td>MPD anchors (temporal fragments)<td>ISO/IEC 23009-1<td>Reference; open question ([[#mpd-anchors]])
    <tr><td>Restart of a live presentation<td>Part 4 (MPD update constraints, robust operation)<td>No additional rule ([[#restart]])
</table>

## Trick Mode ## {#trick-mode}

### General ### {#trick-mode-general}

*This subclause is informative.*

Trick modes are used by DASH clients to support fast forward, seek, rewind and
other operations in which the media, especially video, is presented at a speed
other than the normal playout speed. Representations that are targeted at trick
modes, for example with a reduced frame rate or with intra-coded pictures only,
are typically not suitable for regular playout. This clause specifies how such
Representations are offered and signalled, and how clients treat them, for
on-demand services (Part 3) and for live services (Part 4).

The attributes `@maxPlayoutRate`, `@codingDependency`, `@maximumSAPPeriod` and
`@scanType` of ISO/IEC 23009-1 [[!MPEGDASH]] are used with their ISO/IEC 23009-1
semantics; this clause adds rules only for `@maxPlayoutRate` and
`@codingDependency`. Trick modes that use the Subsegment Index Box (`ssix`) or
<b>SubRepresentation</b> elements to select subsets of a Representation are not
specified in this edition.

### Trick-Mode Adaptation Sets ### {#trick-mode-adaptation-sets}

To support playout at a speed other than the normal playout speed, the content author <span class=modal-keyword>should</span> add Representations at lower frame rates, so that faster playout is possible with the same decoding and rendering capabilities.

If the content author signals that Representations are suitable only for trick modes and not for regular playout, the following applies:

- The Representations <span class=modal-keyword>should</span> be offered in one or more Adaptation Sets that contain only such Representations ([=Trick-Mode Adaptation Sets=]).
- Each Trick-Mode Adaptation Set <span class=modal-keyword>should</span> be annotated with an <b>EssentialProperty</b> or a <b>SupplementalProperty</b> descriptor with `@schemeIdUri` set to `http://dashif.org/guidelines/trickmode`.
- The `@value` of a descriptor with this scheme <span class=modal-keyword>shall</span> be the `@id` of the [=Main Adaptation Set=] to which the trick-mode Representations belong, or a white-space separated list of the `@id` values of several Main Adaptation Sets, with which the Trick-Mode Adaptation Set is then associated.
- The trick-mode Representations <span class=modal-keyword>shall</span> be time-aligned with the Representations of the Main Adaptation Set.
- Each trick-mode Representation <span class=modal-keyword>should</span> signal `@maxPlayoutRate`, the accelerated playout rate that its codec profile and level enable.
- If every sample of a trick-mode Representation is a stream access point of type 1, that is, the Representation has no coding dependency, `@codingDependency` <span class=modal-keyword>should</span> be set to `false`.
- If several Trick-Mode Adaptation Sets belong to the same Main Adaptation Set, their signalling <span class=modal-keyword>should</span> differentiate them, for example by a low spatial resolution (as for thumbnails), by `@codingDependency` set to `false` or a lower frame rate (for fast forward and rewind), by longer Segment durations (fewer requests) or by different `@maxPlayoutRate` values.
- The `@bandwidth` of a trick-mode Representation <span class=modal-keyword>should</span> be set with care, since clients download its Segments faster than in real time.

Note: Because `AdaptationSet@id` is unique only within a Period [[!MPEGDASH]], the
`@value` refers to Adaptation Sets of the same Period, and the Main Adaptation Sets
need an `@id`. A Main Adaptation Set is an Adaptation Set for regular playout; a
Trick-Mode Adaptation Set does not refer to another Trick-Mode Adaptation Set.

Note: A client that does not recognize the scheme ignores an Adaptation Set annotated
with the <b>EssentialProperty</b> descriptor, as for any unknown essential descriptor
[[!MPEGDASH]]; with the <b>SupplementalProperty</b> descriptor, such a client can
select the Trick-Mode Adaptation Set for regular playout. The
<b>SupplementalProperty</b> form is therefore suited to trick-mode Representations
that can also be played at normal speed.

### Client Behaviour ### {#trick-mode-client}

A client <span class=modal-keyword>shall not</span> select any Representation of an Adaptation Set that is annotated with an <b>EssentialProperty</b> descriptor with `@schemeIdUri` `http://dashif.org/guidelines/trickmode` for regular playout.

Note: In particular, such an Adaptation Set is excluded from the initial selection
of an Adaptation Set (IOP v4.3 3.9.5.2 [[DASHIF-IOP43]]). A client uses the
`@value` of the descriptor to find the Trick-Mode Adaptation Sets of the Main
Adaptation Set that it plays, and `@maxPlayoutRate`, `@codingDependency`, the
frame rate, the spatial resolution and the Segment duration to choose among them.

### Trick Modes in Live Services ### {#trick-mode-live}

A content author can offer a trick-mode version, primarily of the video Adaptation
Set, together with a live service, to support fast forward and rewind in the time
shift buffer ([Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#time-shift-buffer)).
Typically, a reduced frame rate or an intra-coded-only Representation is offered.

Trick-Mode Adaptation Sets of live services <span class=modal-keyword>should</span> be annotated as specified in [[#trick-mode-adaptation-sets]].

A trick-mode Representation of a live service <span class=modal-keyword>should</span> use the same Segment duration as the Representations of the Main Adaptation Set, or a Segment duration that is an integer multiple of theirs.

The Segment duration is a balance between the number of requests in fast forward
or fast rewind and the availability of trick-mode Segments at the live edge: a
longer Segment becomes available only when it is complete, so that trick modes can
be unavailable close to the live edge. The content author decides on one or more of
the following offerings:

- one Trick-Mode Adaptation Set with one Segment for every Segment of the Main
    Adaptation Set; this can result in a large number of HTTP requests in fast
    forward or fast rewind;
- one Trick-Mode Adaptation Set whose Segments each aggregate the trick-mode
    samples of several Segments of the Main Adaptation Set; trick-mode samples
    are then possibly not available at the live edge;
- several Trick-Mode Adaptation Sets with different Segment durations
    (see below);
- Trick-Mode Adaptation Sets with one Segment per Period and indexed addressing,
    with Period connectivity for both the Main and the Trick-Mode Adaptation Sets
    ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#period-connectivity));
    trick modes are then available only in the Periods before the live Period;
- combinations of these offerings.

If several Trick-Mode Adaptation Sets with different Segment durations are offered, the time shift buffer of those with short Segment durations <span class=modal-keyword>should</span> be kept small, and only those with longer Segment durations <span class=modal-keyword>should</span> be kept for the full time shift buffer.

Note: The time shift buffer depth of an Adaptation Set is signalled as specified in
[Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#availability-window);
it is the same for all Representations of one Adaptation Set.

The content author <span class=modal-keyword>should</span> offer such Trick-Mode Adaptation Sets so that a client can switch from those with longer Segment durations to those with shorter Segment durations.

A client that accesses a Trick-Mode Adaptation Set of a live service <span class=modal-keyword>should</span> minimize the number of requests to the network, for example by fetching the Segments with the longer Segment duration.

### Trick Modes after Conversion to On-Demand ### {#trick-mode-live-to-vod}

If a live service is converted to an on-demand service ([Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-to-vod)), trick-mode Representations that are repackaged for the on-demand service <span class=modal-keyword>should</span> be offered with one Segment per Period and indexed addressing ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#indexed-addressing)).

A trick-mode Representation whose live Segments are reused for the on-demand service
keeps the template addressing of the live service, as Part 4 requires
([Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-to-vod-offering));
the recommendation above does not apply to it.

Note: Part 2 permits different addressing modes in different Adaptation Sets of a
Period, but requires the same addressing mode for Period-connected Representations
in every Period
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#segment-information-general)).

### Examples ### {#trick-mode-examples}

*This subclause is informative.*

The example MPDs `examples/valid-trick-mode-ondemand.mpd` (on-demand service with
indexed addressing) and `examples/valid-trick-mode-live.mpd` (live service whose
trick-mode Segments aggregate four Segments of the Main Adaptation Set) illustrate
this clause. The Trick-Mode Adaptation Set of the on-demand example is:

<div class="example">
<xmp highlight="xml">
<AdaptationSet id="3" contentType="video" mimeType="video/mp4" segmentAlignment="true"
    subsegmentAlignment="true" subsegmentStartsWithSAP="1" startWithSAP="1">
  <EssentialProperty schemeIdUri="http://dashif.org/guidelines/trickmode" value="1"/>
  <Representation id="v-trick" bandwidth="500000" codecs="avc1.4d401f" width="1280"
      height="720" frameRate="1" maxPlayoutRate="24" codingDependency="false">
    <BaseURL>video-trick.mp4</BaseURL>
    <SegmentBase timescale="90000" indexRange="900-1499">
      <Initialization range="0-899"/>
    </SegmentBase>
  </Representation>
</AdaptationSet>
</xmp>
</div>

## Thumbnail Tracks ## {#thumbnail-tracks}

### General ### {#thumbnail-general}

*This subclause is informative.*

Seek preview and thumbnail navigation let a client show thumbnails, for example on
a scrub bar. They can be implemented with a separate video Adaptation Set and the
trick-mode features of [[#trick-mode]], but this is relatively complex in a client
and needs a second video decoder. In a simpler approach, the thumbnails are offered
as a sequence of image tiles, each with several thumbnails: a tile is a
rectangular grid of temporally equidistant thumbnails combined into one JPEG or PNG
image. From the point of view of the MPD timing, a tile is similar to a video
Segment, but typically much longer. A client downloads the images and assigns the
thumbnails to the Media Presentation timeline, for example with the image
processing of a web browser.

Thumbnail Tile Adaptation Sets are an exception to the use of CMAF
([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#cmaf-exceptions)):
their Segments are image files and not CMAF Segments. The timing and addressing
rules of Part 2 apply to them as far as they apply to Segments without media
samples; this clause specifies the remaining constraints.

### Thumbnail Tile Adaptation Sets ### {#thumbnail-tile-signalling}

Thumbnails <span class=modal-keyword>may</span> be offered in an Adaptation Set with `@contentType` set to `image` whose Segments are Thumbnail Tiles.

Different spatial resolutions of the thumbnails <span class=modal-keyword>may</span> be offered as different Representations of one [=Thumbnail Tile Adaptation Set=].

Each Representation of a Thumbnail Tile Adaptation Set <span class=modal-keyword>shall</span> carry an <b>EssentialProperty</b> descriptor with `@schemeIdUri` set to `http://dashif.org/guidelines/thumbnail_tile`.

The `@value` of this descriptor <span class=modal-keyword>shall</span> give the number of tiles horizontally and vertically as two positive integers separated by the character `x` (for example `10x1`); the two values are called *htiles* and *vtiles*.

Each Thumbnail Tile <span class=modal-keyword>shall</span> be one JPEG [[JPEG]] or PNG [[PNG]] image, and the `@mimeType` of the Adaptation Set or of its Representations <span class=modal-keyword>shall</span> be `image/jpeg` or `image/png` accordingly.

The Thumbnail Tiles <span class=modal-keyword>shall</span> be addressed with a <b>SegmentTemplate</b> that uses the `$Number$` template variable and `@duration`, that is simple addressing with `$Number$` ([Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#simple-addressing)); a <b>SegmentTimeline</b> and the `$Time$` template variable <span class=modal-keyword>shall not</span> be used.

A Thumbnail Tile Adaptation Set has no Initialization Segment; <code><b>SegmentTemplate</b>@initialization</code> and the <b>Initialization</b> element <span class=modal-keyword>shall not</span> be present in a Thumbnail Tile Adaptation Set.

The attributes of each Representation of a Thumbnail Tile Adaptation Set have the following meaning:

- `@duration`, in the timescale of `@timescale` (or in seconds if `@timescale` is
    absent), is the duration of one tile on the MPD timeline; it is called
    *tduration*;
- `@width` and `@height` <span class=modal-keyword>shall</span> be present and give the spatial resolution of the complete tile;
- `@bandwidth` <span class=modal-keyword>shall</span> be the largest tile size in bits divided by *tduration* in seconds.

Note: The descriptor is placed on the Representations, as in the example of IOP v4.3,
because the tile grid can differ between Representations and because the DASH-IF
Conformance Software and other validators check the descriptor on the
Representation.

Note: The largest width and height of a JPEG image is 65535 pixels [[JPEG]].

Note: Some clients also recognize the scheme `http://dashif.org/thumbnail_tile`,
which is not specified by DASH-IF; content uses
`http://dashif.org/guidelines/thumbnail_tile`.

Note: In on-demand content that signals the DASH-IF On-Demand Profile, a Thumbnail Tile
Adaptation Set keeps the addressing specified here; Part 3 excludes it from the indexed
addressing constraints of that profile
([Part 3](https://dashif.org/Guidelines/iop-v5/part03-on-demand.html#ondemand-thumbnails)).
This part sets no requirement on the profile signalling of a Thumbnail Tile Adaptation Set: the
use of a <b>SegmentTemplate</b> does not require it to signal
`urn:mpeg:dash:profile:isoff-live:2011` or another profile identifier, and DASH-IF defines no
profile identifier for Thumbnail Tile Adaptation Sets; how the profiles of
<code><b>MPD</b>@profiles</code> apply to an Adaptation Set of image files is pending ISO
verification (V-50, see Part 3).
Thumbnail Tiles are image files, not CMAF tracks: the constraints of
[Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#cmaf-exceptions) and of
Parts 7 to 9 on CMAF media tracks do not apply to them.

### Tile and Thumbnail Timing ### {#thumbnail-timing}

The time span of each Thumbnail Tile on the MPD timeline <span class=modal-keyword>shall</span> be that of the Media Segment with the same number under simple addressing as specified in [Part 2](https://dashif.org/Guidelines/iop-v5/part02-core-cmaf.html#simple-addressing): the tile numbered <code><b>SegmentTemplate</b>@startNumber</code> starts at the Period start plus `@eptDelta` (if present), and each following tile starts *tduration* later.

Each tile contains *ttiles* = *htiles* × *vtiles* thumbnails, each of the duration *thduration* = *tduration* / *ttiles*.

The thumbnails of a tile <span class=modal-keyword>shall</span> be ordered from left to right, row by row, starting with the top row.

With *thnumber* the number of a thumbnail within its tile, starting with 1, the
thumbnail *thnumber* of a tile that starts at the time *T* covers the time span from
*T* + (*thnumber* − 1) × *thduration* to *T* + *thnumber* × *thduration*. Each
thumbnail has the width `@width` / *htiles* and the height `@height` / *vtiles*,
and the number of thumbnails of a Period is the Period duration divided by
*thduration*, rounded up.

The last tile of a Period <span class=modal-keyword>may</span> contain thumbnails for times after the end of the Period; the content provider <span class=modal-keyword>may</span> fill such thumbnails with any padding pixels, for example black thumbnails.

Note: IOP v4.3 (clause 6.2.6) gives the presentation time of a tile as
(*tnumber* − 1) × *tduration* − *pto*, with *pto* the
`@presentationTimeOffset`. This expression does not take
`@startNumber` into account and subtracts the presentation time offset where
ISO/IEC 23009-1 adds it to the Period-relative time; it agrees with the rule above
when `@startNumber` is 1 and `@presentationTimeOffset` is 0. The rule above, which
is the common addressing rule of Part 2, applies. A Thumbnail Tile Adaptation Set
does not need `@presentationTimeOffset`, since tiles carry no media timeline.

### Client Behaviour ### {#thumbnail-client}

*This subclause is informative.*

A client that does not support Thumbnail Tiles ignores a Thumbnail Tile Adaptation
Set, since it does not recognize the essential descriptor [[!MPEGDASH]]. A client
that presents thumbnails derives the tile and the position of the thumbnail for a
time on the MPD timeline from [[#thumbnail-timing]], requests the tile with the
Segment URL of Part 2, and crops the thumbnail from the image.

### Example ### {#thumbnail-example}

*This subclause is informative.*

The example MPD `examples/valid-thumbnails.mpd` contains the following Thumbnail
Tile Adaptation Set:

<div class="example">
<xmp highlight="xml">
<AdaptationSet id="3" contentType="image" mimeType="image/jpeg">
  <SegmentTemplate media="$RepresentationID$/tile$Number$.jpg" duration="125"
      startNumber="1"/>
  <Representation id="thumbnails" bandwidth="10000" width="6400" height="180">
    <EssentialProperty schemeIdUri="http://dashif.org/guidelines/thumbnail_tile"
        value="25x1"/>
  </Representation>
</AdaptationSet>
</xmp>
</div>

Here *htiles* is 25 and *vtiles* is 1, so that *ttiles* is 25. *tduration* is 125
seconds (no `@timescale`), and *thduration* is 5 seconds. For a Period duration of
899 seconds, the Period has 180 thumbnails in 8 tiles. Each thumbnail is 256 pixels
wide (6400 / 25) and 180 pixels high (180 / 1). The largest tile is
125 seconds × 10 kbit/s = 1.25 Mbit.

Note: The corresponding example of IOP v4.3 (clause 6.2.6) gives the thumbnail size
as 256 vertical and 180 horizontal; the width and the height are interchanged there.

## Specific Metadata Tracks ## {#specific-metadata-tracks}

*This subclause is informative.*

Timed metadata tracks, that is ISO BMFF metadata tracks carried in Representations,
including their MPD signalling, timing, dispatch to the application and the event
message track, are specified in
[Part 10](https://dashif.org/Guidelines/iop-v5/part10-events.html#timed-metadata).
Part 10 also specifies MPD events and inband events. This part adds no rule for
metadata tracks: a metadata track that carries a specific scheme follows Part 10,
and its scheme is documented by its owner as described in [[#registration-process]].

Thumbnail Tiles ([[#thumbnail-tracks]]) are image Segments for presentation by the
client, not timed metadata. Metadata that applies to the whole Media Presentation
or to a Period, such as program information, is carried in the MPD and is not a
metadata track.

Note: A timed metadata Adaptation Set of Part 10 has `@contentType` set to
`application`. This is an approved technical correction of Part 10 (editor decision
Q3). The published Part 10 5.0.0 (clause 9, MPD signalling, and its examples) says
`meta`, and it keeps saying `meta` until the corrected edition of Part 10 is
published. The MPD schemas of ISO/IEC 23009-1, 2022 and 2026 editions
(MPEGGroup/DASHSchema), do not allow `meta`; this is schema evidence only, and whether
the clause of ISO/IEC 23009-1 on the values of `@contentType` excludes `meta` is pending
verification (V-35). The rule belongs to Part 10; this part does not restate it.
Until the correction is published, the Part 12 check of the value is experimental,
so that content that follows the published Part 10 5.0.0 does not fail it.

## Functionalities Specified by Reference ## {#by-reference}

### General ### {#by-reference-general}

*This subclause is informative, except where a requirement is stated.*

The functionalities of this clause are specified by ISO/IEC 23009-1 or by other
published specifications. IOP v5 refers to those specifications and does not
restate their requirements; it adds a constraint only where interoperability needs
one. Several of the MPD elements concerned (<b>ContentSteering</b>,
<b>ClientDataReporting</b>, <b>RequestParam</b>) are contained in the MPD schema of
the 2026 edition of ISO/IEC 23009-1 and not in that of the 2022 edition, which the
IOP v5 parts cite (see Part 2 for the choice of the edition); MPDs that use them are
valid against the 2026 schema only.

### MPD Patch ### {#mpd-patch}

ISO/IEC 23009-1 [[!MPEGDASH]] specifies MPD Patch documents: a <b>PatchLocation</b>
element of a dynamic MPD gives the URL of a document (namespace
`urn:mpeg:dash:schema:mpd-patch:2020`) that describes the changes of the MPD
relative to a given `MPD@publishTime`. The MPD updates of live services, and the
constraints that every MPD update meets, are specified in
[Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-mpd-updates);
an MPD obtained by applying a patch is an MPD update to which these constraints
apply.

IOP v5 does not profile MPD Patch in this edition. This is not a prohibition: a service can
offer MPD Patch documents as specified in ISO/IEC 23009-1, under the condition below.

A service that offers MPD Patch documents <span class=modal-keyword>shall</span> also offer the complete MPD as specified in [Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-mpd-updates), so that clients that do not use the patch documents can play the service.

Note: MPD Patch is specified by reference to ISO/IEC 23009-1 only. The DASH-IF feature draft
*MPD Patch* (revision 0.1, not published) contains further provisions, for example on the
use with explicit addressing, on `PatchLocation@ttl` and on the answer to a patch request
made before a newer `MPD@publishTime` exists; they are not agreed DASH-IF text and are not
part of this edition. Whether a later edition profiles MPD Patch is recorded as an open
question of the editor's candidate (OQ-15); the requirement above is its interim rule.

### Common Media Client Data ### {#cmcd}

Common Media Client Data (CMCD) is information that a client sends with its requests
(as query parameters or HTTP headers) for use by content delivery networks and
analytics, specified in CTA-5004 [[!CTA5004]]. The 2026 edition of ISO/IEC 23009-1
adds the signalling of CMCD reporting instructions in the MPD with the
<b>ClientDataReporting</b> element of the <b>ServiceDescription</b>, for example with
the scheme `urn:mpeg:dash:cta-5004:2023`.

A client that sends Common Media Client Data <span class=modal-keyword>shall</span> format and transmit it as specified in CTA-5004 [[!CTA5004]].

Note: CTA-5004 has later revisions; the edition to cite is verification task V-13 of
this editor's candidate.

### Content Steering ### {#content-steering}

Content Steering lets a content provider steer clients between several content
delivery networks during a session through a steering server. It is specified by
DASH-IF in ETSI TS 103 998 [[!DASHIF-STEERING]], which uses the
<b>ContentSteering</b> element, the `@serviceLocation` attributes of <b>BaseURL</b>,
<b>Location</b> and <b>PatchLocation</b>, and the flexible insertion of URL
parameters of ISO/IEC 23009-1, and which is compatible with the content steering of
HTTP Live Streaming.

A Media Presentation that uses Content Steering <span class=modal-keyword>shall</span> signal it as specified in clause 5.2 of ETSI TS 103 998 [[!DASHIF-STEERING]].

A client that supports Content Steering <span class=modal-keyword>shall</span> follow the client procedures of clause 7 of ETSI TS 103 998 [[!DASHIF-STEERING]].

Note: ETSI TS 103 998 V1.1.1 cites a committee draft of an amendment of
ISO/IEC 23009-1:2022 for the MPD elements; they are contained in the MPD schema of
the 2026 edition.

### URL Query and Header Parameters ### {#url-parameters}

ISO/IEC 23009-1 [[!MPEGDASH]] specifies the flexible insertion of URL parameters:
an MPD can instruct clients to add query parameters to their requests, or HTTP
header parameters, with values taken from the MPD URL or from defined variables
(the <b>UrlQueryInfo</b>, <b>ExtUrlQueryInfo</b> and <b>ExtHttpHeaderInfo</b>
elements in a descriptor with the scheme `urn:mpeg:dash:urlparam:2014`, and the
<b>RequestParam</b> element of the 2026 edition). This mechanism, called variable
substitution in the DASH-IF feature drafts, is how an MPD conveys session or token
parameters to the client; Part 5 uses it for ad decisioning
([Part 5](https://dashif.org/Guidelines/iop-v5/part05-ad-insertion.html#ad-if7a-decisioning-url-parameters)).

An MPD that instructs clients to add query or header parameters to their requests <span class=modal-keyword>should</span> use the mechanisms of ISO/IEC 23009-1 for the flexible insertion of URL parameters.

Token and request-modification mechanisms that an application applies through the
interface of a client (for example the request-modification interfaces of dash.js),
and URL signing by the content delivery network, are outside the scope of IOP v5;
they do not need MPD signalling.

Note: A client that does not support the mechanism ignores an element annotated with
the <b>EssentialProperty</b> descriptor of this scheme [[!MPEGDASH]].

### Temporal Fragments and MPD Anchors ### {#mpd-anchors}

ISO/IEC 23009-1 [[!MPEGDASH]] specifies MPD anchors: a fragment identifier of the
MPD URL (for example `#t=` with a time, or `#period=` with a Period identifier)
that selects the start position of the playback (annex on MPD anchors; clause
number to be verified). IOP v5 uses MPD anchors as specified there; this part adds
no rule. Part 4 refers to an MPD anchor as one way to select the start time of a
presentation converted from a live service
([Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-to-vod-client)).

Note: ISO verification pending (V-14): for a dynamic MPD with
<code><b>Period</b>@start</code>, and for a time in a gap between Periods, the reference
point of the time of `#t=` (`MPD@availabilityStartTime` or the start of the Period) depends on
the ISO/IEC 23009-1 definition of the anchor, which has not been checked against the standard
(IOP v5 issue #77, from DASH-IF-IOP issue 416). Until it is, IOP v5 adds no rule; the question
is a candidate for the MPEG clarification package.

### Restarting a Presentation ### {#restart}

Restarting a live presentation by publishing, at the same MPD URL, an MPD with a
new `MPD@availabilityStartTime`, for example after a failure of the source or the
encoder, is an MPD update that the constraints of
[Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-mpd-update-constraints)
do not permit. Part 4 specifies the means for continuing a presentation after such a
failure
([Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-robust-encoder-failure),
[Part 4](https://dashif.org/Guidelines/iop-v5/part04-live-low-latency.html#live-robust-redundancy)).
This part adds no rule (IOP v5 issue #82, from DASH-IF-IOP issue 288).

## Registration and Documentation Process ## {#registration-process}

*This subclause is informative.*

An additional technology for DASH that DASH-IF documents is developed as a feature
description in the DASH-IF-IOP repository [[DASHIF-IOP-FEATURES]] and, when
agreed, becomes part of an IOP v5 part or a published DASH-IF specification. Its
documentation identifies:

- the specification text: requirements for content offering and client behaviour,
    and the references to external specifications;
- the signalling: the `@schemeIdUri` values and other identifiers, registered in
    the DASH-IF identifier registry
    ([Part 1](https://dashif.org/Guidelines/iop-v5/part01-overview.html#dash-if-identifiers), clause 7);
- the ownership of each scheme and where its registry is maintained;
- examples and test assets;
- the checks expected from validators, recorded in the Part 12 catalogue; and
- the expected behaviour of the reference client.

# Change History # {#change-history}

<table class="data">
  <caption>Part 11 change history.</caption>
  <thead><tr><th>Version<th>Date<th>Change
  <tbody>
    <tr><td>0.4<td>2026-12-26<td>Campaign 12 final editor decisions (supplement to editor decision ED-12), D2: the note on Thumbnail Tile Adaptation Sets in on-demand content states that the addressing exception of Part 3 is separate from profile signalling, that no profile identifier is required because a <b>SegmentTemplate</b> is used, and that no DASH-IF thumbnail profile identifier is defined; the profile semantics are verification task V-50. No requirement changed.
    <tr><td>0.3<td>2026-12-25<td>Campaign 12: editor decisions implemented (instruction blocks A to E of the IOPv5 editor, recorded in the decision register): the thumbnail signalling, tile timing and absence of an Initialization Segment, and the treatment of CMCD, Content Steering and URL parameters, confirmed as editor-resolved requirements (recommendation 2.1, block B1); MPD Patch specified by reference to ISO/IEC 23009-1 only, with the statement that not profiling it is not a prohibition and the Issue replaced by a Note (recommendation 2.2); a Note on Thumbnail Tile Adaptation Sets in on-demand content (FR-04) and on the CMAF track constraints that do not apply to image Segments (recommendation 2.3); trick modes after conversion to on-demand: P11-R016 covers only repackaged trick-mode Representations and is editor-resolved (FR-01, live stream); the Issue on MPD anchors replaced by a note "ISO verification pending" (V-14); the drafting clause "Open Issues and Work Items" removed, its questions kept in the open-questions register of the editor's candidate. The Issue on the content type of timed metadata in [[#specific-metadata-tracks]] is replaced by a note recording `@contentType` `application` (editor decision Q3, an approved technical correction of Part 10; the published Part 10 5.0.0 says `meta` until that correction is published). Campaign 12 review fixes: the wording of that note is clarified, and it names the schema evidence and the verification task V-35.
    <tr><td>0.2<td>2026-12-24<td>Editor's candidate: trick modes from IOP v4.3 3.2.9 and 4.10 (Trick-Mode Adaptation Sets, client behaviour, live services, conversion to on-demand); thumbnail tiles from IOP v4.3 6.2.6, with the tile timing of Part 2 simple addressing, `$Number$` addressing and no Initialization Segment; metadata tracks left to Part 10; MPD Patch, CMCD, Content Steering, URL query and header parameters, MPD anchors and restart specified by reference to ISO/IEC 23009-1, CTA-5004, ETSI TS 103 998 and Part 4; registration and documentation process; requirement inventory, validator and examples.
    <tr><td>0.1<td>Initial<td>Created initial Bikeshed/Markdown shell for Part 11.
</table>
