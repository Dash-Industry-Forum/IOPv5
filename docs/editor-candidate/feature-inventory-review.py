#!/usr/bin/env python3
"""Feature inventory review of DASH-IF IOP v5 (editor direction A, Part 13).

The feature records below are the curated review: one record per DASH feature, with
its IOP v5 support status, owning part and anchor, constraints, exceptions and the
inconsistencies found between parts. The script checks every Pn#anchor reference
against the built sources of the parts, adds the coverage in other parts, the
requirement identifiers of Parts 2 to 4 and the Part 12 check identifiers, and writes

- docs/editor-candidate/feature-inventory-review.csv
- specs/part13-feature-inventory/02-inventory-tables.inc.md (included by Part 13)

Usage (from the repository root, with the .venv Python):
    python docs/editor-candidate/feature-inventory-review.py            # write both files
    python docs/editor-candidate/feature-inventory-review.py --check    # fail if stale
    python docs/editor-candidate/feature-inventory-review.py --summary  # print counts

Support status: supported (IOP v5 uses the feature as ISO/IEC 23009-1 defines it),
constrained (IOP v5 adds restrictions), excluded (IOP v5 forbids it), not addressed
(no IOP v5 text). The records reflect the sources at commit bc76d78.
"""
from __future__ import annotations

import argparse
import collections
import csv
import html
import io
import re
import sys
from pathlib import Path

import yaml

# Feature records (curated review). References are written Pn#anchor.

FEATURES = []
def F(id, name, cat, iso, p13, status, owner, cons='', exc='', also=(), incon='', action='', re=(), req=None):
    FEATURES.append(dict(id=id, name=name, cat=cat, iso=iso, p13=p13, status=status, owner=owner,
                         cons=cons, exc=exc, also=list(also), incon=incon, action=action,
                         re=list(re), req=req))

CMAF_X = 'CMAF exception: '

# ---------------------------------------------------------------- MPD and presentation
C = 'mpd'
F('mpd-static', 'Static presentation (MPD@type="static")', C, 'MPD@type', 'missing', 'constrained', 'P2#static-services',
  cons='No MPD@minimumUpdatePeriod; duration determinable from the MPD (P2#static-services). First Period starts at 0 and the last Period has Period@duration (P2#first-last-period-timing, P3#period-timing).',
  also=['P3#common-mpd-requirements', 'P3#period-timing'],
  incon='P3#common-mpd-requirements allows the duration to be taken from MPD@mediaPresentationDuration, while P2#first-last-period-timing tells clients not to rely on it and requires Period@duration on the last Period.',
  action='Part 3 states only differences from Part 2 (direction B/F).', re=[r'type="static"|@type="static"|<code><b>MPD</b>@type</code> <span class=modal-keyword>shall</span> be `static`'], req=r'static')
F('dynamic-mpd-live', 'Dynamic presentation (MPD@type="dynamic")', C, 'MPD@type', 'present', 'constrained', 'P4#live-so-requirements',
  cons='MPD@availabilityStartTime and MPD@publishTime present; MPD@minimumUpdatePeriod when the end is unknown (P4#live-so-requirements). First Period starts at or after 0 (P2#first-last-period-timing, P4#live-period-timing).',
  also=['P2#dynamic-services', 'P2#first-last-period-timing', 'P4#live-overview', 'P4#live-period-timing'],
  incon='Period timing for dynamic presentations is stated twice (P2#first-last-period-timing and P4#live-period-timing) with the same content.',
  action='Part 4 keeps the live-specific rules and references Part 2 for Period timing (direction A).', re=[r'type="dynamic"|`dynamic`'], req=r'dynamic')
F('mpd-profiles', 'Profile signalling (@profiles on MPD, Adaptation Set, Representation)', C, 'MPD@profiles; RepresentationBase@profiles', 'missing', 'supported', 'P1#interoperability-points',
  cons='DASH-IF identifiers can be signalled in @profiles (P1#interoperability-points). Profiles in use: P3#ondemand-profile, P4#ll-so-general, P5#ad-if5-media-presentation-requirements.',
  also=['P1#identifier-types-23009', 'P2#multi-period-profile-signalling', 'P3#mixed-on-demand'],
  incon='P3#mixed-on-demand requires each Period to signal its profile, but no Period@profiles attribute exists in any schema edition (direction F).',
  action='Part 3: use Adaptation Set or Representation @profiles (schema-valid) for mixed content.', re=[r'@profiles'], req=r'@profiles|profile')
F('mpd-availability-start-time', 'MPD@availabilityStartTime', C, 'MPD@availabilityStartTime', 'missing', 'constrained', 'P4#live-so-requirements',
  cons='Required for dynamic presentations; wall-clock anchor of the MPD timeline (P4#live-so-requirements, P4#live-segment-derivation).',
  also=['P2#timing-model-general', 'P4#live-sync-service'], re=[r'availabilityStartTime'], req=r'availabilityStartTime')
F('mpd-availability-end-time', 'MPD@availabilityEndTime', C, 'MPD@availabilityEndTime', 'missing', 'not addressed', '',
  action='Part 4: state whether the attribute is permitted in live services (no text today).', re=[r'availabilityEndTime'])
F('mpd-publish-time', 'MPD@publishTime', C, 'MPD@publishTime', 'missing', 'constrained', 'P4#live-so-requirements',
  cons='Present in dynamic MPDs and updated on every change (P4#live-so-requirements, P4#live-updates-requirements, P2#mpd-updates).',
  also=['P2#mpd-updates', 'P4#live-updates-requirements'],
  incon='The update rule is stated in P2#mpd-updates and again in P4#live-so-requirements and P4#live-updates-requirements.',
  action='Keep one statement (Part 2 general, Part 4 live use).', re=[r'publishTime'], req=r'publishTime')
F('mpd-media-presentation-duration', 'MPD@mediaPresentationDuration', C, 'MPD@mediaPresentationDuration', 'missing', 'constrained', 'P2#first-last-period-timing',
  cons='Optional; if present it matches the end of the last Period; clients add up Period durations and do not rely on it (P2#first-last-period-timing).',
  also=['P3#common-mpd-requirements', 'P4#live-segment-derivation'],
  incon='P3#common-mpd-requirements and P4#live-segment-derivation let the duration be determined from MPD@mediaPresentationDuration alone; P2#first-last-period-timing requires Period@duration on the last static Period.',
  action='Parts 3 and 4: align with Part 2 (directions B, F).', re=[r'mediaPresentationDuration'], req=r'mediaPresentationDuration')
F('mpd-minimum-update-period', 'MPD@minimumUpdatePeriod (MPD validity)', C, 'MPD@minimumUpdatePeriod', 'missing', 'constrained', 'P4#live-mpd-snapshot-validity',
  cons='Absent in static MPDs (P2#static-services); defines the MPD validity duration; 0 means no validity after retrieval; removed at end of live (P4#live-mpd-snapshot-validity, P4#live-mpd-end).',
  also=['P2#static-services', 'P2#mpd-updates', 'P3#common-mpd-requirements', 'P4#live-updates-requirements', 'P4#live-mpd-end', 'P5#ad-if5-mpd-proxy-guidelines'],
  re=[r'minimumUpdatePeriod'], req=r'minimumUpdatePeriod')
F('mpd-min-buffer-time', 'MPD@minBufferTime', C, 'MPD@minBufferTime; Period@minBufferTime', 'missing', 'not addressed', '',
  exc='Used only in examples (P5#ad-if4d-ad-content-storage).', action='Part 2: state whether IOP adds anything to ISO/IEC 23009-1 (likely nothing).', re=[r'minBufferTime'])
F('mpd-time-shift-buffer-depth', 'MPD@timeShiftBufferDepth (time shift buffer)', C, 'MPD@timeShiftBufferDepth; BaseURL@timeShiftBufferDepth; SegmentBase@timeShiftBufferDepth', 'missing', 'constrained', 'P4#time-shift-buffer',
  cons='Defines the time shift buffer; clients do not present Segments entirely outside it; no seeking outside Periods (P4#time-shift-buffer). Recommended to be absent in static MPDs (P2#static-services, P3#common-mpd-requirements). Attributes that affect the availability window are not allowed on Representation level (P4#availability-window).',
  exc='BaseURL@timeShiftBufferDepth and SegmentBase@timeShiftBufferDepth (later editions) are not addressed.',
  also=['P2#static-services', 'P3#common-mpd-requirements', 'P4#availability-window', 'P4#live-client-joining'],
  action='Part 4: state the use of the per-element @timeShiftBufferDepth (direction D/G).', re=[r'timeShiftBufferDepth'], req=r'timeShiftBufferDepth')
F('mpd-suggested-presentation-delay', 'MPD@suggestedPresentationDelay (presentation delay)', C, 'MPD@suggestedPresentationDelay', 'missing', 'supported', 'P4#presentation-delay',
  cons='Clients calculate a presentation delay and are recommended to use the signalled value (P4#presentation-delay).',
  also=['P2#static-services', 'P3#common-mpd-requirements', 'P4#live-client-joining'], re=[r'suggestedPresentationDelay'], req=r'suggestedPresentationDelay')
F('mpd-max-segment-duration', 'MPD@maxSegmentDuration and MPD@maxSubsegmentDuration', C, 'MPD@maxSegmentDuration; MPD@maxSubsegmentDuration', 'missing', 'not addressed', '',
  exc='Used only in examples (P5#ad-if4d-ad-content-storage).', action='Part 2: decide whether the attributes are recommended (none today).', re=[r'maxSegmentDuration|maxSubsegmentDuration'])
F('mpd-program-information', 'ProgramInformation', C, 'MPD/ProgramInformation', 'missing', 'not addressed', '', exc='Appears only in Part 5 ad content examples (P5#ad-if4d-ad-content-storage).', re=[r'ProgramInformation'])
F('mpd-metrics', 'Metrics reporting (Metrics element)', C, 'MPD/Metrics', 'missing', 'not addressed', '', also=['P1#reference-client'], re=[r'\bMetrics\b'])
F('mpd-descriptors', 'EssentialProperty and SupplementalProperty (generic descriptors)', C, 'EssentialProperty; SupplementalProperty', 'missing', 'supported', 'P2#content-annotation',
  cons='Descriptors are used consistently and do not contradict the media data (P2#content-annotation, P2#representation-general).',
  also=['P1#identifier-types-23009', 'P2#period-connectivity-general', 'P4#ll-dvb', 'P6#Encryption', 'P7#video-source-metadata-general'],
  re=[r'EssentialProperty|SupplementalProperty'], req=r'descriptor|Property')
F('mpd-size-limits', 'MPD size and structural limits', C, '(none; DVB-DASH limits)', 'missing', 'not addressed', 'P2#mpd-size-limits',
  cons='Informative note on DVB-DASH limits only (P2#mpd-size-limits).', also=['P4#live-introduction'], re=[r'256 KB|64 Periods'])

# ---------------------------------------------------------------- Period and multi-Period
C = 'period'
F('period-timing', 'Period start and duration (Period@start, Period@duration)', C, 'Period@start; Period@duration', 'missing', 'constrained', 'P2#period-timing-general',
  cons='Consecutive, non-overlapping Periods; Periods are self-contained; zero-duration Periods are not allowed and are ignored by clients (P2#period-timing-general).',
  also=['P2#first-last-period-timing', 'P3#period-timing', 'P4#live-period-timing', 'P4#live-segment-derivation', 'P5#ad-if5-media-presentation-requirements'],
  incon='P5#ad-if5-media-presentation-requirements forbids Period@duration on main-content Periods of IF-5 MPDs without restricting this to dynamic MPDs, while P2#first-last-period-timing requires Period@duration on the last Period of a static MPD.',
  action='Part 5 (published) erratum candidate: restrict the rule to dynamic MPDs, or confirm that it does not apply to the last Period.', re=[r'Period</b>@start|Period</b>@duration'], req=r'Period@(start|duration)|Period.*duration')
F('multi-period', 'Multi-Period presentations', C, 'MPD/Period (several)', 'missing', 'supported', 'P2#good-multi-period',
  cons='Reasons for and rules on several Periods (P2#period-timing-general, P2#good-multi-period); Periods start and end at any point (P2#period-splitting).',
  also=['P3#mixed-on-demand', 'P3#service-offering', 'P4#live-so-requirements', 'P5#ad-if5-media-presentation-requirements', 'P6#KeyRotationManifest'],
  re=[r'[Mm]ulti-Period'], req=r'[Mm]ulti-Period|Periods')
F('period-id', 'Period@id', C, 'Period@id', 'missing', 'supported', 'P2#period-connectivity-general',
  cons='Referenced by the period-connectivity and period-continuity descriptors (P2#period-connectivity-general); unique ids for inserted Periods (P5#ad-if5-media-presentation-requirements).',
  also=['P5#ad-if5-media-presentation-requirements'], re=[r'Period@id|Period</b>@id'])
F('period-zero-duration', 'Zero-duration Periods', C, 'Period@duration="PT0S"', 'missing', 'excluded', 'P2#period-timing-general',
  cons='Periods with a duration of zero are not allowed; clients ignore such Periods (P2#period-timing-general).', re=[r'duration of zero'], req=r'duration of zero')
F('period-connectivity', 'Period connectivity (urn:mpeg:dash:period-connectivity:2015)', C, 'SupplementalProperty period-connectivity', 'missing', 'supported', 'P2#period-connectivity-general',
  cons='Signalled with the descriptor and matching Adaptation Set and Representation ids; not signalled if the Representation sets differ (P2#period-connectivity-general). Clients do not present an overlapping Segment twice (P2#segment-overlap-period-connectivity).',
  also=['P2#segment-overlap-period-connectivity', 'P2#how-to-split', 'P5#ad-if5-mpd-proxy-guidelines'], re=[r'period-connectivity|period-connected'], req=r'connect')
F('period-continuity', 'Period continuity (urn:mpeg:dash:period-continuity:2015)', C, 'SupplementalProperty period-continuity', 'missing', 'constrained', 'P2#period-continuity',
  cons='Only if the boundary samples start and end exactly on the Period boundary; not together with connectivity on the same Representation; clients treat it as connectivity (P2#period-continuity).',
  also=['P5#ad-if5-mpd-proxy-guidelines'], re=[r'period-continuity|[Cc]ontinuity'], req=r'continuity|[Cc]ontinuous')
F('period-boundary-samples', 'Samples and Segments on Period boundaries', C, '(timing model)', 'missing', 'constrained', 'P2#samples-on-period-boundaries',
  cons='Segments need not align with Period boundaries; clients present only samples within the Period; every presented sample is decodable from the Segments the Period references (P2#samples-on-period-boundaries).',
  incon='The decodability rule in P2#samples-on-period-boundaries is an editor proposal (PC-P2-05) beyond the Timing Model; direction C says not to add decoding-dependency restrictions beyond the established signalling and decoding model. P5#ad-if5-mpd-segments-general requires main content to follow the DASH profile for CMAF content, "video aligned with Period boundaries".',
  action='Part 2: re-derive the rule from the agreed sources (direction C). Part 13 home stays P2#samples-on-period-boundaries.', re=[r'Period boundar'], req=r'Period boundar|overlaps the Period')
F('period-splitting', 'Period splitting and tracks of unequal length', C, '(timing model)', 'missing', 'supported', 'P2#period-splitting',
  cons='Informative: split at any point, MPD-only change; cutting, padding or splitting for unequal tracks (P2#period-splitting, P2#non-equal-length-tracks).',
  also=['P2#non-equal-length-tracks', 'P5#ad-if5-mpd-proxy-guidelines'],
  incon='Direction C: random access and Period splitting constraints derived from agreed documents and live2vod; Part 5 (P5#ad-if5-mpd-proxy-guidelines) says that splitting can need access to the Segments.',
  action='Part 2: incorporate live2vod splitting provisions (direction C).', re=[r'[Ss]plit'], req=r'[Ss]plit')
F('period-xlink', 'Remote elements (xlink:href on Period, EventStream, Adaptation Set)', C, 'Period@xlink:href; EventStream@xlink:href; AdaptationSet@xlink:href', 'missing', 'supported', 'P5#ad-if7c-remote-periods',
  cons='Late binding of ad Periods (P5#ad-if7c-remote-periods); xlink:actuate onLoad for InbandEventStream and EventStream (P10#inband-general, P10#mpd-events-general).',
  also=['P10#inband-general', 'P10#mpd-events-general', 'P2#mpd-size-limits'],
  action='Part 2: state the general xlink resolution rules once (none today).', re=[r'xlink'])
F('period-asset-identifier', 'AssetIdentifier', C, 'Period/AssetIdentifier', 'missing', 'constrained', 'P5#ad-if2-content-preparation',
  cons='Scheme http://dashif.org/guidelines/v5/asset-id (formerly urn:org:dashif:asset-id:2014) for ad and main content (P5#ad-if2-content-preparation, P5#ad-if4d-ad-content-storage).',
  also=['P5#ad-if4d-ad-content-storage', 'P5#ad-if5-media-presentation-requirements', 'P2#mpd-updates'], re=[r'AssetIdentif'])
F('period-bitstream-switching', 'Bitstream switching (@bitstreamSwitching, BitstreamSwitching Segment)', C, 'Period@bitstreamSwitching; AdaptationSet@bitstreamSwitching; SegmentTemplate@bitstreamSwitching', 'missing', 'not addressed', '',
  action='Part 2: state whether bitstream switching is used with CMAF (no text today).', re=[r'bitstreamSwitching|BitstreamSwitching'])
F('period-subset', 'Subset', C, 'Period/Subset', 'missing', 'not addressed', '', re=[r'<b>Subset'])
F('empty-adaptation-set', 'EmptyAdaptationSet', C, 'Period/EmptyAdaptationSet', 'missing', 'excluded', 'P5#ad-if4d-ad-content-storage',
  cons='Not allowed in DASH-IF ad content (P5#ad-if2-content-preparation, P5#ad-if4d-ad-content-storage); not addressed elsewhere.', also=['P5#ad-if2-content-preparation'], re=[r'EmptyAdaptationSet'])
F('initialization-set', 'InitializationSet, InitializationGroup, InitializationPresentation', C, 'MPD/InitializationSet; AdaptationSet@initializationSetRef', 'present: initialization-set-group-presentation (timeline only)', 'supported', 'P5#ad-if5-media-presentation-requirements',
  cons='The MPD proxy checks InitializationSet parameters when @inAllPeriods is true; inserted Adaptation Sets reference compatible sets with @initializationSetRef (P5#ad-if5-media-presentation-requirements).',
  also=['P5#ad-if2-content-preparation'], incon='Part 13 listed the feature without an IOP home.', re=[r'InitializationSet|initializationSetRef'])

# ---------------------------------------------------------------- Adaptation Set, Representation, descriptors
C = 'as'
F('adaptation-set-structure', 'Adaptation Set as CMAF Switching Set (one media type per Adaptation Set)', C, 'AdaptationSet', 'missing', 'constrained', 'P2#mapping-considerations',
  cons='A CMAF Switching Set maps to one Adaptation Set; Representations share the sample timeline and use compatible decoder configurations (P2#mapping-considerations, P2#timing-sampletimeline, P2#representation-general). Media-specific constraints in P7#cmaf-switching-set-definition, P8#audio-constraints, P9#text-tracks.',
  also=['P2#cmaf-to-dash-intro', 'P7#cmaf-switching-set-definition', 'P8#audio-constraints', 'P9#text-tracks', 'P6#Encryption'], re=[r'Switching Set|switching set'], req=r'[Ss]witching [Ss]et|Adaptation Set')
F('content-component', 'Multiplexed Representations (ContentComponent)', C, 'AdaptationSet/ContentComponent', 'missing', 'excluded', 'P2#indexed-addressing',
  cons='No multiplexed Representations with indexed addressing (P2#indexed-addressing); one media type per Adaptation Set (CMAF track model, P2#cmaf-structural-model).',
  exc=CMAF_X + 'not applicable; multiplexed content is not CMAF.', also=['P2#segment-information-general', 'P4#live-introduction'],
  incon='The exclusion is stated only for indexed addressing (P2#indexed-addressing); for SegmentTemplate addressing it follows only from the CMAF assumption.',
  action='Part 2: state the exclusion once for all addressing modes, or list the exception.', re=[r'ContentComponent|multiplexed'], req=r'multiplexed')
F('mime-codecs', '@mimeType and @codecs', C, 'RepresentationBase@mimeType; @codecs', 'missing', 'constrained', 'P1#identifier-types-23009',
  cons='Mandatory per media type with values from the media profile tables (P7#content-requirements, P8#audio-constraints, P9#text-tracks).',
  also=['P7#content-requirements', 'P8#audio-constraints', 'P9#text-tracks', 'P9#text-cmaf-media-profiles'], re=[r'@mimeType|@codecs'])
F('lang', '@lang', C, 'AdaptationSet@lang; Preselection@lang', 'missing', 'constrained', 'P8#audio-constraints',
  cons='Mandatory for audio (optional for Adaptation Sets referenced by Preselections) and text; optional for video sign language (P8#audio-constraints, P9#text-tracks, P7#content-requirements).',
  also=['P7#content-requirements', 'P9#text-tracks'], re=[r'@lang'])
F('content-type', '@contentType', C, 'AdaptationSet@contentType', 'missing', 'supported', 'P9#text-tracks',
  cons='Used as a selection attribute in examples and media parts (P9#text-tracks, P10#timed-metadata-signalling).', also=['P10#timed-metadata-signalling'], re=[r'@contentType'])
F('role', 'Role descriptor (urn:mpeg:dash:role:2011)', C, 'AdaptationSet/Role', 'missing', 'constrained', 'P7#content-requirements',
  cons='Only the DASH role scheme; values recognised per media type (P7#content-requirements, P8#audio-constraints, P9#text-tracks).',
  also=['P8#audio-constraints', 'P9#text-tracks', 'P8#client-recommendations'], re=[r'urn:mpeg:dash:role:2011|<b>Role</b>'])
F('accessibility', 'Accessibility descriptor', C, 'AdaptationSet/Accessibility', 'missing', 'constrained', 'P9#text-tracks',
  cons='DASH role scheme for captions and sign language; CEA-608 scheme for captions in video (P7#content-requirements, P9#text-tracks, P9#codecs-cea608, P8#audio-constraints).',
  also=['P7#content-requirements', 'P8#audio-constraints', 'P9#codecs-cea608'], re=[r'Accessibility'])
F('rating-viewpoint', 'Rating and Viewpoint descriptors', C, 'AdaptationSet/Rating; AdaptationSet/Viewpoint', 'missing', 'not addressed', '', also=['P7#recommendations-for-track-selection'], re=[r'\bRating\b|Viewpoint'])
F('labels', 'Label and GroupLabel', C, 'RepresentationBase/Label; Period/GroupLabel', 'present: labels-group-labels (timeline only)', 'supported', 'P8#preselection-signalling',
  cons='Used for audio Preselections (P8#preselection-signalling).', re=[r'GroupLabel|<b>Label</b>'])
F('preselection', 'Preselection', C, 'Period/Preselection; Preselection descriptor', 'present: preselections (timeline only)', 'constrained', 'P8#preselection-signalling',
  cons='Audio NGA Preselections (P8#nga-preselections, P8#preselection-signalling, P8#mpegh-mpd, P8#ac4-mpd).',
  also=['P8#nga-preselections', 'P8#mpegh-mpd', 'P8#ac4-mpd', 'P8#client-recommendations'],
  exc='Alternative codecs via Preselection (6th edition) are not addressed.', re=[r'Preselection'])
F('audio-channel-configuration', 'AudioChannelConfiguration', C, 'RepresentationBase/AudioChannelConfiguration', 'missing', 'constrained', 'P8#audio-constraints',
  cons='Default scheme urn:mpeg:mpegB:cicp:ChannelConfiguration; codec-specific schemes (P8#audio-constraints, P8#dolby-dash, P8#dts-dash).',
  also=['P8#dolby-dash', 'P8#dts-dash', 'P8#heaacv2-dash'], re=[r'AudioChannelConfiguration|ChannelConfiguration'])
F('frame-packing', 'FramePacking and video CICP descriptors', C, 'RepresentationBase/FramePacking; SupplementalProperty cicp', 'missing', 'constrained', 'P7#video-source-metadata-general',
  cons='CICP ColourPrimaries, TransferCharacteristics, MatrixCoefficients and frame-packing schemes (P7#video-source-metadata-general, P7#source-metadata-signalling-for-hdr-video).',
  also=['P7#source-metadata-signalling-for-hdr-video'], re=[r'FramePacking|cicp:(ColourPrimaries|TransferCharacteristics|MatrixCoefficients|VideoFramePackingType)'])
F('sap-alignment', 'SAP and alignment signalling (@startWithSAP, @subsegmentStartsWithSAP, @segmentAlignment, @subsegmentAlignment)', C, 'RepresentationBase@startWithSAP; AdaptationSet@segmentAlignment', 'missing', 'constrained', 'P8#audio-constraints',
  cons='@startWithSAP is 1 if present for audio (P8#audio-constraints); alignment follows CMAF switching sets (P2#mapping-considerations).',
  also=['P2#mapping-considerations', 'P5#ad-if1-packager-ingest', 'P10#timed-metadata-signalling'],
  action='Part 2: state the alignment signalling for CMAF switching sets once (direction A).', re=[r'startWithSAP|segmentAlignment|subsegmentStartsWithSAP'])
F('group', 'AdaptationSet@group', C, 'AdaptationSet@group', 'missing', 'not addressed', '', exc='Appears only in Part 6 examples.', re=[r'group="'])
F('switching-signalling', 'Switching and RandomAccess elements', C, 'RepresentationBase/Switching; RepresentationBase/RandomAccess', 'present: switching-signalling, random-access-signalling (timeline only)', 'not addressed', '', re=[r'<b>Switching</b>|RandomAccess'])
F('adaptation-set-switching', 'Adaptation Set switching (urn:mpeg:dash:adaptation-set-switching:2016)', C, 'SupplementalProperty adaptation-set-switching', 'missing', 'constrained', 'P6#Encryption',
  cons='Representations with different content keys go into different Adaptation Sets, which can be linked by the descriptor (P6#Encryption).', also=['P6#SignalingHDCP'], re=[r'adaptation-set-switching'])
F('container-profiles', 'Container and segment profile signalling (@containerProfiles, @segmentProfiles)', C, 'RepresentationBase@containerProfiles; @segmentProfiles', 'present: container-profiles (timeline only)', 'constrained', 'P4#ll-segment-as',
  cons='@segmentProfiles carries smds for single-moof Segments (P4#ll-segment-as); @containerProfiles not addressed.', re=[r'containerProfiles|segmentProfiles'])
F('trick-mode-attributes', 'Trick-mode signalling (@maxPlayoutRate, @codingDependency, @maximumSAPPeriod, @scanType)', C, 'RepresentationBase@maxPlayoutRate etc.', 'missing', 'not addressed', 'P11#trick-mode',
  cons='Placeholder only (P11#trick-mode).', also=['P3#open-issues', 'P4#live-to-vod'],
  incon='P3#open-issues asks whether trick modes belong to Part 3 or Part 11; P11#trick-mode claims them.', action='Part 11 owns trick modes; Part 3 references it.', re=[r'[Tt]rick'])
F('selection-priority', '@selectionPriority', C, 'RepresentationBase@selectionPriority', 'missing', 'supported', 'P7#recommendations-for-track-selection',
  cons='Client track selection (P7#recommendations-for-track-selection, P8#client-recommendations, P9#client-recommendations).', also=['P8#client-recommendations', 'P9#client-recommendations'], re=[r'selectionPriority'])
F('bandwidth', 'Representation@bandwidth', C, 'Representation@bandwidth', 'missing', 'constrained', 'P2#bandwidth-signalling',
  cons='Authored per ISO/IEC 23009-1 and accurate for adaptation (P2#bandwidth-signalling).', also=['P4#ll-chunked-as'], re=[r'@bandwidth'], req=r'bandwidth')
F('extended-bandwidth', 'ExtendedBandwidth (variable bitrate)', C, 'Representation/ExtendedBandwidth', 'present: extended-bandwidth (timeline only)', 'not addressed', '', action='Part 2: decide with the bandwidth rule (P2#bandwidth-signalling).', re=[r'ExtendedBandwidth'])
F('quality-ranking', 'Representation@qualityRanking', C, 'Representation@qualityRanking', 'missing', 'supported', 'P4#ll-chunked-as',
  cons='Recommended for the low-bitrate Resync Representation (P4#ll-chunked-as); used for LCEVC (P7#LCEVC_BC).', also=['P7#LCEVC_BC'], re=[r'qualityRanking'], req=r'qualityRanking')
F('dependent-representations', 'Dependent Representations (@dependencyId)', C, 'Representation@dependencyId', 'missing', 'constrained', 'P7#LCEVC_BC',
  cons='Backward-compatible scalable LCEVC (P7#LCEVC_BC, P7#playback_LCEVC_BC).', also=['P7#playback_LCEVC_BC'], re=[r'dependencyId'])
F('association', 'Associated Representations (@associationId, @associationType)', C, 'Representation@associationId', 'missing', 'supported', 'P10#timed-metadata-signalling',
  cons='Timed metadata tracks associated with media (P10#timed-metadata-signalling).', re=[r'associationId|associationType'])
F('sub-representation', 'SubRepresentation', C, 'Representation/SubRepresentation', 'missing', 'constrained', 'P7#LCEVC_NS',
  cons='Used for non-scalable LCEVC carriage (P7#LCEVC_NS, P7#playback_LCEVC_NS).', also=['P7#playback_LCEVC_NS'],
  exc='Trick-mode use of SubRepresentation and ssix is not addressed (see P11#trick-mode).', re=[r'SubRepresentation'])
F('media-stream-structure', '@mediaStreamStructureId', C, 'Representation@mediaStreamStructureId', 'missing', 'not addressed', '', re=[r'mediaStreamStructureId'])
F('content-popularity-rate', 'ContentPopularityRate', C, 'RepresentationBase/ContentPopularityRate', 'present: content-popularity-rate (timeline only)', 'not addressed', '', re=[r'ContentPopularity'])
F('supplementary-video', 'Supplementary video information', C, 'SupVideoInfo', 'present: supplementary-video (timeline only)', 'not addressed', '', re=[r'SupVideoInfo|[Ss]upplementary video'])

# ---------------------------------------------------------------- Segment information and addressing
C = 'seg'
F('addressing-modes', 'Addressing modes (indexed, explicit, simple)', C, 'SegmentBase; SegmentTemplate; SegmentTimeline', 'missing', 'constrained', 'P2#segment-information-general',
  cons='Only the three modes of Part 2; one mode per Adaptation Set; period-connected Representations keep the mode (P2#segment-information-general).',
  also=['P3#segment-information-derivation', 'P3#ondemand-live-profile-structures', 'P4#live-so-requirements', 'P4#ll-adaptation-set', 'P5#ad-if4d-ad-content-storage'],
  incon='Parts 3 and 4 describe Segment information again (P3#segment-information-derivation, P4#live-segment-derivation) instead of stating only differences (direction B).',
  action='Parts 3 and 4: replace the repeated descriptions by references to Part 2 (direction B).', re=[r'[Aa]ddressing mode'], req=r'addressing mode|SegmentBase|SegmentTemplate')
F('indexed-addressing', 'Indexed addressing (SegmentBase with @indexRange)', C, 'SegmentBase@indexRange; SegmentBase/Initialization@range', 'missing', 'constrained', 'P2#indexed-addressing',
  cons='One CMAF track file per Representation; BaseURL, @indexRange and @timescale present; Initialization@range; no Initialization@sourceURL (P2#indexed-addressing). On-demand profile: one Segment, single sidx (P3#ondemand-profile).',
  also=['P3#ondemand-profile', 'P3#service-offering', 'P3#client-operation', 'P5#ad-if4d-ad-content-storage'], re=[r'SegmentBase|[Ii]ndexed addressing|indexRange'], req=r'SegmentBase|indexRange|[Ii]ndexed')
F('explicit-addressing', 'Explicit addressing (SegmentTemplate with SegmentTimeline)', C, 'SegmentTemplate/SegmentTimeline', 'imprecise: segmenttimeline-time', 'constrained', 'P2#explicit-addressing',
  cons='@media and @initialization present; $Time$ or $Number$; S@t, S@d, S@r; negative S@r only on the last S; no @duration, S@n or @eptDelta; restricted MPD updates (P2#explicit-addressing).',
  also=['P3#segment-information-derivation', 'P4#live-segment-derivation', 'P4#ll-adaptation-set', 'P4#live-mpd-remove-content'],
  incon='P4#ll-adaptation-set requires both $Number$ and $Time$ in @media with SegmentTimeline; P2#explicit-addressing requires either. P4#live-segment-derivation and P3#segment-information-derivation say SegmentTimeline expresses gaps; P2#gap-handling forbids gaps (direction C changes this).',
  action='Part 4: align the template-variable rule with Part 2 (direction B). Part 2: gaps per direction C.', re=[r'SegmentTimeline'], req=r'SegmentTimeline|S@|`S`')
F('simple-addressing', 'Simple addressing (SegmentTemplate with @duration)', C, 'SegmentTemplate@duration', 'imprecise: segmenttemplate-number', 'constrained', 'P2#simple-addressing',
  cons='@media and @initialization present; $Time$ or $Number$; @eptDelta present if not zero; Segments at Period start and end contain the boundary samples (P2#simple-addressing).',
  also=['P3#ondemand-live-profile-structures', 'P4#live-so-requirements', 'P4#ll-adaptation-set', 'P4#ll-dvb'],
  incon='Part 13 named the feature "SegmentTemplate Number Addressing"; $Number$ is used by both simple and explicit addressing.', re=[r'[Ss]imple addressing|SegmentTemplate</b>@duration'], req=r'[Ss]imple addressing|@duration')
F('segment-list', 'SegmentList addressing', C, 'SegmentList; SegmentURL', 'missing', 'excluded', 'P2#segment-information-general',
  cons='Not one of the Part 2 addressing modes, which excludes it (P2#segment-information-general); not allowed in DASH-IF ad content (P5#ad-if4d-ad-content-storage).',
  exc='DVB-DASH also excludes Period.SegmentList (informative notes P2#segment-information-general, P3#ondemand-profile).',
  also=['P5#ad-if2-content-preparation', 'P5#ad-if4d-ad-content-storage', 'P3#ondemand-profile', 'P2#forbidden-techniques'],
  incon='The exclusion is implicit (only the addressing modes defined in Part 2 are allowed); P2#forbidden-techniques does not list SegmentList.',
  action='Part 2: name SegmentList explicitly in the exclusion or list the exception (direction B).', re=[r'SegmentList'])
F('template-variables', 'Template identifiers ($RepresentationID$, $Number$, $Time$, $Bandwidth$, $SubNumber$, format tags)', C, 'SegmentTemplate@media; @initialization; @index', 'missing', 'constrained', 'P2#explicit-addressing',
  cons='$Number$ or $Time$ required in @media (P2#explicit-addressing, P2#simple-addressing); substitution values (P2#segment-list-computation). $RepresentationID$ and $Bandwidth$ only in examples.',
  also=['P2#simple-addressing', 'P2#segment-list-computation', 'P4#ll-adaptation-set'],
  exc='$SubNumber$ (Segment Sequences, 6th edition) not addressed.',
  incon='P4#ll-adaptation-set requires $Number$ and $Time$ together (see explicit-addressing).',
  action='Part 2: list all identifiers and their status (direction B).', re=[r'\$Number\$|\$Time\$|\$RepresentationID\$|\$Bandwidth\$|\$SubNumber\$'], req=r'\$Number\$|\$Time\$')
F('start-number', '@startNumber and @endNumber', C, 'MultipleSegmentBase@startNumber; @endNumber', 'missing', 'constrained', 'P2#explicit-addressing',
  cons='@startNumber default 1; segment numbers continuous; MPD updates can increment it (P2#explicit-addressing).',
  exc='@endNumber (later edition) open: P2#explicit-addressing asks whether it falls under "modes not defined".', also=['P2#simple-addressing', 'P2#segment-list-computation'], re=[r'startNumber|endNumber'], req=r'startNumber')
F('timescale', '@timescale', C, 'SegmentBase@timescale', 'missing', 'constrained', 'P2#timing-sampletimeline',
  cons='Present in the MPD; matches sidx and mdhd for indexed addressing (P2#timing-sampletimeline, P2#indexed-addressing); values below 2^53 (P2#timescale-constraints).',
  also=['P2#indexed-addressing', 'P2#timescale-constraints', 'P4#ll-chunked-as'], re=[r'@timescale'], req=r'timescale')
F('presentation-time-offset', '@presentationTimeOffset', C, 'SegmentBase@presentationTimeOffset', 'missing', 'supported', 'P2#timing-sampletimeline',
  cons='Maps the sample timeline to the Period start (P2#timing-sampletimeline, P2#segment-time-mapping); not used with stand-alone text (P2#standalone-text-timing); PRFT@presentationTime equals it (P4#ll-adaptation-set).',
  also=['P2#timing-model-general', 'P2#segment-time-mapping', 'P2#standalone-text-timing', 'P4#ll-adaptation-set', 'P4#ll-legacy', 'P10#mpd-events-general', 'P5#ad-if2-content-preparation'],
  action='Part 2: one timing model for timescales, presentationTimeOffset and edit lists (direction E).', re=[r'presentationTimeOffset'], req=r'presentationTimeOffset')
F('ept-delta', '@eptDelta', C, 'SegmentBase@eptDelta', 'missing', 'constrained', 'P2#simple-addressing',
  cons='Required if not zero with simple addressing; not present with explicit addressing (P2#simple-addressing, P2#explicit-addressing); absent in ad content (P5#ad-if4d-ad-content-storage).',
  also=['P2#explicit-addressing', 'P5#ad-if2-content-preparation', 'P5#ad-if4d-ad-content-storage'], re=[r'eptDelta'], req=r'eptDelta')
F('pd-delta', '@pdDelta', C, 'SegmentBase@pdDelta', 'missing', 'constrained', 'P5#ad-if4d-ad-content-storage',
  cons='Non-negative, non-video tracks in ad content (P5#ad-if4d-ad-content-storage); set by the MPD proxy on early termination (P5#ad-if5-mpd-proxy-guidelines).',
  also=['P5#ad-if5-mpd-proxy-guidelines'],
  incon='Part 2, the home of addressing, does not mention @pdDelta, while it forbids @presentationDuration (P2#forbidden-techniques) on the grounds that end information serves no purpose in the timing model.',
  action='Part 2: state the status of @pdDelta consistently with Part 5 (direction B).', re=[r'pdDelta'])
F('presentation-duration', '@presentationDuration', C, 'SegmentBase@presentationDuration', 'missing', 'excluded', 'P2#forbidden-techniques',
  cons='Not allowed (P2#forbidden-techniques).', re=[r'presentationDuration'], req=r'presentationDuration')
F('index-range-exact', '@indexRangeExact and RepresentationIndex', C, 'SegmentBase@indexRangeExact; SegmentBase/RepresentationIndex', 'missing', 'not addressed', '', re=[r'indexRangeExact|RepresentationIndex'])
F('segment-timeline-extensions', 'SegmentTimeline extensions of later editions (S@k, S@p, Pattern, @ssp, @pE)', C, 'SegmentTimeline/Pattern; S@k; S@p', 'present: duration-patterns (timeline only)', 'not addressed', 'P2#explicit-addressing',
  cons='Open question recorded in P2#explicit-addressing: whether they fall under "addressing modes not defined in this part".',
  action='Part 2: decide the status (direction B); see open questions.', re=[r'S@k|S@p|<b>Pattern'])
F('segment-sequences', 'Segment Sequences (SegmentSequenceProperties, $SubNumber$)', C, 'RepresentationBase/SegmentSequenceProperties; @endSubNumber', 'present: segment-sequences (timeline only)', 'not addressed', '',
  cons='Placeholder definition only (P4#definitions).', also=['P4#definitions'], re=[r'Segment Sequence|SegmentSequence'])
F('failover-content', 'FailoverContent', C, 'SegmentBase/FailoverContent', 'present: failover-content (timeline only)', 'not addressed', '', re=[r'FailoverContent|[Ff]ailover [Cc]ontent'])
F('missing-content-segments', 'Missing content segments', C, '(Segment format)', 'missing', 'excluded', 'P2#segment-loss-handling',
  cons='Not allowed in published Periods; new Period or replacement content instead (P2#segment-loss-handling, P2#forbidden-techniques).',
  also=['P2#forbidden-techniques'],
  incon='Direction C: missing media and timeline advancement are addressed by client behaviour; the exclusion and the client rule are being revised in Part 2.',
  action='Part 2 home changes (direction C); see handoff.', re=[r'[Mm]issing content'], req=r'[Mm]issing')
F('segment-gaps', 'Gaps in the segment references', C, '(SegmentTimeline)', 'missing', 'excluded', 'P2#gap-handling',
  cons='No gaps or overlaps between the segment references of a Representation (P2#gap-handling).',
  also=['P3#segment-information-derivation', 'P4#live-segment-derivation', 'P9#chunks-and-gaps'],
  incon='P2#gap-handling forbids gaps; P3#segment-information-derivation and P4#live-segment-derivation describe gaps in SegmentTimeline. Direction C: explicitly signalled gaps are permitted and a stricter gap-free profile is defined.',
  action='Part 2 home changes (direction C); Part 13 status becomes "constrained" once Part 2 is revised.', re=[r'\bgaps?\b'], req=r'\bgaps?\b')
F('subsegments', 'Subsegments and Segment Index (sidx)', C, 'sidx; @indexRange', 'missing', 'constrained', 'P2#subsegment-information',
  cons='Consistent with media and addressing (P2#subsegment-information); single sidx for the on-demand profile (P3#ondemand-profile).',
  also=['P3#ondemand-profile', 'P3#client-operation'], re=[r'sidx|[Ss]ubsegment'], req=r'sidx|[Ss]ubsegment')

# ---------------------------------------------------------------- Timing and clock
C = 'timing'
F('mpd-timeline', 'MPD timeline and Period timing model', C, '(timing model)', 'missing', 'supported', 'P2#mpd-timeline',
  cons='Four timing domains (P2#timing-model-general); MPD timeline (P2#mpd-timeline).', also=['P2#timing-model-general', 'P4#live-segment-derivation'],
  action='Part 2 becomes the authoritative timing reference (direction A); the DASH-IF Timing Model references move into Part 2.', re=[r'MPD timeline'], req=r'MPD timeline')
F('sample-timeline', 'Sample timeline and media-time mapping', C, '(timing model)', 'missing', 'constrained', 'P2#timing-sampletimeline',
  cons='Same sample timeline for all Representations of an Adaptation Set (P2#timing-sampletimeline); time mapping (P2#segment-time-mapping).',
  also=['P2#segment-time-mapping', 'P3#segment-information-derivation'], re=[r'sample timeline'], req=r'sample timeline')
F('necessary-segment-references', 'Coverage of Periods by segment references', C, '(timing model)', 'missing', 'constrained', 'P2#timing-segment-references',
  cons='Static: the whole Period; dynamic: the part within the time shift buffer during the MPD validity (P2#necessary-references-static, P2#necessary-references-dynamic).',
  also=['P2#necessary-references-static', 'P2#necessary-references-dynamic', 'P3#period-timing'],
  incon='P3#period-timing restates the static rule.', action='Part 3: reference Part 2 only.', re=[r'cover the entire|enough media segments|enough Media'], req=r'enough')
F('clock-drift', 'Clock drift', C, '(timing model)', 'missing', 'constrained', 'P2#no-clock-drift',
  cons='No content with clock drift; packager workarounds (P2#clock-drift-general, P2#clock-drift-workarounds).', re=[r'[Cc]lock drift'], req=r'drift')
F('timescale-limits', 'Large timescales and time values (2^53 - 1)', C, '(timing model)', 'missing', 'constrained', 'P2#timescale-constraints',
  cons='No time value above 2^53 - 1 (P2#timescale-constraints).', re=[r'2<sup>53'], req=r'2\^?53|253')
F('xml-durations', 'xs:duration values', C, 'xs:duration attributes', 'missing', 'constrained', 'P2#xml-duration-constraints',
  cons='Fixed-size units; no years or months; seconds recommended (P2#xml-duration-constraints).', re=[r'xs:duration'], req=r'xs:duration')
F('utc-timing', 'Clock synchronization (UTCTiming)', C, 'MPD/UTCTiming', 'present: utc-timing', 'constrained', 'P2#clock-sync',
  cons='Dynamic MPDs include UTCTiming (required); order is preference; clients synchronise and do not use a default time source (P2#clock-sync). Low latency: millisecond-accurate schemes only (P4#ll-so-requirements).',
  also=['P4#live-time-sync', 'P4#live-sync-service', 'P4#live-sync-client', 'P4#ll-so-requirements', 'P4#live-client-joining'],
  incon='P2#clock-sync: required, four schemes (plus http-ntp for low latency), no default time source. P4#live-sync-service: recommended only, six schemes including urn:mpeg:dash:utc:ntp:2014. P4#live-sync-client: clients use the system clock if the MPD has no UTCTiming.',
  action='Part 4: align with Part 2 (direction E). Part 13 home stays P2#clock-sync.', re=[r'UTCTiming'], req=r'UTCTiming')
F('utc-scheme-http-xsdate', 'UTCTiming scheme urn:mpeg:dash:utc:http-xsdate:2014', C, 'UTCTiming@schemeIdUri', 'missing', 'supported', 'P2#clock-sync',
  cons='Permitted; also for low latency (P2#clock-sync, P4#ll-so-requirements).', also=['P4#live-sync-service', 'P4#ll-so-requirements'], re=[r'http-xsdate'])
F('utc-scheme-http-iso', 'UTCTiming scheme urn:mpeg:dash:utc:http-iso:2014', C, 'UTCTiming@schemeIdUri', 'missing', 'supported', 'P2#clock-sync',
  cons='Permitted; also for low latency (P2#clock-sync, P4#ll-so-requirements).', also=['P4#live-sync-service', 'P4#ll-so-requirements'], re=[r'http-iso'])
F('utc-scheme-http-head', 'UTCTiming scheme urn:mpeg:dash:utc:http-head:2014', C, 'UTCTiming@schemeIdUri', 'missing', 'constrained', 'P2#clock-sync',
  cons='Permitted, but not in low-latency services (P2#clock-sync, P4#ll-so-requirements).', also=['P4#live-sync-service', 'P4#ll-so-requirements'], re=[r'http-head'])
F('utc-scheme-direct', 'UTCTiming scheme urn:mpeg:dash:utc:direct:2014', C, 'UTCTiming@schemeIdUri', 'missing', 'constrained', 'P2#clock-sync',
  cons='Permitted, but not in low-latency services (P2#clock-sync, P4#ll-so-requirements).', also=['P4#live-sync-service'], re=[r'utc:direct'])
F('utc-scheme-http-ntp', 'UTCTiming scheme urn:mpeg:dash:utc:http-ntp:2014', C, 'UTCTiming@schemeIdUri', 'missing', 'constrained', 'P2#clock-sync',
  cons='Only in low-latency services (P2#clock-sync, P4#ll-so-requirements).', also=['P4#live-sync-service', 'P4#ll-so-requirements'],
  incon='P4#live-sync-service lists it for all live services; P2#clock-sync limits it to low latency.', action='Part 4: align (direction E).', re=[r'http-ntp'])
F('utc-scheme-ntp', 'UTCTiming scheme urn:mpeg:dash:utc:ntp:2014 (and other schemes)', C, 'UTCTiming@schemeIdUri', 'missing', 'excluded', 'P2#clock-sync',
  cons='Not in the Part 2 list, so not permitted (P2#clock-sync).', also=['P4#live-sync-service'],
  incon='P4#live-sync-service lists urn:mpeg:dash:utc:ntp:2014.', action='Part 4: remove or Part 2: add with justification (direction E).', re=[r'utc:ntp:'])
F('leap-seconds', 'LeapSecondInformation', C, 'MPD/LeapSecondInformation', 'present: leap-seconds (timeline only)', 'supported', 'P4#ll-leap-second',
  cons='Recommended in low-latency services, to be updated ahead of a leap second (P4#ll-so-requirements, P4#ll-leap-second).',
  also=['P4#ll-so-requirements', 'P4#live-sync-service'], incon='Only stated for low latency; MPD time does not track leap seconds (P4#live-sync-service).', re=[r'LeapSecond|[Ll]eap second'], req=r'[Ll]eap')
F('producer-reference-time', 'ProducerReferenceTime (MPD) and prft box', C, 'RepresentationBase/ProducerReferenceTime; prft', 'present: producer-reference-time (timeline only)', 'constrained', 'P4#ll-adaptation-set',
  cons='At least one element per Low-Latency Adaptation Set with @type encoder or captured, UTCTiming identical to the MPD, @presentationTime equal to @presentationTimeOffset (P4#ll-adaptation-set); MPD strongly recommended, inband optional (P4#ll-prft).',
  also=['P4#ll-prft', 'P4#ll-so-requirements', 'P4#ll-legacy', 'P2#clock-sync'],
  incon='P2#clock-sync leaves open whether the UTCTiming rules apply inside ProducerReferenceTime. Direction E: equivalent arrangements (on the Adaptation Set, or on each Representation with the same mapping) are to be supported; P4#ll-adaptation-set states only the Adaptation Set.',
  action='Parts 2 and 4: one timing model for PRFT and prft (direction E).', re=[r'ProducerReferenceTime|prft'], req=r'ProducerReferenceTime|prft|producer reference')
F('edit-lists', 'Edit lists (elst) and composition offsets', C, '(ISO BMFF; CMAF)', 'missing', 'not addressed', '',
  cons='No IOP text; the DASH-IF Conformance Software checks trun v1 or elst with trun v0 (Part 12 catalogue P12-2-SEG-01).', also=['P10#timed-metadata-timing'],
  action='Part 2: add the edit-list rule to the timing model (direction E).', re=[r'elst|[Ee]dit list'])

# ---------------------------------------------------------------- Live services
C = 'live'
F('availability-window', 'Segment availability (availability window, SAST, SAET)', C, '(timing model)', 'missing', 'constrained', 'P4#availability-window',
  cons='Availability window per Adaptation Set; clients do not request Segments the MPD does not signal as available (P4#availability-window, P4#live-timing-model).',
  also=['P2#timing-model-general', 'P4#live-timing-model', 'P4#live-segment-derivation', 'P4#live-client-general'],
  incon='Direction A/D: the general semantics move to Part 2; Part 4 keeps the live use.', action='Home changes from Part 4 to Part 2 (see handoff).', re=[r'[Aa]vailability window|Segment Availability Start Time|SAST'], req=r'availab')
F('availability-time-offset', '@availabilityTimeOffset', C, 'SegmentBase@availabilityTimeOffset; BaseURL@availabilityTimeOffset', 'present: availability-time-offset', 'constrained', 'P4#availability-window',
  cons='Summed over SegmentBase, SegmentTemplate and BaseURL; not on Representation level (P4#availability-window); absent in Low-Latency Segment Adaptation Sets (P4#ll-segment-as); parsed by low-latency clients (P4#ll-client); set on BaseURL by the ad MPD proxy (P5#ad-if5-mpd-proxy-guidelines).',
  also=['P2#timing-model-general', 'P4#live-timing-model', 'P4#ll-segment-as', 'P4#ll-chunked-as', 'P4#ll-client', 'P5#ad-if5-media-presentation-requirements', 'P5#ad-if5-mpd-proxy-guidelines'],
  incon='The issue in P4#ll-chunked-as records that r8 allows the attribute on Representation level, which P4#availability-window forbids. Direction D: Part 2 holds the general semantics, inheritance and effective value; Part 4 the low-latency use.',
  action='Home changes to Part 2 (direction D); see handoff.', re=[r'availabilityTimeOffset'], req=r'availabilityTimeOffset')
F('availability-time-complete', '@availabilityTimeComplete', C, 'SegmentBase@availabilityTimeComplete; BaseURL@availabilityTimeComplete', 'missing', 'constrained', 'P2#forbidden-techniques',
  cons='Only the value false on SegmentTemplate or BaseURL of a Low-Latency Chunked Adaptation Set (P2#forbidden-techniques); absent in Low-Latency Segment Adaptation Sets (P4#ll-segment-as); clients parse it (P4#ll-client).',
  also=['P4#ll-segment-as', 'P4#ll-chunked-as', 'P4#ll-client'],
  incon='P4#ll-chunked-as does not state the r8 rule that the exception in P2#forbidden-techniques depends on.',
  action='Parts 2 and 4: harmonise (direction D).', re=[r'availabilityTimeComplete'], req=r'availabilityTimeComplete')
F('time-shift-buffer', 'Time shift buffer and seeking', C, '(timing model)', 'missing', 'constrained', 'P4#time-shift-buffer',
  cons='See mpd-time-shift-buffer-depth (P4#time-shift-buffer).', also=['P2#necessary-references-dynamic'], re=[r'[Tt]ime shift buffer'], req=r'time shift buffer')
F('mpd-updates', 'MPD updates (adding and removing content)', C, '(MPD update model)', 'missing', 'constrained', 'P4#live-mpd-updates',
  cons='Consistent MPD timeline, new publishTime (P2#mpd-updates); segment references only added to the last Period; removal limits (P4#live-mpd-add-content, P4#live-mpd-remove-content); SegmentTimeline update rules (P2#explicit-addressing).',
  also=['P2#mpd-updates', 'P2#explicit-addressing', 'P4#live-updates-requirements', 'P4#live-mpd-add-content', 'P4#live-mpd-remove-content', 'P10#inband-mpd-update', 'P10#mpd-events-update-constraints'],
  incon='P2#mpd-updates has an open Issue to reconcile with Part 4; DVB update list is quoted in Part 2 only.', action='Part 4 completes MPD updates (direction G); Part 2 keeps the general rule.', re=[r'MPD update'], req=r'MPD update|update')
F('mpd-refresh', 'MPD validity and refreshes', C, 'MPD@minimumUpdatePeriod', 'missing', 'constrained', 'P4#live-mpd-refreshes',
  cons='Clients process state changes during the validity duration and refresh as needed; conditional GET (P4#live-mpd-snapshot-validity, P4#live-mpd-refreshes).',
  also=['P4#live-mpd-snapshot-validity'], re=[r'MPD refresh|validity duration'], req=r'refresh|validity')
F('mpd-location', 'MPD Location', C, 'MPD/Location', 'missing', 'supported', 'P2#locations',
  cons='Can redirect clients for MPD updates (P2#locations, P2#mpd-updates).', also=['P2#mpd-updates'], re=[r'<b>Location</b>'])
F('mpd-patching', 'MPD Patch (PatchLocation)', C, 'MPD/PatchLocation; MPD patch document', 'wrong: home given as Part 4, which has no text', 'not addressed', '',
  cons='Only the DASH-IF-IOP extension specs/mpd-patch; mentioned in P10#mpd-events-efficiency.', also=['P10#mpd-events-efficiency'],
  action='Part 13 corrected (no IOPv5 home). Part 4: decide whether MPD Patch becomes IOP text (direction G, MPD updates).', re=[r'PatchLocation|MPD [Pp]atch'])
F('segment-based-mpd-updates', 'MPD validity expiry events (segment-controlled live)', C, 'InbandEventStream urn:mpeg:dash:event:2012', 'missing', 'constrained', 'P4#live-segment-based-requirements',
  cons='Inband events with urn:mpeg:dash:event:2012 and InbandEventStream (P4#live-segment-based-requirements); @value 1 for low latency (P4#ll-so-requirements); client support (P10#dash-events-support).',
  also=['P4#live-overview', 'P4#ll-so-requirements', 'P10#dash-events-support'], re=[r'urn:mpeg:dash:event:2012|validity expir'], req=r'expir|event:2012')
F('end-of-live', 'End of live content (dynamic to static)', C, 'MPD@type change', 'missing', 'constrained', 'P4#live-mpd-end',
  cons='Fixed duration for the last Period, remove MPD@minimumUpdatePeriod, stop updates; MPD@type can become static (P4#live-mpd-end).', also=['P4#live-to-vod'], re=[r'[Ee]nd of [Ll]ive|no more content'], req=r'end of live|final content|cease')
F('live-to-vod', 'Conversion of live services to VoD', C, '(MPD conversion)', 'wrong: listed only as a DASH-IF-IOP extension', 'supported', 'P4#live-to-vod',
  cons='Short statement only (P4#live-to-vod); the pre-published DASH-IF feature is in specs/live2vod of DASH-IF-IOP.',
  also=['P4#live-mpd-end'],
  incon='Direction C: the live2vod provisions are incorporated and reconciled in Parts 2, 3 and 4.', action='Homes change (Parts 2, 3, 4); see handoff.', re=[r'[Ll]ive.to.(VoD|On-Demand|on-demand)|live2vod'], req=r'[Oo]n-[Dd]emand|VoD')
F('live-client-join', 'Live client joining and buffering', C, '(client behaviour)', 'missing', 'supported', 'P4#live-client-joining',
  cons='Recommendations for live edge, start position and availability (P4#live-client-general, P4#live-client-joining).', also=['P4#live-client-general', 'P4#ll-client'], re=[r'[Jj]oin'], req=r'[Jj]oin')
F('live-robustness', 'Robustness and failure handling (segment loss, retries)', C, '(service and client behaviour)', 'missing', 'constrained', 'P2#segment-loss-handling',
  cons='Service corrective actions (P2#segment-loss-handling); clients retry and fall back (P4#availability-window); low-latency failover (P4#ll-client).',
  also=['P4#availability-window', 'P4#ll-client', 'P1#protocols-client'],
  incon='Direction G: robustness and failure handling to be completed in Part 4; direction C: client behaviour for missing media.', action='Part 4 completes (direction G).', re=[r'retry|failover|[Ss]egment [Ll]oss'], req=r'retry|fallback|failover|loss')

# ---------------------------------------------------------------- Low latency
C = 'll'
F('low-latency-live', 'Low-latency service offering', C, '(service profile)', 'present: low-latency-live', 'constrained', 'P4#ll-service-offering',
  cons='ServiceDescription, UTCTiming, Low-Latency Adaptation Sets per media type (P4#ll-so-requirements); legacy and DVB setups documented (P4#ll-legacy, P4#ll-dvb).',
  also=['P4#ll-introduction', 'P4#ll-so-requirements', 'P4#ll-legacy', 'P4#ll-dvb', 'P2#forbidden-techniques', 'P2#clock-sync'], re=[r'[Ll]ow-[Ll]atency [Ss]ervice'], req=r'[Ll]ow-[Ll]atency')
F('ll-segment-adaptation-set', 'Low-Latency Segment Adaptation Set (smds)', C, '(Adaptation Set type)', 'missing', 'constrained', 'P4#ll-segment-as',
  cons='Single moof per Segment recommended, smds in @segmentProfiles, no ATO or ATC, Segment duration at most 50% of the target latency (P4#ll-segment-as).', re=[r'Low-Latency Segment Adaptation Set|smds'], req=r'Segment Adaptation Set|smds')
F('cmaf-chunked-delivery', 'Low-Latency Chunked Adaptation Set (CMAF chunks)', C, '(Adaptation Set type)', 'present', 'constrained', 'P4#ll-chunked-as',
  cons='DASH profile for CMAF content; Segments are CMAF Fragments with several chunks; Resync recommended; emsg placement (P4#ll-chunked-as).',
  also=['P2#subsegment-information', 'P2#forbidden-techniques', 'P4#ll-chunk-duration', 'P9#chunks-and-gaps'],
  exc='Chunking of text tracks is not recommended (P9#chunks-and-gaps). Legacy chunked Adaptation Sets need not follow the DASH profile for CMAF content (P4#ll-legacy).',
  re=[r'Chunked Adaptation Set|CMAF chunk'], req=r'[Cc]hunk')
F('service-description', 'Service Description (ServiceDescription, Scope)', C, 'MPD/ServiceDescription; Scope', 'present: service-description (timeline only)', 'constrained', 'P4#ll-so-requirements',
  cons='At least one ServiceDescription in low-latency services; Scope optional; DVB scope URN (P4#ll-so-requirements, P4#ll-service-description, P4#ll-dvb).',
  also=['P4#ll-service-description', 'P4#ll-dvb', 'P4#ll-client', 'P5#ad-if5-media-presentation-requirements'],
  incon='The seed (service-description-latency) and the edition timeline (service-description) described the same element without a common record.', action='Part 13: service-description holds the element, service-description-latency the latency parameters. Direction G: service descriptions to be completed in Part 4.', re=[r'ServiceDescription|[Ss]ervice [Dd]escription'], req=r'ServiceDescription|[Ss]ervice [Dd]escription|Scope')
F('service-description-latency', 'Latency targets (Latency@target, @min, @max, QualityLatency)', C, 'ServiceDescription/Latency', 'present', 'constrained', 'P4#ll-so-requirements',
  cons='Latency@target required; @min and @max optional; client behaviour (P4#ll-so-requirements, P4#ll-client).',
  also=['P4#ll-client', 'P5#ad-if5-media-presentation-requirements'],
  exc='QualityLatency and Latency@referenceId not addressed.', incon='The latency computation (r8 9.X.5 item 4) is an open issue in P4#ll-client: r8 gives two presentation time anchors.',
  action='Part 4 resolves (direction E/G).', re=[r'<b>Latency</b>|[Tt]arget latency'], req=r'[Ll]atency')
F('playback-rate', 'PlaybackRate (catch-up)', C, 'ServiceDescription/PlaybackRate', 'missing', 'supported', 'P4#ll-so-requirements',
  cons='Optional @min/@max; clients stay within the rates (P4#ll-so-requirements, P4#ll-client).', also=['P4#ll-client'], re=[r'PlaybackRate|playback rate'], req=r'[Pp]layback ?[Rr]ate|playback speed')
F('operating-quality', 'OperatingQuality and OperatingBandwidth', C, 'ServiceDescription/OperatingQuality; OperatingBandwidth', 'missing', 'not addressed', '', re=[r'OperatingQuality|OperatingBandwidth'])
F('playback-restrictions', 'PlaybackRestrictions (6th edition)', C, 'ServiceDescription/PlaybackRestrictions', 'present: playback-restrictions (timeline only)', 'not addressed', '', re=[r'PlaybackRestrictions'])
F('resync', 'Resynchronization points (Resync)', C, 'RepresentationBase/Resync', 'present: resync (timeline only)', 'supported', 'P4#ll-resync',
  cons='Recommended for chunked Adaptation Sets and random-access Representations (P4#ll-resync, P4#ll-chunked-as); client use (P4#ll-client).',
  also=['P4#ll-chunked-as', 'P4#ll-client', 'P4#ll-legacy', 'P4#ll-dvb'], re=[r'Resync'], req=r'Resync|[Rr]esynchroni')
F('ll-client', 'Low-latency client behaviour (latency control, joining, bandwidth estimation)', C, '(client behaviour)', 'missing', 'constrained', 'P4#ll-client',
  cons='Client requirements (P4#ll-client); guidelines (P4#ll-client-guidelines, P4#ll-bandwidth).', also=['P4#ll-client-guidelines', 'P4#ll-bandwidth', 'P4#ll-reference-playback'],
  incon='Direction G: low-latency client behaviour to be completed; latency tolerance (r8 item 5a) is open in P4#ll-client.', re=[r'[Ll]ow-[Ll]atency (DASH )?[Cc]lient'], req=r'[Cc]lient')
F('ll-multicast', 'Low-latency DASH over multicast', C, '(delivery)', 'missing', 'not addressed', 'P4#ll-multicast', cons='Placeholder (P4#ll-multicast).', also=['P1#protocols-general'], re=[r'[Mm]ulticast'])
F('fast-switching', 'Fast switching and fast tune-in (L3D, Addressable Resync Representation)', C, '(Adaptation Set type)', 'missing', 'not addressed', 'P4#ll-fast-switching',
  cons='For further study (P4#ll-fast-switching); ARR is a placeholder term (P4#definitions).', also=['P4#definitions'], re=[r'[Ff]ast [Ss]witching|Addressable Resync|L3D'])

# ---------------------------------------------------------------- Profiles and identifiers
C = 'profile'
F('profile-isoff-on-demand', 'ISO BMFF On-Demand profile (urn:mpeg:dash:profile:isoff-on-demand:2011) and extended variant', C, '@profiles', 'missing', 'supported', 'P3#ondemand-profile',
  cons='Indexed Self-Initializing Media Segment, @indexRange, single sidx (P3#ondemand-profile); servers support byte ranges (P1#protocols-server).',
  also=['P1#protocols-server', 'P3#client-operation', 'P3#service-offering'], re=[r'isoff-on-demand|On-Demand profile|on-demand profile'], req=r'On-Demand profile|on-demand profile|Indexed Self')
F('profile-isoff-live', 'ISO BMFF Live profile (urn:mpeg:dash:profile:isoff-live:2011) and extended variant', C, '@profiles', 'missing', 'supported', 'P3#ondemand-live-profile-structures',
  cons='Live-profile Segment structures for on-demand (P3#ondemand-live-profile-structures); live services (P4#live-introduction).', also=['P4#live-introduction'], re=[r'isoff-live|[Ll]ive[- ]profile'])
F('profile-cmaf', 'DASH profiles for CMAF content (urn:mpeg:dash:profile:cmaf:2019, cmaf-extended:2019)', C, '@profiles', 'missing', 'constrained', 'P2#cmaf-structural-model',
  cons='Defines the use of CMAF with DASH (P2#cmaf-structural-model); required for Low-Latency Chunked Adaptation Sets (P4#ll-chunked-as) and IF-5 content (P5#ad-if5-media-presentation-requirements).',
  also=['P4#ll-chunked-as', 'P4#ll-mpd-cmaf', 'P5#ad-if5-media-presentation-requirements', 'P5#ad-if2-content-preparation'], re=[r'profile:cmaf|DASH profile for CMAF|Profile for CMAF'])
F('profile-other-iso', 'Other ISO/IEC 23009-1 profiles (full, main, MPEG-2 TS, advanced linear, list, single-period static)', C, '@profiles', 'present: DVB review table only', 'not addressed', '',
  exc='MPEG-2 TS based profiles are outside the CMAF assumption.', re=[r'isoff-main|mp2t|isoff-broadcast'])
F('profile-dashif-ondemand', 'DASH-IF On-Demand (http://dashif.org/guidelines/dash-if-ondemand)', C, '@profiles', 'missing', 'supported', 'P3#ondemand-profile',
  cons='Historic identifier; status open (P3#ondemand-profile); listed in P1#annex-interoperability-points.', also=['P1#annex-interoperability-points'],
  action='Part 3: decide keep, deprecate or replace (direction F).', re=[r'dash-if-ondemand'])
F('profile-dashif-mixed', 'DASH-IF Mixed On-Demand', C, '@profiles', 'missing', 'supported', 'P3#mixed-on-demand',
  cons='Each Period signals its structure; clients support multi-Period (P3#mixed-on-demand).', also=['P1#annex-interoperability-points', 'P2#multi-period-profile-signalling'],
  incon='P3#mixed-on-demand gives http://dashif.org/guidelines/dash-if-mixed-ondemand; P1#annex-interoperability-points gives http://dashif.org/guidelines/dash-if-mixed. Period-level profile signalling is not schema-valid (direction F).',
  action='Part 3: one identifier, schema-valid signalling (direction F); Part 1 erratum if Part 3 differs.', re=[r'dash-if-mixed'])
F('profile-dashif-low-latency', 'DASH-IF Low-Latency Service Offering (http://www.dashif.org/guidelines/low-latency-live-v5)', C, '@profiles', 'missing', 'supported', 'P4#ll-so-general',
  cons='Signalling recommended; conformance implies P4#ll-so-requirements (P4#ll-so-general).',
  incon='Not listed with the DASH-IF identifiers in Part 1 (P1#annex-interoperability-points, P1#identifier-registry) or the DASH-IF identifier registry; uses the host www.dashif.org, unlike the other DASH-IF identifiers.',
  action='Part 4: confirm the identifier; register it.', re=[r'low-latency-live-v5'])
F('profile-dashif-ad-content', 'DASH-IF Ad content (http://dashif.org/guidelines/dashif-ad-content)', C, '@profiles', 'missing', 'supported', 'P5#ad-if4d-ad-content-storage',
  cons='Annotation of conforming ad content (P5#ad-if4d-ad-content-storage).', re=[r'dashif-ad-content'])
F('profile-dashif-legacy', 'Legacy DASH-IF interoperability points (DASH-AVC/264, simple, main)', C, '@profiles', 'missing', 'excluded', 'P1#annex-interoperability-points',
  cons='Maintained for reference only (P1#annex-interoperability-points); legacy audio points (P8#legacy-interoperability-points).', also=['P8#legacy-interoperability-points'], re=[r'dash264|dash-if-simple|dash-if-main'])
F('profile-gap-free', 'Gap-free interoperability profile', C, '@profiles', 'missing', 'not addressed', '',
  cons='Direction C: a stricter gap-free profile is to be defined, evaluating existing identifiers first.', action='Part 2 (direction C); see handoff.', re=[r'gap-free'])

# ---------------------------------------------------------------- CMAF and media formats
C = 'media'
F('cmaf-container', 'CMAF container mapping (Header, Segment, Fragment, Chunk, Track File)', C, '(DASH profile for CMAF content)', 'missing', 'constrained', 'P2#cmaf-structural-model',
  cons='CMAF is the assumed format; CMAF-compliant tracks where a part or profile requires CMAF (P2#cmaf-structural-model, P2#dashif-media-presentation).',
  exc='See the CMAF exception list (cmaf-exceptions).', also=['P2#dashif-media-presentation', 'P2#cmaf-to-dash-intro', 'P2#mapping-considerations', 'P7#cmaf-track-definition', 'P6#CMAFConstraints'],
  incon='Direction A: CMAF assumed but not universally mandatory, container compliance generally sufficient; P2#cmaf-structural-model still carries the open decision D-P2-08.',
  action='Part 2 implements direction A; Part 13 keeps the exception list.', re=[r'CMAF Header|CMAF Fragment|CMAF track'], req=r'CMAF')
F('cmaf-video-profiles', 'Video CMAF media profiles', C, '(CMAF media profiles)', 'missing', 'supported', 'P7#cmaf-media-profiles',
  cons='Conformance of video tracks to CMAF media profiles recommended; track and switching set constraints (P7#cmaf-media-profiles, P7#cmaf-track-definition, P7#cmaf-switching-set-definition); signalling table (P7#content-requirements).',
  exc=CMAF_X + 'non-CMAF video profiles of IOP v4.3 remain usable (P7#cmaf-media-profiles).',
  incon='P7#cmaf-media-profiles has no list of video media profiles, unlike Parts 8 and 9.', action='Part 7 (published): list the profiles in a later edition.', re=[r'CMAF [Mm]edia [Pp]rofile'])
F('hdr-metadata', 'HDR source metadata and dynamic mapping', C, 'SupplementalProperty cicp; urn:dvb:dash:hdr-dmi', 'missing', 'constrained', 'P7#source-metadata-signalling-for-hdr-video',
  cons='CICP descriptors and the DVB HDR dynamic metadata scheme; capability discovery (P7#video-source-metadata-signalling, P7#signalling-for-presence-of-hdr-dynamic-mapping-information, P7#capability-discovery-for-hdr-metadata).',
  also=['P7#signalling-for-presence-of-hdr-dynamic-mapping-information', 'P7#capability-discovery-for-hdr-metadata'], re=[r'hdr-dmi|HDR'])
F('lcevc', 'MPEG-5 Part 2 LCEVC', C, '(video codec carriage)', 'present: lcevc', 'constrained', 'P7#codec-specific',
  cons='Backward-compatible scalable and non-scalable carriage (P7#LCEVC_BC, P7#LCEVC_NS); playback (P7#playback_LCEVC_BC, P7#playback_LCEVC_NS).',
  also=['P7#LCEVC_BC', 'P7#LCEVC_NS', 'P7#playback_LCEVC_BC', 'P7#playback_LCEVC_NS'],
  incon='Part 13 pointed to the DASH-IF-IOP extension specs/lc-evc although Part 7 now carries the text.', action='Part 13: home is Part 7; the extension is a source.', re=[r'LCEVC'])
F('audio-aac', 'Audio media profiles: MPEG-4 AAC family (caac)', C, '(CMAF media profile)', 'missing', 'supported', 'P8#codecs-heaacv2',
  cons='AAC-LC, HE-AAC, HE-AACv2 stereo and multichannel (P8#media-profiles, P8#codecs-heaacv2, P8#codecs-heaacv2-multichannel).', also=['P8#media-profiles', 'P8#codecs-heaacv2-multichannel'], re=[r'caac|HE-AAC'])
F('audio-dolby', 'Audio media profiles: Enhanced AC-3 and AC-4 (ceac, ca4s, ca4m)', C, '(CMAF media profile)', 'missing', 'supported', 'P8#codecs-dolby',
  cons='P8#media-profiles, P8#codecs-eac3, P8#codecs-ac4, P8#ac4-mpd.', also=['P8#media-profiles', 'P8#codecs-eac3', 'P8#codecs-ac4', 'P8#ac4-mpd'], re=[r'ceac|ca4s|AC-4'])
F('audio-dts', 'Audio media profiles: DTS and DTS-UHD (dts1, dts2, dts3)', C, '(CMAF media profile)', 'missing', 'supported', 'P8#codecs-dts-hd',
  cons='P8#media-profiles, P8#dts-dash, P8#dts-uhd-issues.', also=['P8#media-profiles', 'P8#dts-dash', 'P8#dts-uhd-issues'], re=[r'dts1|DTS-UHD'])
F('audio-mpegh', 'Audio media profiles: MPEG-H 3D Audio (cmhs, cmhm)', C, '(CMAF media profile)', 'missing', 'supported', 'P8#codecs-mpegh-3d',
  cons='P8#media-profiles, P8#mpegh-mpd, P8#mpegh-multi-stream.', also=['P8#media-profiles', 'P8#mpegh-mpd', 'P8#mpegh-multi-stream'], re=[r'cmhs|MPEG-H'])
F('audio-usac', 'Audio media profiles: MPEG-D USAC (casu)', C, '(CMAF media profile)', 'missing', 'supported', 'P8#codecs-mpegd-speech-and-audio',
  cons='P8#media-profiles, P8#usac-dash.', also=['P8#media-profiles', 'P8#usac-dash'], re=[r'casu|USAC'])
F('audio-non-cmaf', 'Additional audio formats of IOP v4.3 (Dolby TrueHD, DTS-HD Lossless, MPEG Surround, MPEG-H mha1/mha2)', C, '(non-CMAF)', 'missing', 'supported', 'P8#media-profiles',
  exc=CMAF_X + 'formats without a CMAF media profile, kept from IOP v4.3 (P8#media-profiles).', re=[r'mlpa|dtsl|MPEG Surround'])
F('multi-audio', 'Multiple audio Adaptation Sets (languages, roles, NGA Preselections)', C, 'AdaptationSet@lang; Role; Preselection', 'present', 'constrained', 'P8#audio-constraints',
  cons='Selection attributes (P8#audio-constraints); Preselections (P8#nga-preselections); client recommendations (P8#client-recommendations).', also=['P8#nga-preselections', 'P8#client-recommendations'], re=[r'Preselection|@lang'])
F('text-imsc1', 'Text media profiles: IMSC1 Text and Image (im1t, im1i)', C, '(CMAF media profile)', 'present: text-tracks', 'constrained', 'P9#text-cmaf-media-profiles',
  cons='stpp.ttml.im1t / im1i; one document per Segment; empty documents during periods of no content (P9#text-cmaf-media-profiles, P9#chunks-and-gaps).', also=['P9#text-tracks', 'P9#chunks-and-gaps'], re=[r'IMSC'])
F('text-webvtt', 'Text media profile: WebVTT (cwvt)', C, '(CMAF media profile)', 'present: text-tracks', 'constrained', 'P9#text-cmaf-media-profiles',
  cons='wvtt in ISO BMFF (P9#text-cmaf-media-profiles).', also=['P9#text-tracks'], re=[r'WebVTT'])
F('text-cea608', 'CTA-608/708 captions in video SEI (ccea)', C, 'Accessibility urn:scte:dash:cc:cea-608:2015', 'missing', 'constrained', 'P9#codecs-cea608',
  cons='Accessibility per SCTE 214-1 (P9#codecs-cea608, P9#video-tracks-general, P7#content-requirements).', also=['P9#video-tracks-general', 'P7#content-requirements'], re=[r'cea-608|CTA 608'])
F('text-standalone', 'Stand-alone (sidecar) text files', C, '(non-CMAF)', 'missing', 'constrained', 'P2#standalone-text-timing',
  cons='Timecodes relative to the Period start; no @presentationTimeOffset (P2#standalone-text-timing).',
  exc=CMAF_X + 'stand-alone IMSC1 or WebVTT files are not CMAF (P2#standalone-text-timing).', also=['P9#scope'],
  incon='P1#part-9-text and P9#scope exclude sidecar files from Part 9, while P2#standalone-text-timing gives them timing rules. Part 9 lists non-CMAF text profiles of IOP v4.3 (P9#text-cmaf-media-profiles).',
  action='Part 2 keeps the rule as a listed CMAF exception (direction A); Part 9 cross-references it.', re=[r'[Ss]tand-alone|sidecar'], req=r'[Ss]tand-alone')
F('text-non-cmaf', 'Non-CMAF text profiles of IOP v4.3', C, '(non-CMAF)', 'missing', 'supported', 'P9#text-cmaf-media-profiles',
  exc=CMAF_X + 'referenced from IOP v4.3 (P9#text-cmaf-media-profiles).', re=[r'non-CMAF text'])
F('thumbnails', 'Thumbnail tracks', C, '(image Adaptation Set)', 'missing', 'not addressed', 'P11#thumbnail-tracks', cons='Placeholder (P11#thumbnail-tracks).', also=['P1#part-11-additional'],
  exc='Thumbnail tiles of IOP v4.3 are image Segments, not CMAF tracks.', re=[r'[Tt]humbnail'])

# ---------------------------------------------------------------- Content protection
C = 'cp'
F('content-protection', 'Content protection signalling (ContentProtection)', C, 'RepresentationBase/ContentProtection', 'present: content-protection', 'constrained', 'P6#MPDConstraints',
  cons='mp4protection descriptor and DRM system descriptors on the Adaptation Set level (P6#SignalingContent, P6#SignalingDRM).', also=['P6#SignalingContent', 'P6#SignalingDRM', 'P4#ll-client', 'P5#ad-if9-reference-playback-decryption'], re=[r'ContentProtection'])
F('mpd-level-content-protection', 'MPD- and Period-level ContentProtection with @ref and @refId', C, 'MPD/ContentProtection; ContentProtection@ref; @refId', 'present: mpd-content-protection (timeline only)', 'excluded', 'P6#SignalingDRM',
  cons='Descriptors are defined on the Adaptation Set level (P6#SignalingContent, P6#SignalingDRM), which excludes the later-edition MPD- and Period-level form.', also=['P6#SignalingContent'],
  action='Part 6: state whether the referencing mechanism is permitted (next edition).', re=[r'@refId|@ref\b'])
F('cenc-schemes', 'Common Encryption schemes cenc and cbcs', C, 'ContentProtection@value; schm', 'missing', 'constrained', 'P6#Encryption',
  cons='cenc or cbcs; one scheme and one key per Adaptation Set (P6#Encryption).', re=[r'cbcs'])
F('default-kid', 'cenc:default_KID', C, 'ContentProtection@cenc:default_KID', 'missing', 'constrained', 'P6#SignalingContent',
  cons='Present unless overridden in sgpd; byte order (P6#SignalingContent); breaks Period connectivity when changed (P2#period-connectivity-general).', also=['P2#period-connectivity-general', 'P2#period-splitting-general'], re=[r'default_KID'])
F('pssh', 'pssh in the MPD and in Segments', C, 'cenc:pssh; moov/pssh; moof/pssh', 'missing', 'constrained', 'P6#DataConstraints',
  cons='pssh recommended in the MPD rather than in Initialization Segments; moof/pssh for state updates (P6#DataConstraints).', also=['P6#Data'], re=[r'pssh'])
F('dashif-cps-extensions', 'DASH-IF content protection extensions (dashif:Laurl, Authzurl, Certurl)', C, 'https://dashif.org/CPS', 'missing', 'supported', 'P6#Schema',
  cons='P6#LAURL, P6#AUTHURL, P6#CERTURL, P6#SignalingDRM; schema in P6#XMLSchema.', also=['P6#LAURL', 'P6#AUTHURL', 'P6#CERTURL', 'P6#SignalingDRM', 'P6#XMLSchema'], re=[r'Laurl|Authzurl|Certurl'])
F('robustness', 'ContentProtection@robustness', C, 'ContentProtection@robustness', 'present: output-protection (timeline only)', 'supported', 'P6#SignalingDRM',
  cons='Robustness level per DRM system (P6#SignalingDRM, P6#Compliances).', also=['P6#Compliances'], re=[r'robustness'])
F('output-protection', 'OutputProtection (HDCP)', C, 'RepresentationBase/OutputProtection', 'present: output-protection (timeline only)', 'supported', 'P6#SignalingHDCP',
  cons='urn:mpeg:dash:output-protection:hdcp:2020 with the minimum HDCP version (P6#SignalingHDCP).', re=[r'OutputProtection|output-protection'])
F('clear-key', 'W3C Clear Key', C, 'ContentProtection urn:uuid:e2719d58-...', 'missing', 'constrained', 'P6#ClearKey',
  cons='System ID and @value ClearKey1.0, Laurl with licenseType (P6#ClearKey).', re=[r'Clear Key|ClearKey'])
F('key-rotation', 'Key rotation and periodic re-authorization', C, '(Period boundaries; sgpd)', 'missing', 'supported', 'P6#KeyRotation',
  cons='Manifest-based (new Period) and inband (sgpd) rotation, key hierarchy (P6#KeyRotationManifest, P6#KeyRotationInband, P6#KeyRotationHierarchy).',
  also=['P6#KeyRotationManifest', 'P6#KeyRotationInband', 'P6#KeyRotationHierarchy', 'P2#period-splitting-general'], re=[r'[Kk]ey rotation'])
F('eccp', 'Enhanced Clear Key Content Protection (ECCP)', C, '(DASH-IF scheme)', 'missing', 'supported', 'P6#ECCP',
  cons='P6#ECCPConstraintsDASH, P6#ECCPConstraintsProtection, P6#ECCPClient.', also=['P6#ECCPConstraintsDASH', 'P6#ECCPClient'], re=[r'ECCP'])
F('https', 'HTTPS delivery', C, '(transport)', 'missing', 'supported', 'P6#HTTPS',
  cons='P6#HTTPS; P1#protocols-general.', also=['P1#protocols-general', 'P1#protocols-middleboxes'], re=[r'HTTPS'])
F('multi-key', 'Multi-key encryption across switching sets (6th edition)', C, '(later edition)', 'present: DVB review table only', 'not addressed', '', re=[r'[Mm]ulti-key'])

# ---------------------------------------------------------------- Events and timed metadata
C = 'events'
F('mpd-events', 'MPD events (EventStream, Event)', C, 'Period/EventStream', 'missing', 'constrained', 'P10#mpd-events',
  cons='P10#mpd-events-general, P10#mpd-events-authoring-guidelines; update constraints (P10#mpd-events-update-constraints).',
  also=['P10#mpd-events-general', 'P10#mpd-events-update-constraints', 'P5#ad-if3-scte35-opportunity-signalling', 'P2#mpd-updates'], re=[r'EventStream\b|MPD event'])
F('inband-emsg-events', 'Inband events (emsg, InbandEventStream)', C, 'RepresentationBase/InbandEventStream; emsg', 'present', 'constrained', 'P10#inband-event-authoring',
  cons='P10#inband-general, P10#inband-authoring-guidelines; placement in chunked Segments (P4#ll-chunked-as).',
  also=['P10#inband-general', 'P4#ll-chunked-as', 'P4#live-segment-based-requirements', 'P5#ad-if3-scte35-opportunity-signalling'],
  incon='Part 13 omitted Part 4 (MPD validity expiry, emsg placement in chunked Segments).', re=[r'emsg|InbandEventStream|DASHEventMessageBox'])
F('event-processing-model', 'Event and timed metadata client processing model', C, '(client reference model)', 'missing', 'constrained', 'P10#client-processing',
  cons='Clients conform to the ISO/IEC 23009-1 event processing model, one subclause optional (P10#client-processing).', re=[r'processing model|[Cc]lient processing'])
F('dash-event-schemes', 'DASH event schemes (event:2012, callback:2015, ttfn:2016)', C, 'EventStream@schemeIdUri', 'missing', 'constrained', 'P10#dash-events-support',
  cons='Client support required for the three schemes (P10#dash-events-support); callback in ad insertion (P5#ad-if6-dash-callback-event).', also=['P5#ad-if6-dash-callback-event', 'P4#live-segment-based-requirements'], re=[r'event:callback|event:ttfn|event:2012'])
F('timed-metadata', 'Timed metadata tracks', C, '(metadata Representation)', 'missing', 'constrained', 'P10#timed-metadata',
  cons='P10#timed-metadata-general, P10#timed-metadata-signalling.', also=['P10#timed-metadata-signalling', 'P11#specific-metadata-tracks'],
  incon='P11#specific-metadata-tracks asks for a split between Parts 10 and 11.', re=[r'[Tt]imed [Mm]etadata'])
F('external-event-schemes', 'Externally defined event schemes (SCTE-35 and others)', C, 'EventStream@schemeIdUri', 'missing', 'supported', 'P10#external-event-schemes',
  cons='Registry (P10#external-event-schemes); SCTE-35 (P5#ad-if3-scte35-opportunity-signalling).', also=['P5#ad-if3-scte35-opportunity-signalling'], re=[r'scte35|SCTE-35'])
F('alternative-media-presentation', 'Alternative MPD insertion and replacement events (6th edition)', C, 'Event/InsertPresentation; ReplacePresentation', 'present: alternative-media-presentation (timeline only)', 'not addressed', '',
  cons='Part 5 says that signals for server-guided ad insertion are under study (P5#ad-if5-mpd-proxy-guidelines).', also=['P5#ad-if5-mpd-proxy-guidelines', 'P5#ad-architectures'], re=[r'InsertPresentation|ReplacePresentation|SGAI'])

# ---------------------------------------------------------------- Ad insertion
C = 'ad'
F('ad-insertion-ssai', 'Server-side ad insertion (Period-based)', C, '(multi-Period)', 'missing', 'constrained', 'P5#ad-if5-mpd-segments',
  cons='IF-5 MPD requirements and MPD proxy operation (P5#ad-if5-media-presentation-requirements, P5#ad-if5-mpd-proxy-guidelines); ad content format (P5#ad-if4d-ad-content-storage).',
  also=['P5#ad-if5-media-presentation-requirements', 'P5#ad-if5-mpd-proxy-guidelines', 'P5#ad-if4d-ad-content-storage', 'P2#period-timing-general'], re=[r'SSAI|server-side'])
F('ad-insertion-sgai', 'Server-guided ad insertion', C, '(multi-Period; events)', 'missing', 'not addressed', 'P5#ad-architectures', cons='Architecture only; signals under study (P5#ad-if5-mpd-proxy-guidelines).', also=['P5#ad-if5-mpd-proxy-guidelines'], re=[r'SGAI|server-guided'])
F('ad-url-parameters', 'Ad decisioning via URL parameters', C, 'Annex I URL parameters', 'missing', 'supported', 'P5#ad-if7a-decisioning-url-parameters',
  cons='P5#ad-if7a-decisioning-url-parameters, P5#ad-if7b-conditioning-url-parameters.', also=['P5#ad-if7b-conditioning-url-parameters'], re=[r'URL [Pp]arameter'])

# ---------------------------------------------------------------- Delivery, HTTP, reporting
C = 'delivery'
F('base-url', 'BaseURL (multiple CDNs, reference resolution)', C, 'BaseURL', 'missing', 'supported', 'P2#locations',
  cons='Deterministic reference resolution; several BaseURLs for redundancy (P2#locations, P2#mpd).', also=['P2#mpd', 'P5#ad-if5-media-presentation-requirements', 'P2#indexed-addressing'], re=[r'<b>BaseURL</b>|BaseURL'])
F('base-url-byte-range', 'BaseURL@byteRange (byte ranges as query)', C, 'BaseURL@byteRange', 'missing', 'supported', 'P1#protocols-server',
  cons='Servers and clients can use the Annex E syntax (P1#protocols-server, P1#protocols-client).', also=['P1#protocols-client'], re=[r'byteRange'])
F('base-url-service-location', 'BaseURL@serviceLocation and @rangeAccess', C, 'BaseURL@serviceLocation; @rangeAccess', 'missing', 'not addressed', '', re=[r'serviceLocation|rangeAccess'])
F('http-byte-ranges', 'HTTP byte-range requests', C, '(HTTP)', 'missing', 'constrained', 'P1#protocols-client',
  cons='Client support of partial GET required; server support required for on-demand profile content (P1#protocols-server, P1#protocols-client).', also=['P1#protocols-server', 'P3#client-operation'], re=[r'partial GET|byte range'])
F('http-status', 'HTTP status and error handling', C, '(HTTP)', 'missing', 'constrained', 'P1#protocols-client',
  cons='Reaction to status codes per ISO/IEC 23009-1 (P1#protocols-client); conditional GET for MPD refreshes (P4#live-mpd-refreshes).', also=['P4#live-mpd-refreshes'], re=[r'status and error|conditional GET'])
F('chunked-transfer', 'HTTP chunked transfer for low latency', C, '(HTTP)', 'missing (was part of cmaf-chunked-delivery)', 'supported', 'P4#ll-packager',
  cons='Packager operation and bandwidth estimation (P4#ll-packager, P4#ll-bandwidth).', also=['P4#ll-bandwidth'], re=[r'[Cc]hunked [Tt]ransfer'])
F('request-params', 'URL query and header parameters (RequestParam, Annex I UrlQueryInfo)', C, 'RequestParam; up:UrlQueryInfo; ExtHttpHeaderInfo', 'present: request-params (timeline only)', 'not addressed', '',
  cons='Used for ad decisioning only (P5#ad-if7a-decisioning-url-parameters).', also=['P5#ad-if7a-decisioning-url-parameters', 'P1#part-11-additional'],
  incon='P1#part-11-additional says Part 11 covers query and token mechanisms; P11#scope does not list them.', action='Part 11: add the topic or Part 1 erratum.', re=[r'RequestParam|UrlQueryInfo|[Qq]uery and [Tt]oken'])
F('cmcd', 'Common Media Client Data (CMCD), including ServiceDescription ClientDataReporting', C, 'ServiceDescription/ClientDataReporting; CMCDParameters', 'wrong: home given as Part 12, which has no CMCD text', 'not addressed', '',
  cons='Only the DASH-IF-IOP extension specs/cmcd.', action='Part 13 corrected (no IOPv5 home).', re=[r'CMCD|Common Media Client Data'])
F('content-steering', 'Content Steering', C, 'MPD/ContentSteering; BaseURL@serviceLocation', 'wrong: home given as Part 12, which has no Content Steering text', 'not addressed', '',
  cons='Only the DASH-IF-IOP extension specs/content-steering.', action='Part 13 corrected (no IOPv5 home).', re=[r'Content Steering|ContentSteering'])
F('varsub', 'MPD Variable Substitution', C, '(DASH-IF-IOP extension)', 'missing (extension list only)', 'not addressed', '', cons='Only the DASH-IF-IOP extension specs/varsub.', re=[r'[Vv]ariable [Ss]ubstitution'])
F('mpd-chaining', 'MPD chaining and ImportedMPD', C, 'Period/ImportedMPD; MPD chaining descriptor', 'present: DVB review note only', 'not addressed', '', re=[r'ImportedMPD|MPD chaining'])

# ---------------------------------------------------------------- later-edition structures without IOP home
C = 'later'
F('ari-tracks', 'Addressable Resource Index (ARI) tracks', C, '(6th edition)', 'present: DVB review table only', 'not addressed', '', re=[r'ARI'])
F('nonlinear-playback', 'Nonlinear playback (interactive storylines)', C, '(6th edition)', 'present: DVB review table only', 'not addressed', '', re=[r'[Nn]onlinear'])
F('edrap-esr', 'Main and External Stream Representations (EDRAP/ESR)', C, '(6th edition)', 'present: edrap-esr (timeline only)', 'not addressed', '', re=[r'EDRAP'])


# Anchors whose requirements all belong to the feature (for requirement and check tracing).
OWN_ALL = {
 'explicit-addressing':['P2#explicit-addressing'], 'simple-addressing':['P2#simple-addressing'], 'indexed-addressing':['P2#indexed-addressing','P3#ondemand-profile'],
 'addressing-modes':['P2#segment-information-general','P3#segment-information-derivation','P4#live-segment-derivation'], 'period-connectivity':['P2#period-connectivity-general','P2#segment-overlap-period-connectivity'],
 'period-continuity':['P2#period-continuity'], 'period-boundary-samples':['P2#samples-on-period-boundaries'], 'clock-drift':['P2#clock-drift-general','P2#clock-drift-workarounds'],
 'timescale-limits':['P2#timescale-constraints'], 'xml-durations':['P2#xml-duration-constraints'], 'utc-timing':['P2#clock-sync','P4#live-sync-service','P4#live-sync-client','P4#live-sync-background'],
 'availability-window':['P4#availability-window','P4#live-timing-model'], 'time-shift-buffer':['P4#time-shift-buffer'], 'mpd-suggested-presentation-delay':['P4#presentation-delay'],
 'mpd-refresh':['P4#live-mpd-refreshes','P4#live-mpd-snapshot-validity'], 'end-of-live':['P4#live-mpd-end'], 'live-to-vod':['P4#live-to-vod'],
 'segment-based-mpd-updates':['P4#live-segment-based-requirements'], 'll-segment-adaptation-set':['P4#ll-segment-as'], 'cmaf-chunked-delivery':['P4#ll-chunked-as'],
 'resync':['P4#ll-resync'], 'll-client':['P4#ll-client','P4#ll-client-guidelines-general'], 'mpd-static':['P2#static-services','P3#common-mpd-requirements'],
 'mpd-updates':['P2#mpd-updates','P4#live-updates-requirements','P4#live-mpd-add-content','P4#live-mpd-remove-content','P4#live-updates-preliminaries'],
 'segment-gaps':['P2#gap-handling'], 'missing-content-segments':['P2#segment-loss-handling'], 'text-standalone':['P2#standalone-text-timing'], 'subsegments':['P2#subsegment-information'],
 'bandwidth':['P2#bandwidth-signalling'], 'necessary-segment-references':['P2#necessary-references-static','P2#necessary-references-dynamic'],
 'mpd-timeline':['P2#timing-model-general','P2#mpd-timeline'], 'sample-timeline':['P2#timing-sampletimeline','P2#segment-time-mapping'],
 'producer-reference-time':['P4#ll-prft','P4#ll-adaptation-set'], 'low-latency-live':['P4#ll-so-general','P4#ll-legacy','P4#ll-dvb','P4#ll-definitions'],
 'service-description':['P4#ll-service-description'], 'profile-isoff-on-demand':['P3#ondemand-profile','P3#service-offering','P3#client-operation'],
 'profile-isoff-live':['P3#ondemand-live-profile-structures'], 'profile-dashif-mixed':['P3#mixed-on-demand'], 'profile-dashif-low-latency':['P4#ll-so-general'],
 'dynamic-mpd-live':['P2#dynamic-services','P4#live-overview','P4#live-segment-derivation'], 'period-timing':['P2#period-timing-general','P2#first-last-period-timing','P3#period-timing','P4#live-period-timing'],
 'multi-period':['P2#good-multi-period','P2#multi-period-profile-signalling'], 'live-client-join':['P4#live-client-joining','P4#live-client-general'],
 'live-robustness':[], 'period-splitting':['P2#period-splitting-general','P2#how-to-split','P2#non-equal-length-tracks-general','P2#cutting-strategy','P2#padding-strategy','P2#period-splitting-strategy','P2#mixed-strategy','P2#strategy-selection'], 'cmaf-container':['P2#cmaf-structural-model','P2#mapping-considerations','P2#cmaf-to-dash-intro','P2#dashif-media-presentation'],
 'mpd-descriptors':['P2#content-annotation'], 'base-url':['P2#locations','P2#mpd'], 'adaptation-set-structure':['P2#representation-general'],
}

# Features whose exception concerns CMAF but whose exception text names more than CMAF.
CMAF_ALSO = {
    'cmaf-chunked-delivery': 'Legacy low-latency chunked Adaptation Sets need not conform to the DASH profile for CMAF content (P4#ll-legacy).',
    'profile-other-iso': 'MPEG-2 TS based profiles are outside the CMAF assumption.',
    'profile-dashif-legacy': 'The legacy interoperability points predate CMAF (P1#annex-interoperability-points).',
    'thumbnails': 'Thumbnail tiles of IOP v4.3 are image Segments, not CMAF tracks (to be migrated to P11#thumbnail-tracks).',
}


# ---------------------------------------------------------------------------
# Engine: everything below derives from the records above and the sources.
# ---------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]
CSV_OUT = ROOT / 'docs/editor-candidate/feature-inventory-review.csv'
INC_OUT = ROOT / 'specs/part13-feature-inventory/02-inventory-tables.inc.md'

CATEGORIES = [
    ('mpd', 'MPD and presentation'),
    ('period', 'Periods and multi-Period content'),
    ('as', 'Adaptation Sets, Representations and descriptors'),
    ('seg', 'Segment information and addressing'),
    ('timing', 'Timing and clock synchronization'),
    ('live', 'Live services and MPD updates'),
    ('ll', 'Low-latency services'),
    ('profile', 'Profiles and DASH-IF identifiers'),
    ('media', 'CMAF and media formats'),
    ('cp', 'Content protection'),
    ('events', 'Events and timed metadata'),
    ('ad', 'Ad insertion'),
    ('delivery', 'Delivery, HTTP and client reporting'),
    ('later', 'Later-edition features without IOP text'),
]
STATUSES = ['supported', 'constrained', 'excluded', 'not addressed']
SLUG = {1: 'part01-overview', 2: 'part02-core-cmaf', 3: 'part03-on-demand', 4: 'part04-live-low-latency',
        5: 'part05-ad-insertion', 6: 'part06-content-protection', 7: 'part07-video', 8: 'part08-audio',
        9: 'part09-text', 10: 'part10-events', 11: 'part11-additional-technologies',
        12: 'part12-conformance-reference-tools'}
BASE = 'https://dashif.org/Guidelines/iop-v5/'
REF = re.compile(r'P(\d+)#([A-Za-z0-9_\-]+)')
HEAD = re.compile(r'^#+\s+(.*?)\s*#*\s*\{#([^}]+)\}')
HHTML = re.compile(r'<h[1-6][^>]*\bid="([^"]+)"')
# Anchors that are not evidence of feature coverage (front matter, examples, histories).
STOP = {'change-history', 'open-issues', 'normative-references', 'informative-references', 'doc-references',
        'references_local', 'abbreviations', 'symbols-abbreviations', 'symbols', 'exec_summary', 'intro', 'terms',
        'terms-definitions', 'definitions', 'ECCPExample', 'll-ffmpeg-examples', 'll-ffmpeg-config',
        'll-livesim2-config', 'contributing-wd', 'issue-reporting', 'part5-executive-summary', 'overview', 'scope',
        'Scope', 'Abbreviations', 'Terms'}


def built_files():
    """Included source files of every part, in build order, as Bikeshed sees them."""
    out = {}
    for bs in sorted((ROOT / 'specs').glob('part*/part*.bs')):
        part = int(bs.parent.name[4:6])
        incs = re.findall(r'^path:\s*(\S+)', bs.read_text(encoding='utf-8'), re.M)
        out[part] = [bs.parent / i for i in incs if (bs.parent / i).exists()]
    return out


def source_lines():
    lines = {}
    for part, files in built_files().items():
        if part == 13:
            continue
        acc = []
        for f in files:
            anchor = None
            in_example = False
            for ln in f.read_text(encoding='utf-8').splitlines():
                # Example code (fenced blocks, xmp and pre) is not evidence of coverage.
                st = ln.strip()
                if st.startswith('```'):
                    in_example = not in_example
                    continue
                if re.match(r'<(xmp|pre)\b', st) and not re.search(r'</(xmp|pre)>', st) and 'class=include' not in st:
                    in_example = True
                    continue
                if in_example:
                    if re.search(r'</(xmp|pre)>', st):
                        in_example = False
                    continue
                m = HEAD.match(ln)
                if m:
                    anchor = m.group(2)
                else:
                    m2 = HHTML.search(ln)
                    if m2:
                        anchor = m2.group(1)
                acc.append((anchor, ln))
        lines[part] = acc
    return lines


def refs_of(f):
    out = []
    txt = ' '.join([f['owner'], f['cons'], f['exc'], f['incon'], ' '.join(f['also'])])
    for p, a in REF.findall(txt):
        r = (int(p), a)
        if r not in out:
            out.append(r)
    return out


def parse_ref(s):
    p, a = s.split('#')
    return int(p[1:]), a


def analyse():
    lines = source_lines()
    anchors = {p: {a for a, _ in L if a} for p, L in lines.items()}
    errors = []
    seen = collections.Counter(f['id'] for f in FEATURES)
    errors += [f'duplicate feature id {k}' for k, v in seen.items() if v > 1]
    for f in FEATURES:
        if f['status'] not in STATUSES:
            errors.append(f"{f['id']}: unknown status {f['status']}")
        if f['cat'] not in dict(CATEGORIES):
            errors.append(f"{f['id']}: unknown category {f['cat']}")
        for p, a in refs_of(f):
            if a not in anchors.get(p, set()):
                errors.append(f"{f['id']}: P{p}#{a} is not an anchor of the built Part {p}")
    for fid, lst in OWN_ALL.items():
        if fid not in seen:
            errors.append(f'OWN_ALL names unknown feature {fid}')
    req = {}
    for p in (2, 3, 4):
        y = yaml.safe_load((ROOT / f'docs/reconciliation/part0{p}/requirements.yaml').read_text(encoding='utf-8'))
        for r in y['requirements']:
            req[r['id']] = (p, r.get('anchor'), r.get('text') or '')
    cat = collections.defaultdict(list)
    with open(ROOT / 'docs/reconciliation/part12/check-catalogue.csv', encoding='utf-8') as fh:
        for row in csv.DictReader(fh):
            cat[row['requirement_id']].append(row)
    for f in FEATURES:
        rx_list = [re.compile(r) for r in f['re']]
        hits = {}
        for p, L in lines.items():
            for a, ln in L:
                if a and any(r.search(ln) for r in rx_list):
                    hits.setdefault(p, [])
                    if a not in hits[p]:
                        hits[p].append(a)
        own = {parse_ref(f['owner'])} if f['owner'] else set()
        cov = [r for r in refs_of(f) if r not in own]
        for p, al in sorted(hits.items()):
            if p == 12:
                continue
            for a in al:
                if a not in STOP and (p, a) not in own and (p, a) not in cov:
                    cov.append((p, a))
        f['_cov'] = sorted(cov)
        f['_p12map'] = [a for a in hits.get(12, []) if a.startswith('tools-part')]
        rx = re.compile(f['req'] or '|'.join(f['re']))
        refset = {r for r in refs_of(f) if r[0] in (2, 3, 4)}
        allset = {parse_ref(x) for x in OWN_ALL.get(f['id'], [])}
        reqs, stm, codes = [], [], set()
        for rid, (p, a, t) in req.items():
            if (p, a) in allset or ((p, a) in refset and rx.search(t)):
                reqs.append(rid)
                for row in cat.get(rid, []):
                    stm.append((row['proposed_statement_id'], row['coverage'], row['agreement_status']))
                    codes.update(row['validator_code'].split())
        f['_reqs'], f['_stm'], f['_codes'] = reqs, stm, sorted(codes)
    return errors, req


def csv_rows():
    rows = []
    for f in FEATURES:
        c = collections.Counter(s[1] for s in f['_stm'])
        rows.append({
            'feature_id': f['id'], 'feature': f['name'], 'category': dict(CATEGORIES)[f['cat']],
            'iso_23009_1_structure': f['iso'], 'part13_entry': f['p13'], 'iop_support_status': f['status'],
            'owning_part': f['owner'] or 'none', 'interoperability_constraints': f['cons'],
            'exceptions': f['exc'],
            'coverage_other_parts': '; '.join(f'P{p}#{a}' for p, a in f['_cov']),
            'requirement_ids': ' '.join(f['_reqs']),
            'part12_statement_ids': ' '.join(s[0] for s in f['_stm']),
            'part12_coverage': ', '.join(f'{k} {v}' for k, v in sorted(c.items())),
            'part12_mapping_sections': ' '.join(f'P12#{a}' for a in f['_p12map']),
            'local_validator_codes': ' '.join(f['_codes']),
            'inconsistencies': f['incon'], 'proposed_action': f['action']})
    return rows


def csv_text():
    buf = io.StringIO()
    rows = csv_rows()
    w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()), lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


# ----------------------------------------------------------------- Part 13 text
def esc(s):
    return html.escape(s, quote=False).replace('_', '&#95;')


def link(p, a):
    return f'<a href="{BASE}{SLUG[p]}.html#{a}">P{p}#{esc(a)}</a>'


def linkify(text):
    out, pos = [], 0
    for m in REF.finditer(text):
        out.append(esc(text[pos:m.start()]))
        out.append(link(int(m.group(1)), m.group(2)))
        pos = m.end()
    out.append(esc(text[pos:]))
    return ''.join(out)


def p12_cell(f):
    if not f['_stm']:
        return '&mdash;'
    c = collections.Counter(s[1] for s in f['_stm'])
    parts = [f'{c[k]} {k}' for k in ('covered', 'partial', 'missing', 'out-of-scope') if c[k]]
    return f"{len(f['_stm'])} ({', '.join(parts)})"


def inc_text():
    L = []
    w = L.append
    w('<!-- Generated by docs/editor-candidate/feature-inventory-review.py from its feature records. Do not edit by hand. -->')
    w('')
    w('# Feature inventory # {#feature-inventory}')
    w('')
    w('This clause lists each DASH feature with its IOP v5 support status, its owning part and the anchor of '
      'the clause that states the constraints. It reflects the sources of the editor\'s candidate at commit '
      '`bc76d78`. The same records, with requirement identifiers, Part 12 check identifiers and validator '
      'codes, are in `docs/editor-candidate/feature-inventory-review.csv`. A link of the form P2#anchor '
      'points to the clause with that anchor in Part 2.')
    w('')
    total = collections.Counter((f['cat'], f['status']) for f in FEATURES)
    w('<table class="data" id="table-feature-status-summary">')
    w('  <caption>Features by category and IOP v5 support status.</caption>')
    w('  <thead><tr><th>Category' + ''.join(f'<th>{s}' for s in STATUSES) + '<th>Total')
    w('  <tbody>')
    for c, label in CATEGORIES:
        n = [total[(c, s)] for s in STATUSES]
        w(f'    <tr><td><a href="#inventory-{c}">{esc(label)}</a>' + ''.join(f'<td>{x}' for x in n) + f'<td>{sum(n)}')
    n = [sum(total[(c, s)] for c, _ in CATEGORIES) for s in STATUSES]
    w('    <tr><td><b>All</b>' + ''.join(f'<td><b>{x}</b>' for x in n) + f'<td><b>{sum(n)}</b>')
    w('</table>')
    w('')
    for c, label in CATEGORIES:
        fs = [f for f in FEATURES if f['cat'] == c]
        w(f'## {label} ## {{#inventory-{c}}}')
        w('')
        w('<table class="data">')
        w(f'  <caption>{esc(label)}.</caption>')
        w('  <thead><tr><th>Feature ID<th>Feature<th>Status<th>Home<th>Constraints and exceptions<th>Also in<th>Part 12 checks')
        w('  <tbody>')
        for f in fs:
            home = linkify(f['owner']) if f['owner'] else 'none'
            ce = linkify(f['cons'])
            if f['exc']:
                ce += ('<br>' if ce else '') + '<i>Exception:</i> ' + linkify(f['exc'])
            also = ', '.join(link(p, a) for p, a in f['_cov'] if p not in (12, 13)) or '&mdash;'
            w(f'    <tr id="feature-{f["id"]}"><td><code>{f["id"]}</code><td>{esc(f["name"])}<td>{f["status"]}'
              f'<td>{home}<td>{ce or "&mdash;"}<td>{also}<td>{p12_cell(f)}')
        w('</table>')
        w('')
    w('# CMAF exceptions # {#cmaf-exceptions}')
    w('')
    w('CMAF is the assumed media format of IOP v5, but it is not mandatory everywhere. CMAF container compliance '
      'is generally sufficient; media-specific constraints and explicitly identified media profile requirements '
      'still apply. The following features are used without CMAF, or with CMAF only in part.')
    w('')
    w('<table class="data" id="table-cmaf-exceptions">')
    w('  <caption>Features that are not CMAF or only partly CMAF.</caption>')
    w('  <thead><tr><th>Feature ID<th>Exception<th>Stated in')
    w('  <tbody>')
    for f in FEATURES:
        if f['exc'].startswith(CMAF_X) or f['id'] in CMAF_ALSO:
            text = f['exc'][len(CMAF_X):] if f['exc'].startswith(CMAF_X) else CMAF_ALSO[f['id']]
            where = linkify(f['owner']) if f['owner'] else 'none'
            w(f'    <tr><td><a href="#feature-{f["id"]}"><code>{f["id"]}</code></a><td>{linkify(text)}<td>{where}')
    w('</table>')
    w('')
    w('# Cross-part inconsistencies # {#cross-part-inconsistencies}')
    w('')
    w('The review found the following inconsistencies between parts, or between a part and the editor '
      'directions of 2026-12-24. They are recorded here until the owning parts are corrected; '
      '`docs/editor-candidate/handoff-p13.md` assigns each one to a part.')
    w('')
    w('<table class="data" id="table-cross-part-inconsistencies">')
    w('  <caption>Cross-part inconsistencies found by the review.</caption>')
    w('  <thead><tr><th>Feature ID<th>Inconsistency<th>Proposed action')
    w('  <tbody>')
    for f in FEATURES:
        if f['incon']:
            w(f'    <tr><td><a href="#feature-{f["id"]}"><code>{f["id"]}</code></a><td>{linkify(f["incon"])}<td>{linkify(f["action"]) or "&mdash;"}')
    w('</table>')
    w('')
    return '\n'.join(L)


def summary(req):
    cnt = collections.Counter(f['status'] for f in FEATURES)
    own = collections.Counter((f['owner'].split('#')[0] if f['owner'] else 'none') for f in FEATURES)
    p13 = collections.Counter(f['p13'].split(':')[0].split(' ')[0] for f in FEATURES)
    used = set()
    for f in FEATURES:
        used.update(f['_reqs'])
    stm = set()
    for f in FEATURES:
        stm.update(s[0] for s in f['_stm'])
    print('features', len(FEATURES))
    print('status', dict(cnt))
    print('owner', dict(sorted(own.items(), key=lambda kv: (kv[0] == 'none', int(kv[0][1:]) if kv[0] != 'none' else 0))))
    print('part13 entry', dict(p13))
    print('cmaf exceptions', sum(1 for f in FEATURES if f['exc'].startswith(CMAF_X) or f['id'] in CMAF_ALSO))
    print('inconsistencies', sum(1 for f in FEATURES if f['incon']))
    print('with P12 checks', sum(1 for f in FEATURES if f['_stm']), 'distinct checks', len(stm))
    print('requirements P2-P4 traced', len(used & set(req)), 'of', len(req))
    print('features without coverage outside home', sum(1 for f in FEATURES if not f['_cov']))
    nocheck = [f['id'] for f in FEATURES if f['owner'][:3] in ('P2#', 'P3#', 'P4#') and not f['_stm']]
    print('P2-P4 homed features without a P12 check', len(nocheck), ' '.join(nocheck))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check', action='store_true', help='fail if the generated files are not up to date')
    ap.add_argument('--summary', action='store_true', help='print counts')
    args = ap.parse_args()
    errors, req = analyse()
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    outputs = {CSV_OUT: csv_text(), INC_OUT: inc_text() + '\n'}
    if args.check:
        stale = [str(p.relative_to(ROOT)) for p, t in outputs.items()
                 if not p.exists() or p.read_text(encoding='utf-8') != t]
        if stale:
            print('out of date: ' + ', '.join(stale), file=sys.stderr)
            return 1
    else:
        for p, t in outputs.items():
            p.write_text(t, encoding='utf-8', newline='\n')
    if args.summary:
        summary(req)
    return 0


if __name__ == '__main__':
    sys.exit(main())
