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
def F(id, name, cat, iso, p13, status, owner, cons='', exc='', also=(), incon='', action='', re=(), req=None,
      res='', new=False, disp='', ext='', target='', why=''):
    """One feature record.

    incon: inconsistency that is still open at the current sources, with the conflicting anchors;
    new: True if it was found in this pass (not in the review of bc76d78);
    res: inconsistency of the review of bc76d78 that the revised parts resolve, with the resolving anchor;
    disp: assignment (part, external, unsupported, future; default part when a home is given);
    ext: the external specification (external); target: the target part and work item (future);
    why: one-line rationale (unsupported, future).
    """
    FEATURES.append(dict(id=id, name=name, cat=cat, iso=iso, p13=p13, status=status, owner=owner,
                         cons=cons, exc=exc, also=list(also), incon=incon, action=action,
                         re=list(re), req=req, res=res, new=new,
                         disp=disp, ext=ext, target=target, why=why, c10=[]))

CMAF_X = 'CMAF exception: '

# ---------------------------------------------------------------- MPD and presentation
C = 'mpd'
F('mpd-static', 'Static presentation (MPD@type="static")', C, 'MPD@type', 'missing', 'constrained', 'P2#static-services',
  cons='No MPD@minimumUpdatePeriod; duration determinable from the MPD; MPD@timeShiftBufferDepth and MPD@suggestedPresentationDelay recommended absent; MPD@availabilityStartTime permitted (P2#static-services). First Period starts at 0; the last Period duration is given by Period@duration, MPD@mediaPresentationDuration or both (P2#first-last-period-timing). On-demand services add only differences (P3#common-mpd-requirements, P3#period-timing).',
  also=['P3#common-mpd-requirements', 'P3#period-timing', 'P3#live-to-ondemand', 'P4#live-to-vod'],
  res='P3#common-mpd-requirements and P2#first-last-period-timing now agree: the last Period duration is given by Period@duration, MPD@mediaPresentationDuration or both, and Part 3 restates the Part 2 rule only by reference.',
  re=[r'type="static"|@type="static"|<code><b>MPD</b>@type</code> <span class=modal-keyword>shall</span> be `static`'], req=r'static')
F('dynamic-mpd-live', 'Dynamic presentation (MPD@type="dynamic")', C, 'MPD@type', 'present', 'constrained', 'P4#live-so-requirements',
  cons='MPD@availabilityStartTime and MPD@publishTime present; MPD@minimumUpdatePeriod when the end is unknown; a dynamic MPD without updates and without a known end is not supported (P4#live-so-requirements). First Period starts at or after 0 (P2#first-last-period-timing, referenced by P4#live-period-timing).',
  also=['P2#dynamic-services', 'P2#first-last-period-timing', 'P4#live-overview', 'P4#live-period-timing', 'P4#live-segment-derivation'],
  res='P4#live-period-timing now references P2#first-last-period-timing instead of restating it.',
  re=[r'type="dynamic"|`dynamic`'], req=r'dynamic')
F('mpd-profiles', 'Profile signalling (@profiles on MPD, Adaptation Set, Representation)', C, 'MPD@profiles; RepresentationBase@profiles', 'missing', 'constrained', 'P2#multi-period-profile-signalling',
  cons='Identifiers in MPD@profiles or in the @profiles of the Adaptation Sets or Representations to which they apply; no Period@profiles (P2#multi-period-profile-signalling). DASH-IF identifiers (P1#interoperability-points); profiles in use: P3#ondemand-profile, P3#mixed-on-demand, P4#ll-so-general, P2#gap-free-constraints, P5#ad-if5-media-presentation-requirements.',
  also=['P1#interoperability-points', 'P1#identifier-types-23009', 'P3#mixed-on-demand', 'P3#ondemand-profile'],
  res='P3#mixed-on-demand now signals the profile on each Adaptation Set or Representation (schema-valid), as P2#multi-period-profile-signalling specifies; Period@profiles is no longer used.',
  re=[r'@profiles'], req=r'@profiles|profile')
F('mpd-availability-start-time', 'MPD@availabilityStartTime', C, 'MPD@availabilityStartTime', 'missing', 'constrained', 'P4#live-so-requirements',
  cons='Required for dynamic presentations; wall-clock anchor of the MPD timeline (P4#live-so-requirements); effective value with LeapSecondInformation (P2#dynamic-services); does not change in MPD updates (P4#live-mpd-update-constraints); permitted in static MPDs (P2#static-services, P3#common-mpd-requirements).',
  also=['P2#timing-model-general', 'P2#dynamic-services', 'P2#static-services', 'P3#common-mpd-requirements', 'P4#live-sync-service', 'P4#live-mpd-update-constraints'], re=[r'availabilityStartTime'], req=r'availabilityStartTime')
F('mpd-availability-end-time', 'MPD@availabilityEndTime', C, 'MPD@availabilityEndTime', 'missing', 'supported', 'P4#availability-window',
  cons='Informative note only: no Segment is available after it (P4#availability-window).', re=[r'availabilityEndTime'])
F('mpd-publish-time', 'MPD@publishTime', C, 'MPD@publishTime', 'missing', 'constrained', 'P4#live-so-requirements',
  cons='Present in dynamic MPDs (P4#live-so-requirements); updated whenever the MPD content changes (P2#mpd-updates).',
  also=['P2#mpd-updates', 'P4#live-updates-requirements'],
  res='P4#live-so-requirements now states presence only and references P2#mpd-updates for the update rule.',
  re=[r'publishTime'], req=r'publishTime')
F('mpd-media-presentation-duration', 'MPD@mediaPresentationDuration', C, 'MPD@mediaPresentationDuration', 'missing', 'constrained', 'P2#first-last-period-timing',
  cons='Optional; if present it matches the end of the last Period and can give the duration of the last Period of a static MPD; clients add up the Period durations, taking the last from MPD@mediaPresentationDuration when Period@duration is absent (P2#first-last-period-timing). When both are present they agree (P4#live-to-vod-offering).',
  also=['P3#common-mpd-requirements', 'P3#ondemand-profile-mpd', 'P4#live-segment-derivation', 'P4#live-to-vod-offering'],
  res='P2#first-last-period-timing now permits Period@duration, MPD@mediaPresentationDuration or both for the last static Period, which P3#common-mpd-requirements and P4#live-segment-derivation follow; P4#live-to-vod-offering no longer gives MPD@mediaPresentationDuration precedence.',
  re=[r'mediaPresentationDuration'], req=r'mediaPresentationDuration')
F('mpd-minimum-update-period', 'MPD@minimumUpdatePeriod (MPD validity)', C, 'MPD@minimumUpdatePeriod', 'missing', 'constrained', 'P4#live-mpd-snapshot-validity',
  cons='Absent in static MPDs (P2#static-services); present in dynamic MPDs whose end is unknown (P4#live-so-requirements); defines the MPD validity duration; 0 means no validity after retrieval; removed at end of live (P4#live-mpd-snapshot-validity, P4#live-updates-requirements, P4#live-mpd-end).',
  also=['P2#static-services', 'P2#mpd-updates', 'P3#common-mpd-requirements', 'P4#live-so-requirements', 'P4#live-updates-requirements', 'P4#live-mpd-end', 'P5#ad-if5-mpd-proxy-guidelines'],
  re=[r'minimumUpdatePeriod'], req=r'minimumUpdatePeriod')
F('mpd-min-buffer-time', 'MPD@minBufferTime', C, 'MPD@minBufferTime; Period@minBufferTime', 'missing', 'supported', 'P2#bandwidth-signalling',
  cons='Used as ISO/IEC 23009-1 defines it, with @bandwidth; IOP adds no interpretation (P2#bandwidth-signalling); present in DASH-IF On-Demand Profile content (P3#ondemand-profile-mpd); does not control the presentation delay (P4#presentation-delay).',
  also=['P3#ondemand-profile-mpd', 'P4#presentation-delay'], re=[r'minBufferTime'])
F('mpd-time-shift-buffer-depth', 'MPD@timeShiftBufferDepth (time shift buffer)', C, 'MPD@timeShiftBufferDepth; BaseURL@timeShiftBufferDepth; SegmentBase@timeShiftBufferDepth', 'missing', 'constrained', 'P4#time-shift-buffer',
  cons='Defines the time shift buffer; clients do not present Segments entirely outside it; no seeking outside Periods (P4#time-shift-buffer). Same effective value for every Representation of an Adaptation Set (P4#availability-window). Recommended absent in static MPDs (P2#static-services).',
  exc='Part 4 uses only MPD@timeShiftBufferDepth; the element-level attributes of later editions are not used (P4#availability-window).',
  also=['P2#static-services', 'P2#segment-availability-general', 'P3#common-mpd-requirements', 'P4#availability-window', 'P4#live-client-joining'],
  re=[r'timeShiftBufferDepth'], req=r'timeShiftBufferDepth')
F('mpd-suggested-presentation-delay', 'MPD@suggestedPresentationDelay (presentation delay)', C, 'MPD@suggestedPresentationDelay', 'missing', 'constrained', 'P4#presentation-delay',
  cons='Clients calculate a presentation delay and are recommended to use the signalled value; the service does not signal a value that leaves no usable time shift buffer (P4#presentation-delay). Recommended absent in static MPDs (P2#static-services).',
  also=['P2#static-services', 'P3#common-mpd-requirements', 'P4#live-client-joining'], re=[r'suggestedPresentationDelay'], req=r'suggestedPresentationDelay')
F('mpd-max-segment-duration', 'MPD@maxSegmentDuration and MPD@maxSubsegmentDuration', C, 'MPD@maxSegmentDuration; MPD@maxSubsegmentDuration', 'missing', 'constrained', 'P2#segment-durations',
  cons='If present, no Media Segment is longer than MPD@maxSegmentDuration (P2#segment-durations).',
  exc='MPD@maxSubsegmentDuration is not addressed.', re=[r'maxSegmentDuration|maxSubsegmentDuration'], req=r'maxSegmentDuration')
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
  cons='Consecutive, non-overlapping Periods; Periods are self-contained; zero-duration Periods are not allowed and are ignored by clients (P2#period-timing-general); first and last Period (P2#first-last-period-timing); start determinable and consistent in multi-Period on-demand content (P3#service-offering); Period@start and Period@duration do not change in MPD updates (P4#live-mpd-update-constraints).',
  also=['P2#first-last-period-timing', 'P3#period-timing', 'P3#service-offering', 'P4#live-period-timing', 'P4#live-segment-derivation', 'P4#live-mpd-update-constraints', 'P5#ad-if5-media-presentation-requirements'],
  res='P2#first-last-period-timing now lets a static MPD give the last Period duration by MPD@mediaPresentationDuration alone, so the IF-5 rule of P5#ad-if5-media-presentation-requirements (no Period@duration on main-content Periods) no longer conflicts with Part 2.',
  re=[r'Period</b>@start|Period</b>@duration'], req=r'Period@(start|duration)|Period.*duration|Period</b>@start')
F('multi-period', 'Multi-Period presentations', C, 'MPD/Period (several)', 'missing', 'supported', 'P2#good-multi-period',
  cons='Reasons for and rules on several Periods (P2#period-timing-general, P2#good-multi-period); Periods start and end at any point (P2#period-splitting); mixed on-demand Periods (P3#mixed-on-demand); Periods added by MPD updates (P4#live-period-timing).',
  also=['P3#mixed-on-demand', 'P3#service-offering', 'P4#live-so-requirements', 'P4#live-period-timing', 'P5#ad-if5-media-presentation-requirements', 'P6#KeyRotationManifest'],
  re=[r'[Mm]ulti-Period'], req=r'[Mm]ulti-Period|Periods')
F('period-id', 'Period@id', C, 'Period@id', 'missing', 'constrained', 'P2#period-connectivity-general',
  cons='Referenced by the period-connectivity and period-continuity descriptors (P2#period-connectivity-general); does not change in MPD updates and identifies Periods for clients (P4#live-mpd-update-constraints); unique ids for inserted Periods (P5#ad-if5-media-presentation-requirements).',
  also=['P4#live-mpd-update-constraints', 'P5#ad-if5-media-presentation-requirements'], re=[r'Period@id|Period</b>@id'], req=r'Period</b>@id|Period@id|`@id`')
F('period-zero-duration', 'Zero-duration Periods', C, 'Period@duration="PT0S"', 'missing', 'excluded', 'P2#period-timing-general',
  cons='Periods with a duration of zero are not allowed; clients ignore such Periods (P2#period-timing-general).', re=[r'duration of zero'], req=r'duration of zero')
F('period-connectivity', 'Period connectivity (urn:mpeg:dash:period-connectivity:2015)', C, 'SupplementalProperty period-connectivity', 'missing', 'supported', 'P2#period-connectivity-general',
  cons='Signalled with the descriptor and matching Adaptation Set and Representation ids; not signalled if the Representation sets differ (P2#period-connectivity-general). Clients do not present an overlapping Segment twice (P2#segment-overlap-period-connectivity).',
  also=['P2#segment-overlap-period-connectivity', 'P2#how-to-split', 'P5#ad-if5-mpd-proxy-guidelines'], re=[r'period-connectivity|period-connected'], req=r'connect')
F('period-continuity', 'Period continuity (urn:mpeg:dash:period-continuity:2015)', C, 'SupplementalProperty period-continuity', 'missing', 'constrained', 'P2#period-continuity',
  cons='Only if the boundary samples start and end exactly on the Period boundary; not together with connectivity on the same Representation; clients treat it as connectivity (P2#period-continuity).',
  also=['P5#ad-if5-mpd-proxy-guidelines'], re=[r'period-continuity|[Cc]ontinuity'], req=r'continuity|[Cc]ontinuous')
F('period-boundary-samples', 'Samples and Segments on Period boundaries', C, '(timing model)', 'missing', 'constrained', 'P2#samples-on-period-boundaries',
  cons='Segments need not align with Period boundaries; clients present only the samples within the Period; no decoding-dependency restriction beyond self-contained Periods, SAP signalling and period connectivity or continuity (P2#samples-on-period-boundaries). Ad content: P5#ad-if5-mpd-segments-general.',
  res='The decodability rule PC-P2-05 (P2-R158) is retired; P2#samples-on-period-boundaries now states that no decoding-dependency restriction is added (direction C).',
  re=[r'Period boundar'], req=r'Period boundar|overlaps the Period|outside the Period')
F('period-splitting', 'Period splitting and tracks of unequal length', C, '(timing model)', 'missing', 'supported', 'P2#period-splitting',
  cons='Informative: split at any point, MPD-only change, constrained only by the derived coverage, addressing and connectivity rules; cutting, padding or splitting for unequal tracks (P2#how-to-split, P2#non-equal-length-tracks). Periods added in live services follow the same rules (P4#live-period-timing).',
  also=['P2#non-equal-length-tracks', 'P4#live-period-timing', 'P5#ad-if5-mpd-proxy-guidelines'],
  res='P2#period-splitting is informative and derives its constraints from the agreed documents and live2vod (D-P2-06); no blanket random-access restriction.',
  re=[r'[Ss]plit'], req=r'[Ss]plit')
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
  also=['P5#ad-if2-content-preparation'], res='Error of the earlier Part 13 (no IOP home given), corrected in Part 13 revision 0.2.', re=[r'InitializationSet|initializationSetRef'])

# ---------------------------------------------------------------- Adaptation Set, Representation, descriptors
C = 'as'
F('adaptation-set-structure', 'Adaptation Set as CMAF Switching Set (one media type per Adaptation Set)', C, 'AdaptationSet', 'missing', 'constrained', 'P2#mapping-considerations',
  cons='A CMAF Switching Set maps to one Adaptation Set; Representations share the sample timeline and use compatible decoder configurations (P2#mapping-considerations, P2#timing-sampletimeline, P2#representation-general). Media-specific constraints in P7#cmaf-switching-set-definition, P8#audio-constraints, P9#text-tracks.',
  also=['P2#cmaf-to-dash-intro', 'P7#cmaf-switching-set-definition', 'P8#audio-constraints', 'P9#text-tracks', 'P6#Encryption'], re=[r'Switching Set|switching set'], req=r'[Ss]witching [Ss]et|Adaptation Set')
F('content-component', 'Multiplexed Representations (ContentComponent)', C, 'AdaptationSet/ContentComponent', 'missing', 'excluded', 'P2#cmaf-exceptions',
  cons='ContentComponent is not used, in any addressing mode; each Representation carries one CMAF track (P2#cmaf-exceptions); the corresponding rule for CMAF track files (P2#indexed-addressing).',
  also=['P2#indexed-addressing', 'P2#segment-information-general', 'P4#live-introduction'],
  res='P2#cmaf-exceptions now states the exclusion for all addressing modes.',
  re=[r'ContentComponent|multiplexed'], req=r'multiplexed|ContentComponent')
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
  cons='@startWithSAP is 1 if present for audio (P8#audio-constraints); @subsegmentAlignment true and @subsegmentStartsWithSAP 1 or 2 for the DASH-IF On-Demand Profile (P3#ondemand-profile); alignment follows CMAF switching sets (P2#mapping-considerations).',
  also=['P2#mapping-considerations', 'P3#ondemand-profile', 'P5#ad-if1-packager-ingest', 'P10#timed-metadata-signalling'],
  action='Part 2: state the alignment signalling for CMAF switching sets once (direction A); not done in revision 0.4.', re=[r'startWithSAP|segmentAlignment|subsegmentStartsWithSAP|subsegmentAlignment'], req=r'SAP|[Aa]lignment')
F('group', 'AdaptationSet@group', C, 'AdaptationSet@group', 'missing', 'not addressed', '', exc='Appears only in Part 6 examples.', re=[r'group="'])
F('switching-signalling', 'Switching and RandomAccess elements', C, 'RepresentationBase/Switching; RepresentationBase/RandomAccess', 'present: switching-signalling, random-access-signalling (timeline only)', 'not addressed', '', re=[r'<b>Switching</b>|RandomAccess'])
F('adaptation-set-switching', 'Adaptation Set switching (urn:mpeg:dash:adaptation-set-switching:2016)', C, 'SupplementalProperty adaptation-set-switching', 'missing', 'constrained', 'P6#Encryption',
  cons='Representations with different content keys go into different Adaptation Sets, which can be linked by the descriptor (P6#Encryption).', also=['P6#SignalingHDCP'], re=[r'adaptation-set-switching'])
F('container-profiles', 'Container and segment profile signalling (@containerProfiles, @segmentProfiles)', C, 'RepresentationBase@containerProfiles; @segmentProfiles', 'present: container-profiles (timeline only)', 'constrained', 'P4#ll-segment-as',
  cons='@segmentProfiles carries smds for single-moof Segments (P4#ll-segment-as) and lmsg for the last Segment (P4#live-mpd-last-segment); @containerProfiles not addressed.', also=['P4#live-mpd-last-segment'], re=[r'containerProfiles|segmentProfiles'], req=r'segmentProfiles')
F('trick-mode-attributes', 'Trick-mode signalling (@maxPlayoutRate, @codingDependency, @maximumSAPPeriod, @scanType)', C, 'RepresentationBase@maxPlayoutRate etc.', 'missing', 'not addressed', 'P11#trick-mode',
  cons='Placeholder only (P11#trick-mode); Part 3 adds no trick-mode requirement and refers to Part 11 (P3#seeking-trick-modes).', also=['P3#seeking-trick-modes', 'P4#live-to-vod-client'],
  res='P3#seeking-trick-modes now refers to P11#trick-mode and has no trick-mode rule; the ownership question was removed from the open issues of Part 3 (a clause that revision 0.5 removes).',
  action='Part 11 (unrevised draft): specify trick modes.', re=[r'[Tt]rick'])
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
  cons='Only the three modes of Part 2; one mode per Adaptation Set; period-connected Representations keep the mode (P2#segment-information-general); one kind of segment information per Representation and at most one SegmentTimeline (P2#segment-information-inheritance); segment list computation (P2#segment-list-computation). Parts 3 and 4 refer to Part 2 (P3#segment-information-derivation, P3#ondemand-live-profile-structures, P4#live-segment-derivation).',
  also=['P2#segment-information-inheritance', 'P2#segment-list-computation', 'P3#segment-information-derivation', 'P3#ondemand-live-profile-structures', 'P4#live-so-requirements', 'P4#live-segment-derivation', 'P4#ll-adaptation-set', 'P5#ad-if4d-ad-content-storage'],
  res='P3#segment-information-derivation and P3#ondemand-live-profile-structures now refer to Part 2; P4#live-segment-derivation keeps only the live (wall-clock) derivation with references to P2#explicit-addressing and P2#gap-handling.',
  re=[r'[Aa]ddressing mode'], req=r'addressing mode|SegmentBase|SegmentTemplate')
F('indexed-addressing', 'Indexed addressing (SegmentBase with @indexRange)', C, 'SegmentBase@indexRange; SegmentBase/Initialization@range', 'missing', 'constrained', 'P2#indexed-addressing',
  cons='One CMAF track file per Representation; BaseURL, @indexRange and @timescale present; Initialization@range; no Initialization@sourceURL (P2#indexed-addressing); single sidx with recommended field values (P2#index-segment-structure). DASH-IF On-Demand Profile: one Segment, the field values required (P3#ondemand-profile, P3#ondemand-profile-mpd).',
  also=['P2#index-segment-structure', 'P2#indexed-period-start', 'P3#ondemand-profile', 'P3#ondemand-profile-mpd', 'P3#service-offering', 'P3#client-operation', 'P5#ad-if4d-ad-content-storage'], re=[r'SegmentBase|[Ii]ndexed addressing|indexRange'], req=r'SegmentBase|indexRange|[Ii]ndexed|sidx|Segment Index')
F('explicit-addressing', 'Explicit addressing (SegmentTemplate with SegmentTimeline)', C, 'SegmentTemplate/SegmentTimeline', 'imprecise: segmenttimeline-time', 'constrained', 'P2#explicit-addressing',
  cons='@media and @initialization present; $Time$ or $Number$; S@t, S@d, S@r; negative S@r only on the last S; no @duration, S@n or @eptDelta; restricted MPD updates (P2#explicit-addressing); signalled gaps permitted (P2#signalled-gaps). Low latency: $Number$ or $Time$ with SegmentTimeline (P4#ll-adaptation-set).',
  also=['P2#explicit-period-start', 'P2#signalled-gaps', 'P3#segment-information-derivation', 'P4#live-segment-derivation', 'P4#ll-adaptation-set', 'P4#live-mpd-remove-content'],
  res='P4#ll-adaptation-set now requires $Number$ or $Time$ (P4-R101, "or"), as P2#explicit-addressing does; gaps are permitted when signalled (P2#signalled-gaps), which P3#segment-information-derivation and P4#live-segment-derivation reference. Whether both identifiers can be combined is an open question (P2#template-variables), not a contradiction.',
  re=[r'SegmentTimeline'], req=r'SegmentTimeline|S@|`S`')
F('simple-addressing', 'Simple addressing (SegmentTemplate with @duration)', C, 'SegmentTemplate@duration', 'imprecise: segmenttemplate-number', 'constrained', 'P2#simple-addressing',
  cons='@media and @initialization present; $Time$ or $Number$ ($Number$ recommended, P2#template-variables); @eptDelta present if not zero; Segments at Period start and end contain the boundary samples (P2#simple-addressing); deviation of either edge at most 50 % of the nominal duration (P2#simple-addressing-inaccuracy). Low latency: $Number$ only (P4#ll-adaptation-set).',
  also=['P2#simple-addressing-inaccuracy', 'P2#simple-period-start', 'P2#simple-to-explicit', 'P3#ondemand-live-profile-structures', 'P4#live-so-requirements', 'P4#ll-adaptation-set', 'P4#ll-dvb'],
  res='Error of the earlier Part 13 (the feature was named after $Number$, which both template modes use), corrected in Part 13 revision 0.2.', re=[r'[Ss]imple addressing|SegmentTemplate</b>@duration'], req=r'[Ss]imple addressing|@duration')
F('segment-list', 'SegmentList addressing', C, 'SegmentList; SegmentURL', 'missing', 'excluded', 'P2#segment-list',
  cons='The SegmentList element is not used (P2#segment-list, P2#forbidden-techniques); not allowed in DASH-IF ad content (P5#ad-if4d-ad-content-storage).',
  exc='DVB-DASH also excludes Period.SegmentList (informative notes P2#segment-information-general, P2#segment-list).',
  also=['P2#segment-information-general', 'P2#forbidden-techniques', 'P3#segment-information-derivation', 'P5#ad-if2-content-preparation', 'P5#ad-if4d-ad-content-storage'],
  res='P2#segment-list now forbids SegmentList explicitly and P2#forbidden-techniques lists it.',
  re=[r'SegmentList'], req=r'SegmentList')
F('template-variables', 'Template identifiers ($RepresentationID$, $Number$, $Time$, $Bandwidth$, $SubNumber$, format tags)', C, 'SegmentTemplate@media; @initialization; @index', 'missing', 'constrained', 'P2#template-variables',
  cons='Identifiers and format tags listed; at least one of $Time$ and $Number$ in @media; neither in @initialization; $Number$ recommended with simple addressing (P2#template-variables). Low latency: $Number$, or $Number$ or $Time$ with SegmentTimeline (P4#ll-adaptation-set).',
  exc='$SubNumber$ is not used (P2#segment-addressing-features). Combining $Time$ and $Number$ in one template is an open question (Issue in P2#template-variables).',
  also=['P2#explicit-addressing', 'P2#simple-addressing', 'P2#segment-list-computation', 'P2#segment-addressing-features', 'P4#ll-adaptation-set', 'P4#live-to-vod-offering'],
  res='P2#template-variables lists all identifiers and their status; P4#ll-adaptation-set requires $Number$ or $Time$ instead of both.',
  re=[r'\$Number\$|\$Time\$|\$RepresentationID\$|\$Bandwidth\$|\$SubNumber\$'], req=r'\$Number\$|\$Time\$|template')
F('start-number', '@startNumber and @endNumber', C, 'MultipleSegmentBase@startNumber; @endNumber', 'missing', 'constrained', 'P2#explicit-addressing',
  cons='@startNumber default 1; segment numbers continuous; MPD updates can increment it (P2#explicit-addressing).',
  exc='@endNumber is not used (P2#segment-addressing-features); the end of a live Representation is signalled otherwise (P4#live-mpd-last-segment).',
  also=['P2#simple-addressing', 'P2#segment-list-computation', 'P2#segment-addressing-features', 'P4#live-mpd-last-segment'], re=[r'startNumber|endNumber'], req=r'startNumber')
F('timescale', '@timescale', C, 'SegmentBase@timescale', 'missing', 'constrained', 'P2#timing-sampletimeline',
  cons='Present in the MPD; matches sidx and mdhd for indexed addressing (P2#timing-sampletimeline, P2#indexed-addressing); values below 2^53 (P2#timescale-constraints).',
  also=['P2#indexed-addressing', 'P2#timescale-constraints', 'P4#ll-chunked-as'], re=[r'@timescale'], req=r'timescale')
F('presentation-time-offset', '@presentationTimeOffset', C, 'SegmentBase@presentationTimeOffset', 'missing', 'supported', 'P2#timing-sampletimeline',
  cons='Maps the sample timeline to the Period start (P2#timing-sampletimeline, P2#segment-time-mapping); not used with stand-alone text (P2#standalone-text-timing); ProducerReferenceTime@presentationTime recommended equal to it (P2#producer-reference-time); set to the earliest presentation time when a live service is converted (P2#static-services, P4#live-to-vod-offering).',
  also=['P2#timing-model-general', 'P2#segment-time-mapping', 'P2#standalone-text-timing', 'P2#producer-reference-time', 'P2#static-services', 'P3#live-to-ondemand', 'P4#live-to-vod-offering', 'P4#ll-legacy', 'P10#mpd-events-general', 'P5#ad-if2-content-preparation'],
  re=[r'presentationTimeOffset'], req=r'presentationTimeOffset')
F('ept-delta', '@eptDelta', C, 'SegmentBase@eptDelta', 'missing', 'constrained', 'P2#simple-addressing',
  cons='Required if not zero with simple addressing; not present with explicit addressing (P2#simple-addressing, P2#explicit-addressing); affects the $Time$ value (P2#template-variables); absent in ad content (P5#ad-if4d-ad-content-storage).',
  also=['P2#explicit-addressing', 'P2#template-variables', 'P5#ad-if2-content-preparation', 'P5#ad-if4d-ad-content-storage'], re=[r'eptDelta'], req=r'eptDelta')
F('pd-delta', '@pdDelta', C, 'SegmentBase@pdDelta', 'missing', 'constrained', 'P5#ad-if4d-ad-content-storage',
  cons='Non-negative, non-video tracks in ad content (P5#ad-if4d-ad-content-storage); set by the MPD proxy on early termination (P5#ad-if5-mpd-proxy-guidelines). Not used outside the parts that permit it; distinct from the excluded @presentationDuration (P2#segment-addressing-features).',
  also=['P2#segment-addressing-features', 'P5#ad-if5-mpd-proxy-guidelines'],
  res='P2#segment-addressing-features now lists @pdDelta as a later-edition feature that is used only where another part permits it, names Part 5 as that part, and distinguishes it from @presentationDuration.',
  re=[r'pdDelta'], req=r'pdDelta')
F('presentation-duration', '@presentationDuration', C, 'SegmentBase@presentationDuration', 'missing', 'excluded', 'P2#forbidden-techniques',
  cons='Not allowed (P2#forbidden-techniques).', re=[r'presentationDuration'], req=r'presentationDuration')
F('index-range-exact', '@indexRangeExact and RepresentationIndex', C, 'SegmentBase@indexRangeExact; SegmentBase/RepresentationIndex', 'missing', 'not addressed', '', re=[r'indexRangeExact|RepresentationIndex'])
F('segment-timeline-extensions', 'SegmentTimeline extensions of later editions (S@k, S@p, Pattern, @ssp, @pE)', C, 'SegmentTimeline/Pattern; S@k; S@p', 'present: duration-patterns (timeline only)', 'excluded', 'P2#segment-addressing-features',
  cons='@k, S@p and Pattern are not used unless another part permits them; no part does (P2#segment-addressing-features).',
  re=[r'S@k|S@p|<b>Pattern'], req=r'Pattern|@k|S@p|later edition')
F('segment-sequences', 'Segment Sequences (SegmentSequenceProperties, $SubNumber$)', C, 'RepresentationBase/SegmentSequenceProperties; @endSubNumber', 'present: segment-sequences (timeline only)', 'excluded', 'P2#segment-addressing-features',
  cons='$SubNumber$ and @endSubNumber are not used (P2#segment-addressing-features); placeholder definition (P4#definitions).', also=['P4#definitions'], re=[r'Segment Sequence|SegmentSequence|SubNumber'])
F('failover-content', 'FailoverContent', C, 'SegmentBase/FailoverContent', 'present: failover-content (timeline only)', 'not addressed', '', re=[r'FailoverContent|[Ff]ailover [Cc]ontent'])
F('missing-content-segments', 'Missing content segments', C, '(Segment format)', 'missing', 'excluded', 'P2#segment-loss-handling',
  cons='Not allowed in published Periods; new Period, replacement content or, with explicit addressing, a signalled gap instead (P2#segment-loss-handling, P2#forbidden-techniques); clients handle a Segment that cannot be retrieved like a signalled gap (P2#gap-client-behaviour).',
  also=['P2#forbidden-techniques', 'P2#gap-client-behaviour', 'P2#signalled-gaps', 'P4#live-robust-encoder-failure'],
  res='Direction C is implemented: missing media and timeline advancement are handled by client behaviour (P2#gap-client-behaviour); P2#segment-loss-handling keeps the prohibition of missing segments and distinguishes signalled gaps.',
  re=[r'[Mm]issing content|[Mm]issing segment'], req=r'[Mm]issing')
F('segment-gaps', 'Gaps in the segment references', C, '(SegmentTimeline)', 'missing', 'constrained', 'P2#signalled-gaps',
  cons='Gaps permitted only when signalled in a SegmentTimeline (explicit addressing); no overlaps (P2#signalled-gaps); client behaviour (P2#gap-client-behaviour); forbidden in the gap-free constraint set (P2#gap-free-constraints). Live and on-demand services refer to Part 2 (P3#period-timing, P4#live-segment-derivation, P4#live-to-vod-client).',
  also=['P2#gap-client-behaviour', 'P2#gap-free-constraints', 'P2#necessary-references-static', 'P2#necessary-references-dynamic', 'P3#period-timing', 'P3#segment-information-derivation', 'P3#live-to-ondemand', 'P4#live-segment-derivation', 'P4#live-to-vod-client', 'P9#chunks-and-gaps'],
  res='P2#signalled-gaps now permits signalled gaps (direction C, D-P2-03), which Parts 3 and 4 reference (P3#segment-information-derivation, P4#live-segment-derivation); status changed from excluded to constrained.',
  re=[r'\bgaps?\b'], req=r'\bgaps?\b|overlapping')
F('subsegments', 'Subsegments and Segment Index (sidx)', C, 'sidx; @indexRange', 'missing', 'constrained', 'P2#subsegment-information',
  cons='Consistent with media and addressing (P2#subsegment-information); single sidx (P2#index-segment-structure); every subsegment referenced, field values required, for the DASH-IF On-Demand Profile (P3#ondemand-profile).',
  also=['P2#index-segment-structure', 'P3#ondemand-profile', 'P3#client-operation', 'P3#seeking-trick-modes'], re=[r'sidx|[Ss]ubsegment'], req=r'sidx|[Ss]ubsegment')

# ---------------------------------------------------------------- Timing and clock
C = 'timing'
F('mpd-timeline', 'MPD timeline and Period timing model', C, '(timing model)', 'missing', 'supported', 'P2#mpd-timeline',
  cons='Four timing domains (P2#timing-model-general); MPD timeline (P2#mpd-timeline); Part 2 incorporates the DASH-IF Timing Model with listed differences (P2#timing-model-differences).', also=['P2#timing-model-general', 'P2#timing-model-differences', 'P4#live-segment-derivation'],
  re=[r'MPD timeline'], req=r'MPD timeline')
F('sample-timeline', 'Sample timeline and media-time mapping', C, '(timing model)', 'missing', 'constrained', 'P2#timing-sampletimeline',
  cons='Same sample timeline for all Representations of an Adaptation Set (P2#timing-sampletimeline); time mapping (P2#segment-time-mapping).',
  also=['P2#segment-time-mapping', 'P3#segment-information-derivation'], re=[r'sample timeline'], req=r'sample timeline')
F('necessary-segment-references', 'Coverage of Periods by segment references', C, '(timing model)', 'missing', 'constrained', 'P2#timing-segment-references',
  cons='Static: the whole Period; dynamic: the part within the time shift buffer during the MPD validity; signalled gaps excepted (P2#necessary-references-static, P2#necessary-references-dynamic); no unnecessary references (P2#unnecessary-segment-references).',
  also=['P2#necessary-references-static', 'P2#necessary-references-dynamic', 'P2#unnecessary-segment-references', 'P3#period-timing'],
  res='P3#period-timing now references P2#necessary-references-static instead of restating it.', re=[r'cover the entire|enough media segments|enough Media'], req=r'enough|unnecessary segment')
F('clock-drift', 'Clock drift', C, '(timing model)', 'missing', 'constrained', 'P2#no-clock-drift',
  cons='No content with clock drift; packager workarounds (P2#clock-drift-general, P2#clock-drift-workarounds).', re=[r'[Cc]lock drift'], req=r'drift')
F('timescale-limits', 'Large timescales and time values (2^53 - 1)', C, '(timing model)', 'missing', 'constrained', 'P2#timescale-constraints',
  cons='No time value above 2^53 - 1 (P2#timescale-constraints).', re=[r'2<sup>53'], req=r'2\^?53|253')
F('xml-durations', 'xs:duration values', C, 'xs:duration attributes', 'missing', 'constrained', 'P2#xml-duration-constraints',
  cons='Fixed-size units; no years or months; seconds recommended (P2#xml-duration-constraints).', re=[r'xs:duration'], req=r'xs:duration')
F('utc-timing', 'Clock synchronization (UTCTiming)', C, 'MPD/UTCTiming', 'present: utc-timing', 'constrained', 'P2#clock-sync',
  cons='Dynamic MPDs include UTCTiming with a permitted scheme; order is preference; clients synchronise and use no default time source (P2#clock-sync). Part 4 also requires it for a static MPD with MPD@availabilityStartTime (P4#live-sync-service); low latency: millisecond-accurate schemes only (P4#ll-so-requirements).',
  also=['P4#live-time-sync', 'P4#live-sync-service', 'P4#live-sync-client', 'P4#ll-so-requirements', 'P4#live-client-joining'],
  incon='P2#clock-sync states that Part 4 recommends a UTCTiming element in a static MPD with MPD@availabilityStartTime; P4#live-sync-service requires it. P3#live-to-ondemand lets a converted on-demand MPD keep MPD@availabilityStartTime without saying whether UTCTiming is then required.',
  new=True, action='Part 2: say "Part 4 requires" (or Part 4 lowers its rule to a recommendation); Part 3: state whether a converted static MPD with MPD@availabilityStartTime falls under P4#live-sync-service.',
  res='P4#live-sync-service now requires UTCTiming with the scheme list of P2#clock-sync, and P4#live-sync-client no longer falls back to the system clock (D-P2-02, direction E).',
  re=[r'UTCTiming'], req=r'UTCTiming')
F('utc-scheme-http-xsdate', 'UTCTiming scheme urn:mpeg:dash:utc:http-xsdate:2014', C, 'UTCTiming@schemeIdUri', 'missing', 'supported', 'P2#clock-sync',
  cons='Permitted; also for low latency (P2#clock-sync, P4#ll-so-requirements).', also=['P4#live-sync-service', 'P4#ll-so-requirements'], re=[r'http-xsdate'])
F('utc-scheme-http-iso', 'UTCTiming scheme urn:mpeg:dash:utc:http-iso:2014', C, 'UTCTiming@schemeIdUri', 'missing', 'supported', 'P2#clock-sync',
  cons='Permitted; also for low latency (P2#clock-sync, P4#ll-so-requirements).', also=['P4#live-sync-service', 'P4#ll-so-requirements'], re=[r'http-iso'])
F('utc-scheme-http-head', 'UTCTiming scheme urn:mpeg:dash:utc:http-head:2014', C, 'UTCTiming@schemeIdUri', 'missing', 'constrained', 'P2#clock-sync',
  cons='Permitted, but not in low-latency services (P2#clock-sync, P4#ll-so-requirements); depends on the Date header, which caches can change (P4#live-sync-service).', also=['P4#live-sync-service', 'P4#ll-so-requirements'], re=[r'http-head'])
F('utc-scheme-direct', 'UTCTiming scheme urn:mpeg:dash:utc:direct:2014', C, 'UTCTiming@schemeIdUri', 'missing', 'constrained', 'P2#clock-sync',
  cons='Permitted, but not in low-latency services (P2#clock-sync, P4#ll-so-requirements); accurate only if the MPD is not cached (P4#live-sync-service).', also=['P4#live-sync-service', 'P4#ll-so-requirements'], re=[r'utc:direct'])
F('utc-scheme-http-ntp', 'UTCTiming scheme urn:mpeg:dash:utc:http-ntp:2014', C, 'UTCTiming@schemeIdUri', 'missing', 'constrained', 'P2#clock-sync',
  cons='Only in low-latency services (P2#clock-sync, P4#ll-so-requirements).', also=['P4#live-sync-service', 'P4#ll-so-requirements'],
  res='P4#live-sync-service now refers to the Part 2 list; http-ntp is permitted only in low-latency services (P4#ll-so-requirements).', re=[r'http-ntp'])
F('utc-scheme-ntp', 'UTCTiming scheme urn:mpeg:dash:utc:ntp:2014 (and other schemes)', C, 'UTCTiming@schemeIdUri', 'missing', 'excluded', 'P2#clock-sync',
  cons='Not in the Part 2 list, so not permitted (P2#clock-sync).', also=['P4#live-sync-service'],
  res='P4#live-sync-service no longer lists urn:mpeg:dash:utc:ntp:2014.', re=[r'utc:ntp:'])
F('leap-seconds', 'LeapSecondInformation', C, 'MPD/LeapSecondInformation', 'present: leap-seconds (timeline only)', 'constrained', 'P4#live-sync-service',
  cons='Required in every dynamic presentation that remains accessible across a possible leap second; clients apply its offset (P4#live-sync-service); effective availability start time (P2#dynamic-services); timely updates in low-latency services (P4#ll-so-requirements, P4#ll-leap-second).',
  also=['P2#dynamic-services', 'P4#ll-so-requirements', 'P4#ll-leap-second', 'P4#live-mpd-update-constraints'],
  res='P4#live-sync-service now states the rule for every dynamic presentation (P4-R208 for services, P4-R269 for clients), not only for low latency.', re=[r'LeapSecond|[Ll]eap second'], req=r'[Ll]eap')
F('producer-reference-time', 'ProducerReferenceTime (MPD) and prft box', C, 'RepresentationBase/ProducerReferenceTime; prft', 'present: producer-reference-time (timeline only)', 'constrained', 'P2#producer-reference-time',
  cons='On the Adaptation Set or on every Representation with the same mapping; one element per @type and level; unique @id; @wallClockTime as xs:dateTime with time zone; @presentationTime recommended equal to @presentationTimeOffset; prft boxes give the same mapping within one sample (P2#producer-reference-time); UTCTiming inside it uses a permitted scheme (P2#clock-sync). Low latency: at least one, @type encoder or captured, UTCTiming identical to the MPD (P4#ll-adaptation-set, P4#ll-prft-linkage, P4#ll-prft).',
  exc='Whether prft media_time is counted before or after the edit list is open (Issue in P2#producer-reference-time).',
  also=['P2#clock-sync', 'P4#ll-adaptation-set', 'P4#ll-prft-linkage', 'P4#ll-prft', 'P4#ll-so-requirements', 'P4#ll-legacy', 'P4#ll-client'],
  res='P2#clock-sync applies the scheme rule inside ProducerReferenceTime; P2#producer-reference-time permits the per-Representation arrangement (D-T-01, direction E) and P4#ll-adaptation-set references it; the duplicated Part 4 rules are retired.',
  re=[r'ProducerReferenceTime|prft'], req=r'ProducerReferenceTime|prft|producer reference|wallClockTime|presentationTime\b|encoder|captured|@inband')
F('edit-lists', 'Edit lists (elst) and composition offsets', C, '(ISO BMFF; CMAF)', 'missing', 'constrained', 'P2#producer-reference-time',
  cons='Edit lists that shift the presentation timeline are recommended not to be used in Representations with producer reference times; tfdt and composition offsets instead (P2#producer-reference-time). The DASH-IF Conformance Software checks trun v1 or elst with trun v0 (Part 12 catalogue P12-2-SEG-01).',
  exc='No general edit-list rule outside producer reference time; the prft reading with edit lists is open (D-T-05).',
  also=['P4#ll-adaptation-set', 'P10#timed-metadata-timing'],
  re=[r'elst|[Ee]dit list'], req=r'edit list')

# ---------------------------------------------------------------- Live services
C = 'live'
F('availability-window', 'Segment availability (availability window, SAST, SAET)', C, '(timing model)', 'missing', 'constrained', 'P2#segment-availability-general',
  cons='Definitions of available and availability window; adjusted SAST with the effective availability time offset; clients do not request Segments not signalled as available and retry (P2#segment-availability-general). Live use: MPD@timeShiftBufferDepth per Adaptation Set, availability window of live services (P4#availability-window, P4#live-timing-model).',
  also=['P2#timing-model-general', 'P4#availability-window', 'P4#live-timing-model', 'P4#live-segment-derivation', 'P4#live-client-general', 'P4#live-robustness'],
  res='Home moved to Part 2 (direction A/D): P2#segment-availability-general holds the definitions and general rules; P4#availability-window keeps the live-specific provisions and references Part 2.',
  re=[r'[Aa]vailability window|Segment Availability Start Time|SAST'], req=r'availab')
F('availability-time-offset', '@availabilityTimeOffset', C, 'SegmentBase@availabilityTimeOffset; BaseURL@availabilityTimeOffset', 'present: availability-time-offset', 'constrained', 'P2#availability-time-offset',
  cons='Several applying values on distinct levels or mechanisms are additive, not overwritten (ED-12 supplement D5); effective value defined per delivery path, without double counting of inherited values (P2#availability-time-offset); same effective value for every Representation of an Adaptation Set, Adaptation Set level recommended, absent in static MPDs (P2#segment-availability-general). Low latency: greater than 0 and below the maximum Segment duration in Chunked Adaptation Sets (P4#ll-chunked-as), absent in Segment Adaptation Sets (P4#ll-segment-as), parsed by clients (P4#ll-client); set on BaseURL by the ad MPD proxy (P5#ad-if5-mpd-proxy-guidelines).',
  also=['P2#segment-availability-general', 'P2#timing-model-general', 'P3#common-mpd-requirements', 'P4#availability-window', 'P4#live-timing-model', 'P4#ll-segment-as', 'P4#ll-chunked-as', 'P4#ll-client', 'P5#ad-if5-media-presentation-requirements', 'P5#ad-if5-mpd-proxy-guidelines'],
  res='Home moved to Part 2 (direction D): Representation-level signalling is accepted with the same effective values (P2#segment-availability-general), which r8 and P4#ll-chunked-as follow; the Issue in P4#ll-chunked-as is removed.',
  re=[r'availabilityTimeOffset'], req=r'availabilityTimeOffset|availability time offset')
F('availability-time-complete', '@availabilityTimeComplete', C, 'SegmentBase@availabilityTimeComplete; BaseURL@availabilityTimeComplete', 'missing', 'constrained', 'P2#availability-time-complete',
  cons='Only on an element that also gives @availabilityTimeOffset; false only with a positive finite effective offset; true not signalled (P2#availability-time-complete). Effective value false in Low-Latency Chunked Adaptation Sets (P4#ll-chunked-as); absent in Low-Latency Segment Adaptation Sets (P4#ll-segment-as); clients parse it (P4#ll-client).',
  also=['P2#forbidden-techniques', 'P2#segment-availability-general', 'P4#ll-segment-as', 'P4#ll-chunked-as', 'P4#ll-client'],
  res='P2#availability-time-complete states the general rule (D-P2-01) and P4#ll-chunked-as the low-latency rule (effective false); P2#forbidden-techniques now refers to both.',
  re=[r'availabilityTimeComplete'], req=r'availabilityTimeComplete')
F('time-shift-buffer', 'Time shift buffer and seeking', C, '(timing model)', 'missing', 'constrained', 'P4#time-shift-buffer',
  cons='See mpd-time-shift-buffer-depth (P4#time-shift-buffer); effective time shift buffer and seeking (P4#presentation-delay).', also=['P2#necessary-references-dynamic', 'P2#segment-availability-general', 'P4#presentation-delay'], re=[r'[Tt]ime shift buffer'], req=r'time shift buffer')
F('mpd-updates', 'MPD updates (adding and removing content)', C, '(MPD update model)', 'missing', 'constrained', 'P4#live-mpd-updates',
  cons='Consistent MPD timeline, new publishTime (P2#mpd-updates); attributes that do not change (P4#live-mpd-update-constraints); segment references only added to the last Period; removal limits (P4#live-mpd-add-content, P4#live-mpd-remove-content); SegmentTimeline update rules (P2#explicit-addressing).',
  exc='MPD Patch documents are not covered (P4#live-mpd-updates).',
  also=['P2#mpd-updates', 'P2#explicit-addressing', 'P4#live-updates-requirements', 'P4#live-mpd-update-constraints', 'P4#live-mpd-add-content', 'P4#live-mpd-remove-content', 'P10#inband-mpd-update', 'P10#mpd-events-update-constraints'],
  res='The Issue in P2#mpd-updates is removed; Part 4 completes the update constraints (P4#live-mpd-update-constraints, direction G).', re=[r'MPD update'], req=r'MPD update|update')
F('mpd-refresh', 'MPD validity and refreshes', C, 'MPD@minimumUpdatePeriod', 'missing', 'constrained', 'P4#live-mpd-refreshes',
  cons='Clients process state changes during the validity duration and refresh as needed; conditional GET (P4#live-mpd-snapshot-validity, P4#live-mpd-refreshes).',
  also=['P4#live-mpd-snapshot-validity'], re=[r'MPD refresh|validity duration'], req=r'refresh|validity')
F('mpd-location', 'MPD Location', C, 'MPD/Location', 'missing', 'supported', 'P2#locations',
  cons='Can redirect clients for MPD updates (P2#locations, P2#mpd-updates).', also=['P2#mpd-updates'], re=[r'<b>Location</b>'])
F('mpd-patching', 'MPD Patch (PatchLocation)', C, 'MPD/PatchLocation; MPD patch document', 'wrong: home given as Part 4, which has no text', 'not addressed', '',
  cons='Not covered by this edition (note in P4#live-mpd-updates); only the DASH-IF-IOP extension specs/mpd-patch; mentioned in P10#mpd-events-efficiency.', also=['P4#live-mpd-updates', 'P10#mpd-events-efficiency'],
  re=[r'PatchLocation|MPD [Pp]atch'])
F('segment-based-mpd-updates', 'MPD validity expiry events (segment-controlled live)', C, 'InbandEventStream urn:mpeg:dash:event:2012', 'missing', 'constrained', 'P4#live-segment-based-requirements',
  cons='Inband events with urn:mpeg:dash:event:2012 and InbandEventStream (P4#live-segment-based-requirements); @value 1 for low latency (P4#ll-so-requirements); remaining emsg boxes after conversion to on-demand are ignored (P4#live-to-vod-offering, P3#live-to-ondemand); client support (P10#dash-events-support).',
  also=['P4#live-overview', 'P4#ll-so-requirements', 'P4#live-to-vod-offering', 'P3#live-to-ondemand', 'P10#dash-events-support'], re=[r'urn:mpeg:dash:event:2012|validity expir'], req=r'expir|event:2012')
F('end-of-live', 'End of live content (dynamic to static)', C, 'MPD@type change', 'missing', 'constrained', 'P4#live-mpd-end',
  cons='Fixed duration for the last Period, remove MPD@minimumUpdatePeriod, stop updates; MPD@type can become static (P4#live-mpd-end); last Segment signalled by an MPD update, lmsg or the last-segment-number descriptor (P4#live-mpd-last-segment); transition at the same MPD URL (P4#live-to-vod-transition).',
  also=['P4#live-mpd-last-segment', 'P4#live-to-vod', 'P4#live-to-vod-transition'], re=[r'[Ee]nd of [Ll]ive|no more content'], req=r'end of live|final content|cease|last Segment|lmsg')
F('live-to-vod', 'Conversion of live services to VoD', C, '(MPD conversion)', 'wrong: listed only as a DASH-IF-IOP extension', 'constrained', 'P4#live-to-vod',
  cons='Live-side procedure: scenarios, content offering, Period timing, scheduled and bounded services, same-URL transition, client behaviour (P4#live-to-vod, P4#live-to-vod-offering, P4#live-to-vod-transition, P4#live-to-vod-client); static result under Part 2 and Part 3 (P2#static-services, P3#live-to-ondemand).',
  also=['P2#static-services', 'P2#timing-model-differences', 'P3#live-to-ondemand', 'P4#live-mpd-end'],
  res='The live2vod guideline is incorporated (direction C): P2#static-services, P3#live-to-ondemand and P4#live-to-vod with its subclauses.',
  re=[r'[Ll]ive.to.(VoD|On-Demand|on-demand)|live2vod|LIVE2VOD'], req=r'[Oo]n-[Dd]emand|VoD|static')
F('live-client-join', 'Live client joining and buffering', C, '(client behaviour)', 'missing', 'supported', 'P4#live-client-joining',
  cons='Recommendations for live edge, start position and availability (P4#live-client-general, P4#live-client-joining).', also=['P4#live-client-general', 'P4#ll-client'], re=[r'[Jj]oin'], req=r'[Jj]oin')
F('live-robustness', 'Robustness and failure handling (segment loss, retries)', C, '(service and client behaviour)', 'missing', 'constrained', 'P4#live-robustness',
  cons='HTTP errors, Segment unavailability, encoder and segmenter failure, redundant encoders and origins (P4#live-robust-http, P4#live-robust-segment-unavailability, P4#live-robust-encoder-failure, P4#live-robust-redundancy); low-latency failover (P4#ll-failover). General: service corrective actions, HTTP status codes and redirections, retrieval failures handled like gaps (P2#segment-loss-handling, P2#gap-client-behaviour).',
  also=['P2#segment-loss-handling', 'P2#gap-client-behaviour', 'P2#segment-availability-general', 'P4#ll-client', 'P4#ll-failover', 'P1#protocols-client'],
  res='Direction G is implemented: IOP v4.3 robustness restored in P4#live-robustness; general HTTP handling in P2#segment-loss-handling (H-6).', re=[r'retry|failover|[Ss]egment [Ll]oss|[Rr]obust'], req=r'retry|fallback|failover|loss|404|5xx|redundan|failure')

# ---------------------------------------------------------------- Low latency
C = 'll'
F('low-latency-live', 'Low-latency service offering', C, '(service profile)', 'present: low-latency-live', 'constrained', 'P4#ll-service-offering',
  cons='ServiceDescription, UTCTiming, Low-Latency Adaptation Sets per media type (P4#ll-so-requirements); legacy and DVB setups documented (P4#ll-legacy, P4#ll-dvb).',
  also=['P4#ll-introduction', 'P4#ll-so-requirements', 'P4#ll-legacy', 'P4#ll-dvb', 'P2#forbidden-techniques', 'P2#clock-sync'], re=[r'[Ll]ow-[Ll]atency [Ss]ervice'], req=r'[Ll]ow-[Ll]atency')
F('ll-segment-adaptation-set', 'Low-Latency Segment Adaptation Set (smds)', C, '(Adaptation Set type)', 'missing', 'constrained', 'P4#ll-segment-as',
  cons='Single moof per Segment recommended, smds in @segmentProfiles, no ATO or ATC, Segment duration at most 50% of the target latency (P4#ll-segment-as).', re=[r'Low-Latency Segment Adaptation Set|smds'], req=r'Segment Adaptation Set|smds')
F('cmaf-chunked-delivery', 'Low-Latency Chunked Adaptation Set (CMAF chunks)', C, '(Adaptation Set type)', 'present', 'constrained', 'P4#ll-chunked-as',
  cons='DASH profile for CMAF content; Segments are CMAF Fragments with several chunks; Resync recommended; emsg placement; effective @availabilityTimeOffset greater than 0 and effective @availabilityTimeComplete false (P4#ll-chunked-as, P2#availability-time-complete).',
  also=['P2#subsegment-information', 'P2#availability-time-complete', 'P2#cmaf-exceptions', 'P2#forbidden-techniques', 'P4#ll-chunk-duration', 'P9#chunks-and-gaps'],
  exc='Chunking of text tracks is not recommended (P9#chunks-and-gaps). Legacy chunked Adaptation Sets need not follow the DASH profile for CMAF content (P4#ll-legacy), a CMAF exception listed in P2#cmaf-exceptions.',
  re=[r'Chunked Adaptation Set|CMAF chunk'], req=r'[Cc]hunk')
F('service-description', 'Service Description (ServiceDescription, Scope)', C, 'MPD/ServiceDescription; Scope', 'present: service-description (timeline only)', 'constrained', 'P4#ll-so-requirements',
  cons='At least one ServiceDescription in low-latency services, preferably on the MPD level with @id, otherwise in every Period; Scope optional; other Annex K parameters permitted; DVB scope URN (P4#ll-so-requirements, P4#ll-service-description, P4#ll-dvb).',
  also=['P4#ll-service-description', 'P4#ll-dvb', 'P4#ll-client', 'P5#ad-if5-media-presentation-requirements'],
  res='Error of the earlier Part 13 (the seed and the edition timeline described the element without a common record), corrected in Part 13 revision 0.2; Part 4 completes the service description (direction G).',
  re=[r'ServiceDescription|[Ss]ervice [Dd]escription'], req=r'ServiceDescription|[Ss]ervice [Dd]escription|Scope')
F('service-description-latency', 'Latency targets (Latency@target, @min, @max, QualityLatency)', C, 'ServiceDescription/Latency', 'present', 'constrained', 'P4#ll-so-requirements',
  cons='Latency@target required; @min and @max optional; Latency@referenceId names a ProducerReferenceTime and is recommended with several @type values (P4#ll-so-requirements); latency computation with the presentation time anchor and client behaviour (P4#ll-client).',
  also=['P4#ll-client', 'P4#ll-latency-control', 'P5#ad-if5-media-presentation-requirements'],
  exc='QualityLatency is not addressed.',
  res='The latency computation of P4#ll-client is resolved (presentation time anchor = @presentationTime; r8 contradiction 1); Latency@referenceId is now constrained (P4#ll-so-requirements).',
  re=[r'<b>Latency</b>|[Tt]arget latency'], req=r'[Ll]atency')
F('playback-rate', 'PlaybackRate (catch-up)', C, 'ServiceDescription/PlaybackRate', 'missing', 'supported', 'P4#ll-so-requirements',
  cons='Optional @min/@max; clients stay within the rates (P4#ll-so-requirements, P4#ll-client).', also=['P4#ll-client'], re=[r'PlaybackRate|playback rate'], req=r'[Pp]layback ?[Rr]ate|playback speed')
F('operating-quality', 'OperatingQuality and OperatingBandwidth', C, 'ServiceDescription/OperatingQuality; OperatingBandwidth', 'missing', 'supported', 'P4#ll-so-requirements',
  cons='Permitted in low-latency services as "other service description parameters" of ISO/IEC 23009-1 without IOP constraints (P4#ll-so-requirements).', re=[r'OperatingQuality|OperatingBandwidth|[Oo]ther service description parameters'])
F('playback-restrictions', 'PlaybackRestrictions (6th edition)', C, 'ServiceDescription/PlaybackRestrictions', 'present: playback-restrictions (timeline only)', 'not addressed', '', re=[r'PlaybackRestrictions'])
F('resync', 'Resynchronization points (Resync)', C, 'RepresentationBase/Resync', 'present: resync (timeline only)', 'supported', 'P4#ll-resync',
  cons='Recommended for chunked Adaptation Sets and random-access Representations (P4#ll-resync, P4#ll-chunked-as); client use (P4#ll-client).',
  also=['P4#ll-chunked-as', 'P4#ll-client', 'P4#ll-legacy', 'P4#ll-dvb'], re=[r'Resync'], req=r'Resync|[Rr]esynchroni')
F('ll-client', 'Low-latency client behaviour (latency control, joining, bandwidth estimation)', C, '(client behaviour)', 'missing', 'constrained', 'P4#ll-client',
  cons='Client requirements, including the latency computation, service description use, availability attributes, joining and resynchronisation (P4#ll-client); guidelines (P4#ll-client-guidelines, P4#ll-latency-control, P4#ll-failover, P4#ll-bandwidth).', also=['P4#ll-client-guidelines', 'P4#ll-latency-control', 'P4#ll-failover', 'P4#ll-bandwidth', 'P4#ll-reference-playback'],
  res='Direction G is implemented: the open latency-computation and tolerance issues of P4#ll-client are resolved (presentation time anchor, r8 reconciliation in P4#ll-r8-reconciliation).', re=[r'[Ll]ow-[Ll]atency (DASH )?[Cc]lient'], req=r'[Cc]lient')
F('ll-multicast', 'Low-latency DASH over multicast', C, '(delivery)', 'missing', 'not addressed', 'P4#ll-multicast', cons='Placeholder (P4#ll-multicast).', also=['P1#protocols-general'], re=[r'[Mm]ulticast'])
F('fast-switching', 'Fast switching and fast tune-in (L3D, Addressable Resync Representation)', C, '(Adaptation Set type)', 'missing', 'not addressed', 'P4#ll-fast-switching',
  cons='Not specified in this edition; resynchronisation uses Resync (note in P4#ll-fast-switching, P4#ll-resync); ARR is a placeholder term (P4#definitions).', also=['P4#definitions', 'P4#ll-resync'], re=[r'[Ff]ast [Ss]witching|Addressable Resync|L3D'])

# ---------------------------------------------------------------- Profiles and identifiers
C = 'profile'
F('profile-isoff-on-demand', 'ISO BMFF On-Demand profile (urn:mpeg:dash:profile:isoff-on-demand:2011) and extended variant', C, '@profiles', 'missing', 'supported', 'P3#ondemand-profile',
  cons='On-demand profiles of ISO/IEC 23009-1 are permitted; the DASH-IF On-Demand Profile requires the extended variant (P3#ondemand-profile); signalled per Adaptation Set in mixed content (P3#mixed-on-demand); servers support byte ranges (P1#protocols-server).',
  also=['P1#protocols-server', 'P3#mixed-on-demand', 'P3#client-operation', 'P3#service-offering'], re=[r'isoff-on-demand|On-Demand profile|on-demand profile|On Demand profile'], req=r'On-Demand profile|on-demand profile|On Demand profile|Indexed Self')
F('profile-isoff-live', 'ISO BMFF Live profile (urn:mpeg:dash:profile:isoff-live:2011) and extended variant', C, '@profiles', 'missing', 'supported', 'P3#ondemand-live-profile-structures',
  cons='Live-profile Segment structures for on-demand (P3#ondemand-live-profile-structures); signalled per Adaptation Set in mixed content (P3#mixed-on-demand); live services (P4#live-introduction).', also=['P3#mixed-on-demand', 'P4#live-introduction'], re=[r'isoff-live|[Ll]ive[- ]profile'])
F('profile-cmaf', 'DASH profiles for CMAF content (urn:mpeg:dash:profile:cmaf:2019, cmaf-extended:2019)', C, '@profiles', 'missing', 'constrained', 'P2#cmaf-structural-model',
  cons='Defines the use of CMAF with DASH (P2#cmaf-structural-model); required for Low-Latency Chunked Adaptation Sets (P4#ll-chunked-as) and IF-5 content (P5#ad-if5-media-presentation-requirements).',
  also=['P4#ll-chunked-as', 'P4#ll-mpd-cmaf', 'P5#ad-if5-media-presentation-requirements', 'P5#ad-if2-content-preparation'], re=[r'profile:cmaf|DASH profile for CMAF|Profile for CMAF'])
F('profile-other-iso', 'Other ISO/IEC 23009-1 profiles (full, main, MPEG-2 TS, advanced linear, list, single-period static)', C, '@profiles', 'present: DVB review table only', 'excluded', 'P2#cmaf-exceptions',
  cons='Excluded from IOP v5, in particular the MPEG-2 TS based profiles (P2#cmaf-exceptions).', re=[r'isoff-main|mp2t|isoff-broadcast|MPEG-2 TS'])
F('profile-dashif-ondemand', 'DASH-IF On-Demand (http://dashif.org/guidelines/dash-if-ondemand)', C, '@profiles', 'missing', 'constrained', 'P3#ondemand-profile',
  cons='Kept with its IOP v4.3 meaning: Extended ISO BMFF On-Demand profile, one Indexed Self-Initializing Media Segment, single sidx with required field values, @subsegmentAlignment true, @subsegmentStartsWithSAP 1 or 2 (P3#ondemand-profile); MPD information (P3#ondemand-profile-mpd, P3#service-offering); the IOP v4.3 3.2.4 presence rules unless a media-specific part specifies otherwise (P3#ondemand-presence-rules, editor decision Q1); Thumbnail Tile Adaptation Sets keep the Part 11 addressing (P3#ondemand-thumbnails, FR-04); listed in P1#annex-interoperability-points.',
  also=['P1#annex-interoperability-points', 'P3#ondemand-profile-mpd', 'P3#ondemand-presence-rules', 'P3#ondemand-thumbnails', 'P3#service-offering', 'P3#mixed-on-demand'],
  re=[r'dash-if-ondemand'], req=r'On-Demand Profile|dash-if-ondemand|sidx|Segment Index|subsegment')
F('profile-dashif-mixed', 'DASH-IF Mixed On-Demand (http://dashif.org/guidelines/dash-if-mixed)', C, '@profiles', 'missing', 'constrained', 'P3#mixed-on-demand',
  cons='Identifier in MPD@profiles; all Representations of a Period use one structure; each Adaptation Set signals its profile in its own or its Representations\' @profiles; the v4.3 spelling dash-if-mixed-ondemand not signalled and treated as equivalent; clients support multi-Period, indexed addressing and live-profile structures (P3#mixed-on-demand).',
  also=['P1#annex-interoperability-points', 'P2#multi-period-profile-signalling'],
  res='P3#mixed-on-demand now uses http://dashif.org/guidelines/dash-if-mixed, the spelling of P1#annex-interoperability-points, with schema-valid per-Adaptation-Set signalling (D-P3-02).', re=[r'dash-if-mixed'], req=r'mixed|@profiles')
F('profile-dashif-low-latency', 'DASH-IF Low-Latency Service Offering (http://www.dashif.org/guidelines/low-latency-live-v5)', C, '@profiles', 'missing', 'supported', 'P4#ll-so-general',
  cons='Signalling recommended; conformance implies P4#ll-so-requirements (P4#ll-so-general).',
  incon='Not listed with the DASH-IF identifiers in P1#annex-interoperability-points or the DASH-IF identifier registry; uses the host www.dashif.org, unlike the other DASH-IF identifiers (P3#ondemand-profile, P2#gap-free-constraints). Part 4 records it as open (Q2).',
  action='Part 1 (published) erratum candidate and registry entry after the identifier is confirmed; Part 4 keeps it open.', re=[r'low-latency-live-v5'])
F('profile-dashif-ad-content', 'DASH-IF Ad content (http://dashif.org/guidelines/dashif-ad-content)', C, '@profiles', 'missing', 'supported', 'P5#ad-if4d-ad-content-storage',
  cons='Annotation of conforming ad content (P5#ad-if4d-ad-content-storage).', re=[r'dashif-ad-content'])
F('profile-dashif-legacy', 'Legacy DASH-IF interoperability points (DASH-AVC/264, simple, main)', C, '@profiles', 'missing', 'excluded', 'P1#annex-interoperability-points',
  cons='Maintained for reference only (P1#annex-interoperability-points), not redefined by IOP v5 except the mixed on-demand identifier (P2#cmaf-exceptions, P2#multi-period-profile-signalling); legacy audio points (P8#legacy-interoperability-points).',
  also=['P2#cmaf-exceptions', 'P2#multi-period-profile-signalling', 'P8#legacy-interoperability-points'], re=[r'dash264|dash-if-simple|dash-if-main|earlier DASH-IF interoperability points'])
F('profile-gap-free', 'Gap-free interoperability profile (http://dashif.org/guidelines/gap-free-v5)', C, '@profiles', 'missing', 'constrained', 'P2#gap-free-constraints',
  cons='Signalled in MPD@profiles; every Representation covers each Period without gaps; defined after evaluating existing identifiers (P2#gap-free-constraints); live and converted services that declare it do not use gaps (P4#live-segment-derivation, P3#live-to-ondemand).',
  exc='The identifier is to be entered in the DASH-IF identifier catalogue when Part 2 is published; it is not listed in P1#annex-interoperability-points.',
  also=['P3#live-to-ondemand', 'P4#live-segment-derivation', 'P4#live-robust-encoder-failure'],
  re=[r'gap-free'], req=r'gap-free')

# ---------------------------------------------------------------- CMAF and media formats
C = 'media'
F('cmaf-container', 'CMAF container mapping (Header, Segment, Fragment, Chunk, Track File)', C, '(DASH profile for CMAF content)', 'missing', 'constrained', 'P2#cmaf-structural-model',
  cons='CMAF-compliant media tracks unless an exception applies; container compliance sufficient, media profiles only where Parts 7 to 9 or a profile require them (P2#cmaf-structural-model); exceptions and exclusions (P2#cmaf-exceptions).',
  exc='See the CMAF exception list (cmaf-exceptions).', also=['P2#cmaf-exceptions', 'P2#dashif-media-presentation', 'P2#cmaf-to-dash-intro', 'P2#mapping-considerations', 'P2#timing-segment-references-general', 'P7#cmaf-track-definition', 'P6#CMAFConstraints'],
  res='D-P2-08 is closed in the text (direction A): P2#cmaf-structural-model and P2#cmaf-exceptions list the nine cases of the review, five as exceptions and four as exclusions.',
  re=[r'CMAF Header|CMAF Fragment|CMAF track|CMAF-compliant'], req=r'CMAF')
F('cmaf-video-profiles', 'Video CMAF media profiles', C, '(CMAF media profiles)', 'missing', 'supported', 'P7#cmaf-media-profiles',
  cons='Conformance of video tracks to CMAF media profiles recommended; track and switching set constraints (P7#cmaf-media-profiles, P7#cmaf-track-definition, P7#cmaf-switching-set-definition); signalling table (P7#content-requirements).',
  exc='Non-CMAF video profiles of IOP v4.3 are excluded by P2#cmaf-exceptions.',
  also=['P2#cmaf-exceptions'],
  incon='P2#cmaf-exceptions excludes the non-CMAF video profiles of IOP v4.3 and says that Part 7 defines only CMAF video media profiles; P7#cmaf-media-profiles only recommends CMAF media profiles, lists none, and points to the non-CMAF video profiles of IOP v4.3 as additional profiles. Part 7 still has no list of video media profiles, unlike Parts 8 and 9.',
  new=True, action='Part 2: describe the Part 7 situation exactly (or make the non-CMAF video profiles an exception); Part 7 (published): list the profiles and drop or qualify the v4.3 pointer in the next edition.', re=[r'CMAF [Mm]edia [Pp]rofile'])
F('hdr-metadata', 'HDR source metadata and dynamic mapping', C, 'SupplementalProperty cicp; urn:dvb:dash:hdr-dmi', 'missing', 'constrained', 'P7#source-metadata-signalling-for-hdr-video',
  cons='CICP descriptors and the DVB HDR dynamic metadata scheme; capability discovery (P7#video-source-metadata-signalling, P7#signalling-for-presence-of-hdr-dynamic-mapping-information, P7#capability-discovery-for-hdr-metadata).',
  also=['P7#signalling-for-presence-of-hdr-dynamic-mapping-information', 'P7#capability-discovery-for-hdr-metadata'], re=[r'hdr-dmi|HDR'])
F('lcevc', 'MPEG-5 Part 2 LCEVC', C, '(video codec carriage)', 'present: lcevc', 'constrained', 'P7#codec-specific',
  cons='Backward-compatible scalable and non-scalable carriage (P7#LCEVC_BC, P7#LCEVC_NS); playback (P7#playback_LCEVC_BC, P7#playback_LCEVC_NS).',
  also=['P7#LCEVC_BC', 'P7#LCEVC_NS', 'P7#playback_LCEVC_BC', 'P7#playback_LCEVC_NS'],
  res='Error of the earlier Part 13 (home given as the DASH-IF-IOP extension), corrected in Part 13 revision 0.2.', re=[r'LCEVC'])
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
  exc='CMAF exception (P2#cmaf-exceptions): formats without a CMAF media profile, kept from IOP v4.3 (P8#media-profiles).', also=['P2#cmaf-exceptions'], re=[r'mlpa|dtsl|MPEG Surround'])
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
  exc='CMAF exception where a part or profile permits sidecar files; Part 9 does not (P2#cmaf-exceptions, P9#scope).', also=['P2#cmaf-exceptions', 'P9#scope'],
  res='P2#cmaf-exceptions now states that Part 9 does not permit sidecar files and that the timing rules apply only to services that use them under another part or profile (D-P2-09), so P1#part-9-text and P9#scope no longer conflict with Part 2.',
  re=[r'[Ss]tand-alone|sidecar'], req=r'[Ss]tand-alone')
F('text-non-cmaf', 'Non-CMAF text profiles of IOP v4.3', C, '(non-CMAF)', 'missing', 'supported', 'P9#text-cmaf-media-profiles',
  exc='CMAF exception (P2#cmaf-exceptions): referenced from IOP v4.3 (P9#text-cmaf-media-profiles).', also=['P2#cmaf-exceptions'], re=[r'non-CMAF text'])
F('thumbnails', 'Thumbnail tracks', C, '(image Adaptation Set)', 'missing', 'not addressed', 'P11#thumbnail-tracks', cons='Placeholder (P11#thumbnail-tracks).', also=['P1#part-11-additional', 'P2#cmaf-exceptions', 'P3#ondemand-thumbnails'],
  exc='Image Segments are a CMAF exception; the timing and addressing rules of Part 2 apply as far as applicable, and @timescale and @codecs may be absent (P2#cmaf-exceptions); in on-demand content they keep the Part 11 addressing (P3#ondemand-thumbnails).', re=[r'[Tt]humbnail'])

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
  cons='P10#inband-general, P10#inband-authoring-guidelines; placement in chunked Segments (P4#ll-chunked-as); MPD validity expiry (P4#live-segment-based-requirements); ignored without InbandEventStream after conversion (P4#live-to-vod-client).',
  also=['P10#inband-general', 'P4#ll-chunked-as', 'P4#live-segment-based-requirements', 'P4#live-to-vod-client', 'P5#ad-if3-scte35-opportunity-signalling'],
  res='Error of the earlier Part 13 (Part 4 omitted), corrected in Part 13 revision 0.2.', re=[r'emsg|InbandEventStream|DASHEventMessageBox'])
F('event-processing-model', 'Event and timed metadata client processing model', C, '(client reference model)', 'missing', 'constrained', 'P10#client-processing',
  cons='Clients conform to the ISO/IEC 23009-1 event processing model, one subclause optional (P10#client-processing).', re=[r'processing model|[Cc]lient processing'])
F('dash-event-schemes', 'DASH event schemes (event:2012, callback:2015, ttfn:2016)', C, 'EventStream@schemeIdUri', 'missing', 'constrained', 'P10#dash-events-support',
  cons='Client support required for the three schemes (P10#dash-events-support); callback in ad insertion (P5#ad-if6-dash-callback-event).', also=['P5#ad-if6-dash-callback-event', 'P4#live-segment-based-requirements'], re=[r'event:callback|event:ttfn|event:2012'])
F('timed-metadata', 'Timed metadata tracks', C, '(metadata Representation)', 'missing', 'constrained', 'P10#timed-metadata',
  cons='P10#timed-metadata-general, P10#timed-metadata-signalling.', also=['P10#timed-metadata-signalling', 'P11#specific-metadata-tracks'],
  incon='P11#specific-metadata-tracks asks for a split between Parts 10 and 11.', action='Part 11 (unrevised draft): decide the split with Part 10; Part 10 (published) is not changed.', re=[r'[Tt]imed [Mm]etadata'])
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
  cons='Deterministic reference resolution; several BaseURLs for redundancy (P2#locations, P2#mpd); clients try the other BaseURLs before treating a Segment as lost (P2#segment-loss-handling, P4#live-robust-http).', also=['P2#mpd', 'P2#segment-loss-handling', 'P4#live-robust-http', 'P5#ad-if5-media-presentation-requirements', 'P2#indexed-addressing'], re=[r'<b>BaseURL</b>|BaseURL'])
F('base-url-byte-range', 'BaseURL@byteRange (byte ranges as query)', C, 'BaseURL@byteRange', 'missing', 'supported', 'P1#protocols-server',
  cons='Servers and clients can use the Annex E syntax (P1#protocols-server, P1#protocols-client).', also=['P1#protocols-client'], re=[r'byteRange'])
F('base-url-service-location', 'BaseURL@serviceLocation and @rangeAccess', C, 'BaseURL@serviceLocation; @rangeAccess', 'missing', 'not addressed', '', re=[r'serviceLocation|rangeAccess'])
F('http-byte-ranges', 'HTTP byte-range requests', C, '(HTTP)', 'missing', 'constrained', 'P1#protocols-client',
  cons='Client support of partial GET required; server support required for on-demand profile content (P1#protocols-server, P1#protocols-client).', also=['P1#protocols-server', 'P3#client-operation'], re=[r'partial GET|byte range'])
F('http-status', 'HTTP status and error handling', C, '(HTTP)', 'missing', 'constrained', 'P2#segment-loss-handling',
  cons='Clients react to 4xx and 5xx responses per RFC 9110 and follow redirections (P2#segment-loss-handling); live reactions to 404 and 5xx (P4#live-robust-http, P4#live-robust-segment-unavailability); conditional GET for MPD refreshes (P4#live-mpd-refreshes); status handling per ISO/IEC 23009-1 (P1#protocols-client).',
  also=['P1#protocols-client', 'P4#live-robust-http', 'P4#live-robust-segment-unavailability', 'P4#live-mpd-refreshes'], re=[r'status and error|conditional GET|status code|4xx|5xx|redirection'], req=r'status code|4xx|5xx|redirect|404')
F('chunked-transfer', 'HTTP chunked transfer for low latency', C, '(HTTP)', 'missing (was part of cmaf-chunked-delivery)', 'supported', 'P4#ll-packager',
  cons='Packager operation and bandwidth estimation (P4#ll-packager, P4#ll-bandwidth); chunked availability (P2#availability-time-complete).', also=['P2#availability-time-complete', 'P4#ll-bandwidth'], re=[r'[Cc]hunked [Tt]ransfer'])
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


# ---------------------------------------------------------------- campaign 10 records (revision 0.4)
F('mpd-anchors', 'MPD anchors (temporal fragments #t=, #period=)', 'live', 'MPD URL fragment identifier (MPD anchors)', 'missing', 'supported', 'P11#mpd-anchors',
  cons='Used as ISO/IEC 23009-1 specifies; Part 11 adds no rule (P11#mpd-anchors); start position of a presentation converted from live (P4#live-to-vod-client); seeking in on-demand services (P3#seeking-trick-modes).',
  also=['P4#live-to-vod-client', 'P3#seeking-trick-modes'],
  incon='For a dynamic MPD with Period@start, the reference point of #t= and the handling of a time in a gap between Periods are open (Issue in P11#mpd-anchors, IOP v5 issue #77).',
  new=True, action='Verify the ISO/IEC 23009-1 anchor definition against the licensed text (clause to be verified); possibly an MPEG question.',
  disp='external', ext='ISO/IEC 23009-1, MPD anchors (annex; clause to be verified)', re=[r'MPD anchor|#t='])
F('live-restart', 'Restart of a live presentation (new MPD@availabilityStartTime at the same MPD URL)', 'live', 'MPD@availabilityStartTime (change in an MPD update)', 'missing', 'excluded', 'P4#live-mpd-update-constraints',
  cons='MPD@availabilityStartTime does not change in MPD updates, so a restart at the same MPD URL is not a permitted update (P4#live-mpd-update-constraints, P11#restart); continuation after a source or encoder failure (P4#live-robust-encoder-failure, P4#live-robust-redundancy).',
  also=['P11#restart', 'P4#live-robust-encoder-failure', 'P4#live-robust-redundancy'],
  re=[r'[Rr]estart'], req=r'availabilityStartTime')


# ---------------------------------------------------------------- campaign 10 review (revision 0.4)
# The review of the records against the sources at BASIS. U() changes a record and records the
# finding (kind, text) that Part 13 lists in its consistency review. Kinds: assignment (one of the
# features without an authoritative home is assigned), claim (the record did not say what the
# source says), status (support status inconsistent with the text), stale (the part changed),
# resolved (an open inconsistency is resolved), open (an inconsistency found in this review).
BY_ID = {f['id']: f for f in FEATURES}
for _f in FEATURES:
    _f['new'] = False          # "new" marks inconsistencies found at BASIS only
    _f.setdefault('c10', [])


def U(fid, kind, finding, **kw):
    f = BY_ID[fid]
    for k, v in kw.items():
        if k == 'res_add':
            f['res'] = (f['res'] + ' ' + v).strip()
        elif k == 'also_add':
            f['also'] += [a for a in v if a not in f['also']]
        elif k == 'also_del':
            f['also'] = [a for a in f['also'] if a not in v]
        else:
            assert k in f, (fid, k)
            f[k] = v
    f['c10'].append((kind, finding))


# --- Task 1: the 26 features without an authoritative home -------------------------------------
U('mpd-program-information', 'assignment', 'Part 5 has normative table rows ("should be used") for main and ad content MPDs; the record said "not addressed".',
  status='constrained', owner='P5#ad-if2-content-preparation', disp='part',
  cons='Recommended to describe the main content (P5#ad-if2-content-preparation) and the ad (P5#ad-if4d-ad-content-storage) in DASH-IF ad insertion MPDs; no other part uses it.',
  exc='', also_add=['P5#ad-if4d-ad-content-storage'])
U('mpd-metrics', 'assignment', 'No part uses the Metrics element; client reporting is by CMCD.',
  disp='unsupported', why='IOP v5 defines no metrics reporting with the MPD Metrics element; client data reporting is by CMCD (P11#cmcd).',
  cons='Not used by IOP v5; client data reporting is described by reference to CTA-5004 (P11#cmcd).', also_add=['P11#cmcd'])
U('period-bitstream-switching', 'assignment', 'IOP v4.3 clause 3.2.10 has Bitstream Switching Adaptation Set constraints that no IOP v5 part migrated.',
  disp='future', target='Part 2 next revision: migrate or drop IOP v4.3 3.2.10 (Bitstream Switching Adaptation Sets) for CMAF switching sets',
  why='IOP v4.3 3.2.10 permits @bitstreamSwitching true with constraints; IOP v5 has no text and CMAF switching sets do not need it.',
  action='Part 2: state whether bitstream switching is used with CMAF switching sets (IOP v4.3 3.2.10 has text; IOP v5 none).')
U('period-subset', 'assignment', 'No part, and not IOP v4.3, uses Subset.',
  disp='unsupported', why='No DASH-IF use case; IOP v4.3 has no Subset text; clients are not expected to restrict combinations by Subset.')
U('rating-viewpoint', 'assignment', 'Viewpoint is a client prioritisation criterion in Parts 7 and 8 (IOP v5 text), so the record was not "not addressed"; Rating is not used (IOP v4.3: no Rating scheme, clients may ignore).',
  status='supported', owner='P7#recommendations-for-track-selection', disp='part',
  cons='Viewpoint is a client selection and prioritisation criterion for video and audio (P7#recommendations-for-track-selection, P8#client-recommendations).',
  exc='Rating is not used: DASH-IF defines no Rating scheme and IOP v4.3 lets clients ignore Adaptation Sets with Rating.', also_add=['P8#client-recommendations'])
U('group', 'assignment', 'IOP v4.3 only refers to ISO/IEC 23009-1 for @group; no IOP v5 constraint.',
  status='supported', disp='external', ext='ISO/IEC 23009-1, AdaptationSet@group (clause to be verified)',
  cons='Used with the ISO/IEC 23009-1 semantics; IOP v5 adds no constraint (IOP v4.3 refers to ISO/IEC 23009-1 only).')
U('switching-signalling', 'assignment', 'No part uses the Switching and RandomAccess elements; CMAF switching sets make the switching points implicit.',
  disp='unsupported', why='Switching points follow from the CMAF switching set and SAP signalling (P2#mapping-considerations); no DASH-IF use case for the elements.',
  also_add=['P2#mapping-considerations'])
U('extended-bandwidth', 'assignment', 'No text; Part 2 owns the bandwidth rule.',
  disp='future', target='Part 2 next revision: decide with the bandwidth rule (P2#bandwidth-signalling)',
  why='Variable-bitrate signalling interacts with the @bandwidth rule of Part 2; no DASH-IF text yet.')
U('media-stream-structure', 'assignment', 'No part uses it; each Representation carries one CMAF track and switching follows the CMAF switching set.',
  disp='unsupported', why='Not needed for CMAF switching sets (P2#mapping-considerations); no DASH-IF use case.')
U('content-popularity-rate', 'assignment', 'No part uses it.',
  disp='unsupported', why='No DASH-IF use case for client-side popularity hints in this edition.')
U('supplementary-video', 'assignment', 'No part uses it.',
  disp='future', target='Part 7 next edition (video), if a DASH-IF use case is brought',
  why='Later-edition video descriptor without a DASH-IF use case or text; edition of introduction not checked.')
U('index-range-exact', 'assignment', 'No part uses @indexRangeExact or RepresentationIndex; indexed addressing is defined on the CMAF track file index (P2#indexed-addressing).',
  disp='unsupported', why='Indexed addressing in IOP v5 uses SegmentBase@indexRange on the CMAF track file (P2#indexed-addressing); RepresentationIndex and @indexRangeExact have no DASH-IF use case.',
  also_add=['P2#indexed-addressing'])
U('failover-content', 'assignment', 'P2#segment-addressing-features lists FailoverContent among the later-edition features that are not used unless another part permits them; no part does. The record said "not addressed".',
  status='excluded', owner='P2#segment-addressing-features', disp='part',
  cons='Not used unless another part permits it; no part does (P2#segment-addressing-features).', req=r'shall not be used')
U('mpd-patching', 'assignment', 'Part 11 now has a clause with a requirement (P11-R029); the record said "not addressed, no home".',
  status='constrained', owner='P11#mpd-patch', disp='external', ext='ISO/IEC 23009-1, MPD Patch (PatchLocation, patch document; clause to be verified)',
  cons='Specified by ISO/IEC 23009-1 and not profiled in this edition; a service that offers MPD Patch documents also offers the complete MPD; a patched MPD is an MPD update subject to the Part 4 constraints (P11#mpd-patch, P4#live-mpd-updates).',
  incon='Whether IOP v5 profiles MPD Patch (provisions of the unpublished feature draft) is an open Issue (P11#mpd-patch, OQ-15).', new=True,
  action='DASH-IF IOP Task Force: decide whether to profile MPD Patch (OQ-15).', also_add=['P11#mpd-patch'])
U('playback-restrictions', 'assignment', 'No text; the element belongs to the ServiceDescription that Part 4 profiles.',
  disp='future', target='Part 4 next revision (ServiceDescription, P4#ll-service-description)',
  why='6th-edition ServiceDescription element; no DASH-IF text or use case agreed.')
U('multi-key', 'assignment', 'No text; P6#Encryption uses one content key per Adaptation Set.',
  disp='future', target='Part 6 next edition (content protection)',
  why='Later-edition feature; the published Part 6 assumes one content key per Adaptation Set (P6#Encryption), so support needs a Part 6 change.',
  also_add=['P6#Encryption'])
U('alternative-media-presentation', 'assignment', 'Part 5 says the signals for server-guided ad insertion are under study.',
  disp='future', target='Part 5 next edition (server-guided ad insertion)',
  why='6th-edition alternative MPD events are the candidate signalling of server-guided ad insertion, which Part 5 lists as under study.')
U('base-url-service-location', 'assignment', 'Part 11 now refers to @serviceLocation as used by Content Steering.',
  status='supported', owner='P11#content-steering', disp='external', ext='ETSI TS 103 998 V1.1.1 (Content Steering), clause 5.2; ISO/IEC 23009-1 BaseURL@serviceLocation',
  cons='@serviceLocation is used by Content Steering as ETSI TS 103 998 specifies (P11#content-steering).',
  exc='@rangeAccess is not used by IOP v5.')
U('request-params', 'assignment', 'P11#url-parameters now covers query and header parameters, variable substitution and tokens; the Part 1/Part 11 scope inconsistency is resolved.',
  status='constrained', owner='P11#url-parameters', disp='external', ext='ISO/IEC 23009-1, flexible insertion of URL parameters (urn:mpeg:dash:urlparam:2014; RequestParam in the 2026 edition; clause to be verified)',
  cons='MPDs that instruct clients to add query or header parameters should use the ISO/IEC 23009-1 mechanisms; application token APIs and CDN URL signing are out of scope (P11#url-parameters); RequestParam needs the 2026 schema (P11#by-reference-general); ad decisioning (P5#ad-if7a-decisioning-url-parameters).',
  incon='', action='', res_add='P11#scope and P11#url-parameters now cover the query and token mechanisms that P1#part-11-additional assigns to Part 11.',
  also_add=['P11#by-reference-general'])
U('cmcd', 'assignment', 'Part 11 now refers to CTA-5004 with one requirement (P11-R030).',
  status='supported', owner='P11#cmcd', disp='external', ext='CTA-5004, Common Media Client Data (edition to be verified); MPD ClientDataReporting in ISO/IEC 23009-1, 2026 edition',
  cons='A client that sends CMCD formats and transmits it as CTA-5004 specifies; ClientDataReporting only in the 2026 MPD schema (P11#cmcd, P11#by-reference-general).',
  action='Verify the CTA-5004 edition to cite (note in P11#cmcd).')
U('content-steering', 'assignment', 'Part 11 now refers to ETSI TS 103 998 with two requirements (P11-R031, P11-R032).',
  status='supported', owner='P11#content-steering', disp='external', ext='ETSI TS 103 998 V1.1.1 (Content Steering for DASH), clauses 5.2 and 7',
  cons='Signalling as ETSI TS 103 998 clause 5.2 and client procedures as its clause 7 specify; ContentSteering only in the 2026 MPD schema (P11#content-steering, P11#by-reference-general).',
  action='')
U('varsub', 'assignment', 'Part 11 identifies variable substitution with the ISO/IEC 23009-1 flexible insertion of URL parameters; same authority as request-params.',
  status='constrained', owner='P11#url-parameters', disp='external', ext='ISO/IEC 23009-1, flexible insertion of URL parameters (clause to be verified)',
  cons='Variable substitution is the ISO/IEC 23009-1 flexible insertion of URL parameters, which MPDs should use (P11#url-parameters); the DASH-IF feature draft has no text. Same authority as request-params.')
U('mpd-chaining', 'assignment', 'No part uses MPD chaining or ImportedMPD; ad insertion uses multi-Period MPDs and remote Periods.',
  disp='unsupported', why='DASH-IF ad insertion and content replacement use multi-Period MPDs and remote Periods (P5#ad-architectures); no use case for MPD chaining.',
  also_add=['P5#ad-architectures'])
U('ari-tracks', 'assignment', 'No text; the use case is adaptation in low-latency services.',
  disp='future', target='Part 4 next revision (low-latency adaptation), when a DASH-IF use case and tool support exist',
  why='6th-edition track type for rate adaptation; no DASH-IF text, tool support not reviewed.')
U('nonlinear-playback', 'assignment', 'No part uses it.',
  disp='unsupported', why='No DASH-IF use case for interactive storylines in this edition.')
U('edrap-esr', 'assignment', 'No text; the use case is fast tune-in, which Part 4 lists for a later edition.',
  disp='future', target='Part 4 next revision, with fast switching (P4#ll-fast-switching)',
  why='EDRAP/ESR address fast tune-in and random access, the topic of P4#ll-fast-switching (not specified in this edition).',
  also_add=['P4#ll-fast-switching'])

# --- placeholders and informative homes (assigned like the 26) ----------------------------------
U('trick-mode-attributes', 'stale', 'Part 11 revision 0.2 specifies trick modes (P11-R001 to P11-R016); the record said "placeholder" and "not addressed".',
  status='constrained', owner='P11#trick-mode-adaptation-sets', disp='part',
  cons='Trick-Mode Adaptation Sets with the trickmode descriptor whose @value names the Main Adaptation Set; time-aligned; @maxPlayoutRate and @codingDependency should be signalled; @maximumSAPPeriod and @scanType with their ISO/IEC 23009-1 meaning (P11#trick-mode-general, P11#trick-mode-adaptation-sets); no regular playout (P11#trick-mode-client); live services (P11#trick-mode-live); indexed addressing after conversion (P11#trick-mode-live-to-vod). Part 3 refers to Part 11 (P3#seeking-trick-modes).',
  exc='Trick modes with ssix or SubRepresentation are not specified in this edition (P11#trick-mode-general).',
  action='', also_add=['P11#trick-mode-live', 'P11#trick-mode-client'])
U('thumbnails', 'stale', 'Part 11 revision 0.2 specifies Thumbnail Tile Adaptation Sets (P11-R017 to P11-R028); the record said "placeholder" and "not addressed".',
  status='constrained', owner='P11#thumbnail-tile-signalling', disp='part',
  cons='@contentType image; JPEG or PNG tiles; thumbnail_tile EssentialProperty on each Representation; SegmentTemplate with $Number$ and @duration, no Initialization Segment; @width and @height of the tile (P11#thumbnail-tile-signalling); tile timing of simple addressing (P11#thumbnail-timing, P2#simple-addressing); client behaviour (P11#thumbnail-client).',
  also_add=['P11#thumbnail-timing', 'P11#thumbnail-client', 'P2#simple-addressing'])
U('ll-multicast', 'assignment', 'Placeholder clause only.',
  disp='future', target='Part 4 future version ("will be addressed in future versions", P4#ll-multicast)',
  why='Part 4 has a placeholder note only.')
U('fast-switching', 'assignment', 'Not specified in this edition (note in Part 4).',
  disp='future', target='Part 4 next revision (DASH-IF-IOP feature draft specs/l3d; EDRAP/ESR)',
  why='Part 4 states that fast switching is not specified in this edition; the L3D feature draft is not published.')
U('ad-insertion-sgai', 'assignment', 'Architecture only; signals under study.',
  disp='future', target='Part 5 next edition (server-guided ad insertion signalling)',
  why='Part 5 describes the architecture and lists the signals as under study.')
U('mpd-size-limits', 'assignment', 'IOP v5 sets no limit; the informative note refers to DVB-DASH.',
  status='supported', disp='external', ext='ETSI TS 103 285 (DVB-DASH), MPD structural limits (clause to be verified)',
  cons='No IOP v5 limit; informative note on the DVB-DASH limits (P2#mpd-size-limits).')

# --- Task 2: consistency of the other records with the sources ----------------------------------
U('utc-timing', 'resolved', 'P2#clock-sync, P4#live-sync-service and P3#live-to-ondemand now all recommend (should) a UTCTiming element in a static MPD with MPD@availabilityStartTime; the record still said Part 4 requires it.',
  cons='Dynamic MPDs include UTCTiming with a permitted scheme; order is preference; clients synchronise and use no default time source (P2#clock-sync, P4#live-sync-service); a static MPD with MPD@availabilityStartTime should contain one (P2#clock-sync, P4#live-sync-service, P3#live-to-ondemand); low latency: millisecond-accurate schemes only (P4#ll-so-requirements).',
  incon='', action='', res_add='P2#clock-sync, P4#live-sync-service and P3#live-to-ondemand all recommend UTCTiming in a static MPD with MPD@availabilityStartTime.',
  also_add=['P3#live-to-ondemand'])
U('mpd-profiles', 'claim', 'MPD@profiles is required; the @profiles of Adaptation Sets and Representations are additional, not an alternative.',
  cons='Identifiers in MPD@profiles, and additionally in the @profiles of the Adaptation Sets or Representations to which they apply; no Period@profiles (P2#multi-period-profile-signalling). DASH-IF identifiers (P1#interoperability-points); profiles in use: P3#ondemand-profile, P3#mixed-on-demand, P4#ll-so-general, P2#gap-free-constraints, P5#ad-if5-media-presentation-requirements.')
U('mpd-time-shift-buffer-depth', 'stale', 'P4#availability-window now admits element-level @timeShiftBufferDepth with the same effective value for every Representation of an Adaptation Set.',
  exc='Element-level @timeShiftBufferDepth (segment information, BaseURL) is permitted if its effective value is the same for every Representation of an Adaptation Set (P4#availability-window).')
U('mpd-max-segment-duration', 'claim', 'Part 5 forbids both attributes in DASH-IF ad content MPDs.',
  exc='Neither attribute is present in DASH-IF ad content MPDs (P5#ad-if4d-ad-content-storage); MPD@maxSubsegmentDuration is not otherwise addressed.',
  also_add=['P5#ad-if4d-ad-content-storage'])
U('mpd-suggested-presentation-delay', 'open', 'Part 4 has an Issue: which of MPD@suggestedPresentationDelay and Latency@target the client follows is not specified.',
  incon='When both MPD@suggestedPresentationDelay and Latency@target are present, which one the client follows is not specified (Issue in P4#presentation-delay).', new=True,
  action='Part 4: decide the precedence (recommendation in OQ-09: follow Latency@target in low-latency mode at the live edge, otherwise the suggested presentation delay).',
  also_add=['P4#ll-client'])
U('service-description-latency', 'open', 'The precedence of the suggested presentation delay and Latency@target is open (recorded under mpd-suggested-presentation-delay).',
  also_add=['P4#presentation-delay'])
U('period-connectivity', 'status', 'Part 2 adds shall-not and should rules; "supported" did not fit.',
  status='constrained')
U('period-xlink', 'status', 'Parts 5 and 10 restrict xlink (absent on main and ad content Periods and Adaptation Sets; xlink:actuate onLoad).',
  status='constrained',
  cons='xlink:href absent on the Periods and Adaptation Sets of DASH-IF main and ad content (P5#ad-if2-content-preparation, P5#ad-if4d-ad-content-storage); remote Periods for late binding described for further study (P5#ad-if7c-remote-periods); xlink:actuate onLoad or absent for InbandEventStream and EventStream (P10#inband-general, P10#mpd-events-general).',
  also_add=['P5#ad-if2-content-preparation', 'P5#ad-if4d-ad-content-storage'])
U('period-asset-identifier', 'claim', 'Part 5 recommends (should) an AssetIdentifier with a unique content ID and gives urn:eidr and the DASH-IF scheme as examples; the record named only the DASH-IF scheme.',
  cons='An AssetIdentifier should carry a unique content identifier for main content Periods and ad content (P5#ad-if2-content-preparation, P5#ad-if4d-ad-content-storage); example schemes urn:eidr and, when no other scheme is available, http://dashif.org/guidelines/v5/asset-id (formerly urn:org:dashif:asset-id:2014).')
U('initialization-set', 'status', 'Part 5 recommends an Initialization Set per CMAF Switching Set and @initializationSetRef; InitializationGroup and InitializationPresentation are not used.',
  status='constrained', owner='P5#ad-if2-content-preparation',
  cons='An Initialization Set should be added for every known CMAF Switching Set (P5#ad-if2-content-preparation); the MPD proxy checks it and inserted Adaptation Sets should reference it with @initializationSetRef (P5#ad-if5-media-presentation-requirements).',
  exc='InitializationGroup and InitializationPresentation are not addressed.',
  also_add=['P5#ad-if5-media-presentation-requirements'], also_del=['P5#ad-if2-content-preparation'])
U('adaptation-set-structure', 'claim', 'Part 2 says a CMAF Switching Set is "typically" one Adaptation Set and recommends compatible decoder configurations; only the shared sample timeline is a requirement.',
  cons='A CMAF Switching Set is typically one Adaptation Set (P2#mapping-considerations); the Representations of an Adaptation Set share the sample timeline (P2#timing-sampletimeline) and should be switchable with compatible decoder configurations (P2#representation-general). Media-specific constraints in P7#cmaf-switching-set-definition, P8#audio-constraints, P9#text-tracks.')
U('content-type', 'status', 'Parts 5, 10 and 11 constrain @contentType; Part 10 requires the value meta, which the MPD schemas do not allow (Issue in P11#specific-metadata-tracks).',
  status='constrained', owner='P10#timed-metadata-signalling',
  cons='Present in DASH-IF main and ad content (P5#ad-if2-content-preparation, P5#ad-if4d-ad-content-storage); meta for timed metadata Adaptation Sets (P10#timed-metadata-signalling); image for Thumbnail Tile Adaptation Sets (P11#thumbnail-tile-signalling); selection attribute for text (P9#text-tracks).',
  incon='P10#timed-metadata-signalling requires @contentType meta, which the MPD schemas of ISO/IEC 23009-1 (2022 and 2026) do not allow (Issue in P11#specific-metadata-tracks).', new=True,
  action='Part 10 (published): erratum or next-edition candidate, possibly an MPEG question; recorded also under timed-metadata.',
  also_add=['P9#text-tracks', 'P11#thumbnail-tile-signalling', 'P11#specific-metadata-tracks'], also_del=['P10#timed-metadata-signalling'])
U('role', 'claim', 'Part 7 recommends (should) the DASH role scheme for video; Parts 8 and 9 require it.',
  cons='DASH role scheme required for audio and text (P8#audio-constraints, P9#text-tracks) and recommended for video (P7#content-requirements); values recognised per media type.')
U('labels', 'status', 'Part 8 recommends Label for several Preselections; GroupLabel is not used.',
  status='constrained', cons='Label should be set when there are several audio Preselections (P8#preselection-signalling).', exc='GroupLabel is not addressed.')
U('sap-alignment', 'claim', 'P2#mapping-considerations states no alignment signalling; the action named Part 2 revision 0.4 (now 0.5).',
  cons='@startWithSAP is 1 if present for audio (P8#audio-constraints); @subsegmentAlignment true and @subsegmentStartsWithSAP 1 or 2 for the DASH-IF On-Demand Profile (P3#ondemand-profile); Part 2 states no general alignment signalling for CMAF switching sets (P2#mapping-considerations).',
  action='Part 2: state the alignment signalling for CMAF switching sets once (direction A); not done in revision 0.5.')
U('adaptation-set-switching', 'claim', 'Part 7 also uses the descriptor for LCEVC base and enhancement layers.',
  cons='Representations with different content keys go into different Adaptation Sets, which can be linked by the descriptor (P6#Encryption); LCEVC base- and enhancement-layer Adaptation Sets (P7#LCEVC_BC).',
  also_add=['P7#LCEVC_BC'])
U('mpd-media-presentation-duration', 'claim', 'Part 5 forbids it in DASH-IF ad content MPDs, which use Period@duration.',
  cons='Optional; if present it matches the end of the last Period and can give the duration of the last Period of a static MPD; clients add up the Period durations, taking the last from MPD@mediaPresentationDuration when Period@duration is absent (P2#first-last-period-timing). When both are present they agree (P4#live-to-vod-offering). Not present in DASH-IF ad content MPDs (P5#ad-if4d-ad-content-storage).',
  also_add=['P5#ad-if4d-ad-content-storage'])
U('explicit-addressing', 'claim', 'SegmentTemplate@duration is "should not" (open Issue) with explicit addressing, not "shall not"; combining $Time$ and $Number$ is an interim "should not".',
  cons='@media and @initialization present; $Time$ or $Number$; S@t, S@d, S@r; negative S@r only on the last S; no S@n or @eptDelta, and @duration should not be present (open Issue); restricted MPD updates (P2#explicit-addressing); signalled gaps permitted (P2#signalled-gaps). Low latency: $Number$ or $Time$ with SegmentTimeline (P4#ll-adaptation-set).',
  incon='Whether @duration with a SegmentTimeline is forbidden is open (Issue in P2#explicit-addressing; recommendation OQ-03: shall not).',
  new=True, action='Part 2: editor decision on OQ-03 (P2-R212).')
U('template-variables', 'claim', 'Part 2 has an interim "should not" for $Time$ and $Number$ in one template.',
  cons='Identifiers and format tags listed; at least one of $Time$ and $Number$ in @media; neither in @initialization; $Number$ recommended with simple addressing; @media should not contain both $Time$ and $Number$ (interim rule) (P2#template-variables). Low latency: $Number$, or $Number$ or $Time$ with SegmentTimeline (P4#ll-adaptation-set).',
  exc='$SubNumber$ is not used (P2#segment-addressing-features). Whether ISO/IEC 23009-1 permits $Time$ and $Number$ together is open; interim should-not rule (Issue in P2#template-variables, OQ-02).')
U('ept-delta', 'claim', 'Part 2 states the permitted range of @eptDelta; Part 5 recommends absence at splice points.',
  cons='Required if not zero with simple addressing, greater than -SegmentTemplate@duration and not greater than 0, and @presentationTimeOffset + @eptDelta not negative (P2#simple-addressing); not present with explicit addressing (P2#explicit-addressing); affects the $Time$ value (P2#template-variables); should be absent at splice points (P5#ad-if2-content-preparation); absent in ad content (P5#ad-if4d-ad-content-storage).')
U('presentation-time-offset', 'status', 'Part 2 forbids @presentationTimeOffset with stand-alone text and Part 5 in ad content; "supported" did not fit.',
  status='constrained',
  cons='Maps the sample timeline to the Period start (P2#timing-sampletimeline, P2#segment-time-mapping); not used with stand-alone text (P2#standalone-text-timing); ProducerReferenceTime@presentationTime recommended equal to it (P2#producer-reference-time); set to the earliest presentation time when a live service is converted (P2#static-services, P4#live-to-vod-offering); absent in DASH-IF ad content (P5#ad-if4d-ad-content-storage).',
  also_add=['P5#ad-if4d-ad-content-storage'])
U('quality-ranking', 'status', 'Parts 4 and 7 add should rules.',
  status='constrained',
  cons='Should be used for the low-bitrate Resync Representation (P4#ll-chunked-as); should be present when adaptation-set switching between LCEVC enhancement and base layers is signalled (P7#LCEVC_BC).')
U('container-profiles', 'claim', 'smds "shall" be listed in @segmentProfiles when carried; lmsg "should" be listed, and if listed the last Segment carries it.',
  cons='A single-moof Segment may carry the smds brand, which is then listed in @segmentProfiles (P4#ll-segment-as); @segmentProfiles should list lmsg, and if it does the last Segment carries it (P4#live-mpd-last-segment); @containerProfiles not addressed.')
U('bandwidth', 'claim', 'Parts 7 and 11 add @bandwidth rules (LCEVC enhancement layer, trick-mode Representations).',
  also_add=['P7#LCEVC_BC', 'P11#trick-mode-adaptation-sets'])
U('sub-representation', 'stale', 'The exception now has its Part 11 anchor.',
  exc='Trick modes with SubRepresentation and ssix are not specified in this edition (P11#trick-mode-general).')
U('mpd-updates', 'stale', 'Part 11 adds the MPD Patch requirement, and Part 4 and Part 11 state that a restart is not a permitted update.',
  exc='MPD Patch is not profiled; services that use it also offer the complete MPD (P11#mpd-patch). A restart with a new MPD@availabilityStartTime is not a permitted update (P4#live-mpd-update-constraints, P11#restart).',
  also_add=['P11#mpd-patch', 'P11#restart'])
U('profile-dashif-low-latency', 'claim', 'Part 4 has no "Q2"; the question is OQ-14 (keep the identifier, prepare a registry entry, Part 1 erratum E-P1-3). Registration status checked 2026-12-24: not registered. The profile carries requirements, so "constrained".',
  status='constrained',
  incon='Not listed in P1#annex-interoperability-points and not registered in the DASH-IF identifier registry (checked 2026-12-24); host www.dashif.org unlike P3#ondemand-profile and P2#gap-free-constraints (OQ-14).',
  action='Keep the identifier unchanged (OQ-14 recommendation); Part 1 erratum candidate E-P1-3 and registry entry (prepared, not submitted).')
U('profile-dashif-legacy', 'claim', 'Part 2 excepts both the DASH-IF On-Demand and the mixed on-demand identifiers.',
  cons='Maintained for reference only (P1#annex-interoperability-points), not redefined by IOP v5 except the DASH-IF On-Demand and mixed on-demand identifiers, which Part 3 specifies (P2#cmaf-exceptions, P3#ondemand-profile, P3#mixed-on-demand); legacy audio points (P8#legacy-interoperability-points).',
  also_add=['P3#ondemand-profile', 'P3#mixed-on-demand'])
U('profile-other-iso', 'claim', 'Only the MPEG-2 TS profiles are forbidden; the other ISO/IEC 23009-1 profiles are not excluded by an identifier rule.',
  cons='MPEG-2 TS based profile identifiers are not used; the other ISO/IEC 23009-1 profiles are outside the CMAF assumption but not excluded by an identifier rule, and content that signals them also conforms to Part 2 (P2#cmaf-exceptions).')
U('profile-dashif-ad-content', 'status', 'DASH-IF ad content is a format with shall rules; the signalling modality differs ("may be annotated" against "should contain").',
  status='constrained',
  cons='DASH-IF ad content: complete static single-Period MPD with the DASH profile for CMAF content, presentation time anchored at 0; identifier annotation (P5#ad-if4d-ad-content-storage).',
  incon='P5#ad-if4d-ad-content-storage says the content "may be annotated" with the identifier and also that the MPD "should contain" it; the identifier is not listed in P1#annex-interoperability-points.', new=True,
  action='Part 5 (published): erratum or next-edition candidate (one modality); Part 1 listing.')
U('playback-rate', 'status', 'Part 4 requires at least one of @min and @max when PlaybackRate is present.',
  status='constrained', cons='Optional; if present, at least one of @max and @min; clients stay within the rates (P4#ll-so-requirements, P4#ll-client).')
U('resync', 'status', 'Part 4 recommends Resync with prescribed parameter values.', status='constrained')
U('service-description', 'claim', 'ServiceDescription@id is required, not only preferred.',
  cons='At least one ServiceDescription in low-latency services, recommended on the MPD level, otherwise in every Period; ServiceDescription@id required; Scope optional; other parameters permitted; DVB scope URN (P4#ll-so-requirements, P4#ll-service-description, P4#ll-dvb). Which description applies when both MPD and Period carry one is not specified (P4#ll-client; OQ-08).')
U('availability-time-offset', 'claim', 'In static presentations @availabilityTimeOffset "should not" be present; clients ignore it.',
  cons='Several applying values on distinct levels or mechanisms are additive, not overwritten (ED-12 supplement D5); effective value defined per delivery path, without double counting of inherited values (P2#availability-time-offset); same effective value for every Representation of an Adaptation Set, Adaptation Set level recommended, recommended absent in static MPDs, where clients ignore it (P2#segment-availability-general). Low latency: greater than 0 and below the maximum Segment duration in Chunked Adaptation Sets (P4#ll-chunked-as), absent in Segment Adaptation Sets (P4#ll-segment-as), parsed by clients (P4#ll-client); set on BaseURL by the ad MPD proxy (P5#ad-if5-mpd-proxy-guidelines).')
U('availability-time-complete', 'claim', 'The value true "should not" be signalled explicitly.',
  cons='Only on an element that also gives @availabilityTimeOffset; false only with a positive finite effective offset; true recommended not to be signalled (default) (P2#availability-time-complete). Effective value false in Low-Latency Chunked Adaptation Sets (P4#ll-chunked-as); absent in Low-Latency Segment Adaptation Sets (P4#ll-segment-as); clients parse it (P4#ll-client).')
U('end-of-live', 'claim', 'The end is defined by Period@duration of the last Period or by MPD@mediaPresentationDuration.',
  cons='End of the presentation by Period@duration of the last Period or by MPD@mediaPresentationDuration, remove MPD@minimumUpdatePeriod, stop updates; MPD@type can become static (P4#live-mpd-end); last Segment signalled by an MPD update, lmsg or the last-segment-number descriptor (P4#live-mpd-last-segment); transition at the same MPD URL (P4#live-to-vod-transition).')
U('profile-isoff-live', 'claim', 'No IOP v5 rule names the live profile; P4#live-introduction names only the DVB profile.',
  cons='Live-profile Segment structures (simple and explicit addressing) permitted for on-demand (P3#ondemand-live-profile-structures); identifier given as an example of per-Adaptation-Set signalling in mixed content (P3#mixed-on-demand); no IOP v5 rule names the profile or its extended variant.',
  also_del=['P4#live-introduction'])
U('audio-aac', 'status', 'Part 8 adds IOP rules (at least one basic stereo HE-AACv2 Level 2 Adaptation Set; SBR signalling).',
  status='constrained',
  cons='At least one basic stereo HE-AACv2 Level 2 Adaptation Set when audio is present; SAP, channel configuration and SBR signalling rules; multichannel (P8#codecs-heaacv2, P8#codecs-heaacv2-multichannel, P8#media-profiles).')
for _a in ('audio-dolby', 'audio-dts', 'audio-mpegh', 'audio-usac'):
    U(_a, 'status', 'The home clause adds shall rules on MPD signalling beyond the codec specification; "supported" did not fit the definition.', status='constrained')
U('cmaf-video-profiles', 'status', 'Part 7 adds shall rules for video tracks and Adaptation Sets; the open inconsistency remains and has an erratum candidate (E-P7-1, Part 7 5.1.1 candidate, not on this branch).',
  status='constrained',
  action='Part 7 (published): erratum candidate E-P7-1 ("Non-CMAF video profiles, such as those of DASH-IF IOP v4.3, are not part of the present document"), prepared on a maintenance branch; Part 2 keeps the exclusion.')
U('live-to-vod', 'open', 'Part 4 has an open Issue on whether the MPD update constraints apply to the update that makes the MPD static (OQ-10).',
  incon='Whether the MPD update constraints apply to the content changes made together with the change of MPD@type to static is open (Issue in P4#live-to-vod-transition, OQ-10).', new=True,
  action='Editor decision on OQ-10 (keep P4-R240, narrow the Issue); residual MPEG question M-4.')
U('edit-lists', 'claim', 'P2#timing-sampletimeline fixes the MPD reading after the edit list.',
  exc='Outside producer reference time, Part 2 states only that MPD timing values are presentation times after the edit list (P2#timing-sampletimeline); the prft reading with edit lists is open (D-T-05, OQ-01).',
  also_add=['P2#timing-sampletimeline'])
U('mpd-level-content-protection', 'claim', 'Part 6 permits @ref/@refId referencing between Adaptation Set descriptors; only MPD- and Period-level placement is excluded.',
  name='MPD- and Period-level ContentProtection',
  cons='Descriptors are on the Adaptation Set level (P6#SignalingContent, P6#SignalingDRM), which excludes the later-edition MPD- and Period-level form; referencing with @ref and @refId between Adaptation Set descriptors with the same @schemeIdUri is permitted (P6#SignalingDRM).',
  action='Part 6 (next edition): decide on MPD- and Period-level placement.')
U('robustness', 'status', 'Part 6 adds client shall rules (fallback, highest robustness level).', status='constrained',
  cons='Robustness level per DRM system; client fallback to other Adaptation Sets and enforcement of the highest robustness level (P6#SignalingDRM, P6#Compliances).')
U('output-protection', 'status', 'Part 6 requires Adaptation Set level and enforcement of the highest HDCP version.', status='constrained',
  cons='urn:mpeg:dash:output-protection:hdcp:2020 with the minimum HDCP version, on the Adaptation Set level only; clients enforce the highest HDCP version (P6#SignalingHDCP).')
U('key-rotation', 'status', 'Part 6 adds shall rules (new license request, new Period).', status='constrained')
U('eccp', 'status', 'ECCP is a set of restrictions defined by Part 6 itself.', status='constrained',
  cons='P6#ECCPConstraintsDASH, P6#ECCPConstraintsProtection, P6#ECCPConstraintsTransport, P6#ECCPConstraintsAccess, P6#ECCPClient.')
U('dashif-cps-extensions', 'status', 'The elements are defined by Part 6 with should and shall rules.', status='constrained')
U('text-imsc1', 'claim', '"One document per Segment" is a description ("typically"), not a requirement; Part 9 says text should not be chunked.',
  cons='stpp.ttml.im1t / im1i; text should not be chunked; empty documents during periods of no content (P9#text-cmaf-media-profiles, P9#chunks-and-gaps).')
U('timed-metadata', 'resolved', 'The Part 10/11 split is decided: Part 11 adds no rule for metadata tracks. A new inconsistency is the @contentType value meta.',
  incon='P10#timed-metadata-signalling requires @contentType meta, which the ISO/IEC 23009-1 MPD schemas do not allow (Issue in P11#specific-metadata-tracks).', new=True,
  res_add='P11#specific-metadata-tracks now states the boundary: Part 11 adds no rule for metadata tracks, which follow Part 10.',
  action='Part 10 (published): erratum or next-edition candidate on the @contentType value; possibly an MPEG question.')

# --- Campaign 11: recommendations of the editor review package (category 2), on acceptance ---------
U('explicit-addressing', 'resolved', 'Recommendation 2.6 (OQ-03): SegmentTemplate@duration shall not be present with a SegmentTimeline (P2-R212); the Issue is replaced by a Note.',
  cons='@media and @initialization present; $Time$ or $Number$; S@t, S@d, S@r; negative S@r only on the last S; no S@n or @eptDelta, and no @duration (P2#explicit-addressing); restricted MPD updates (P2#explicit-addressing); signalled gaps permitted (P2#signalled-gaps). Low latency: $Number$ or $Time$ with SegmentTimeline (P4#ll-adaptation-set).',
  incon='', action='', res_add='P2#explicit-addressing: @duration shall not be present with a SegmentTimeline (OQ-03).')
U('mpd-suggested-presentation-delay', 'resolved', 'Recommendation 2.10 (OQ-09): in low-latency mode at the live edge the client follows Latency@target, otherwise MPD@suggestedPresentationDelay (P4-R277); the Issue is replaced.',
  incon='', action='', res_add='P4#presentation-delay states which of MPD@suggestedPresentationDelay and Latency@target the client follows (OQ-09).')
U('service-description-latency', 'resolved', 'The precedence of the suggested presentation delay and Latency@target is stated (P4-R277, OQ-09); levels and multiplicity of ServiceDescription (P4-R279, OQ-08 items 1 and 2) and latency control across Period boundaries (P4-R280 to P4-R282, OQ-13) are added.',
  incon='', action='', res_add='P4#presentation-delay (precedence, OQ-09), P4#ll-so-requirements (levels and at most one per Scope, OQ-08) and P4#ll-client (Period boundaries, OQ-13).')
U('live-to-vod', 'status', 'Recommendation 2.11 (OQ-10): IOP v4.3 clause 4.6.4 is cited as a source of the transition at the same MPD URL, and the Issue is narrowed to the ISO/IEC 23009-1 update constraints.',
  incon='Whether the ISO/IEC 23009-1 MPD update constraints apply to the content changes made together with the change of MPD@type to static is open (narrowed Issue in P4#live-to-vod-transition, OQ-10).',
  action='Residual MPEG question M-4 (not submitted).')
U('profile-dashif-low-latency', 'status', 'Recommendation 2.15 (OQ-14): the identifier is used exactly as written in r8, including www., and compared as a string (P4#ll-so-general).',
  incon='Not listed in P1#annex-interoperability-points and not registered in the DASH-IF identifier registry (registered: no, checked 2026-12-24).',
  action='Part 1 erratum candidate E-P1-3 and registry entry (prepared, not submitted).')
U('thumbnails', 'claim', 'Recommendation 2.3 (OQ-21): P2#cmaf-exceptions states that @timescale and @codecs may be absent in a Thumbnail Tile Adaptation Set (P2-R216, IOP v4.3 6.2.6).',
  also_add=['P2#cmaf-exceptions'])
U('profile-dashif-mixed', 'claim', 'Recommendation 2.7 (OQ-05): the @profiles attribute that signals the structure identifier of an Adaptation Set also contains http://dashif.org/guidelines/dash-if-mixed (P3-R041), checked by P3_MIXED_IDENTIFIER_MISSING.')
U('producer-reference-time', 'claim', 'Recommendation 2.8 (OQ-07): the prft flags correspond to @type as in r8 (0 for encoder, 24 for captured); the Issue is narrowed to application.')


# --- Campaign 12: editor decisions implemented (instruction blocks A to E) --------------------------
U('content-type', 'resolved', 'Editor decision Q3: a Part 10 timed metadata Adaptation Set has @contentType application, an approved technical correction of Part 10; the published Part 10 5.0.0 says meta until the corrected edition is published.',
  cons='Present in DASH-IF main and ad content (P5#ad-if2-content-preparation, P5#ad-if4d-ad-content-storage); application for timed metadata Adaptation Sets (P10#timed-metadata-signalling as corrected by editor decision Q3; the published 5.0.0 says meta, P11#specific-metadata-tracks); image for Thumbnail Tile Adaptation Sets (P11#thumbnail-tile-signalling); selection attribute for text (P9#text-tracks).',
  incon='', action='Part 10: publish the technical correction of decision Q3; the Part 12 check P12-10-MPD-01 is experimental until then.',
  res_add='Decision Q3: application for timed metadata Adaptation Sets (P11#specific-metadata-tracks).')
U('timed-metadata', 'resolved', 'Editor decision Q3: @contentType application for timed metadata Adaptation Sets (technical correction of Part 10, not yet published).',
  incon='', action='Part 10: publish the technical correction of decision Q3 (P12-10-MPD-01 experimental until then).',
  res_add='Decision Q3 settles the @contentType value (application).')
U('producer-reference-time', 'status', 'The Issue on the prft media time and edit lists is now a note "ISO verification pending" (V-20).',
  exc='Whether prft media_time is counted before or after the edit list awaits ISO verification (V-20, note in P2#producer-reference-time).')
U('edit-lists', 'status', 'The prft reading with edit lists awaits ISO verification (V-20).',
  exc='Outside producer reference time, Part 2 states only that MPD timing values are presentation times after the edit list (P2#timing-sampletimeline); the prft reading with edit lists awaits ISO verification (V-20, note in P2#producer-reference-time; D-T-05).')
U('live-to-vod', 'status', 'The narrowed Issue is now a note "ISO verification pending" (V-22).',
  incon='Whether the ISO/IEC 23009-1 MPD update constraints apply to the content changes made together with the change of MPD@type to static awaits ISO verification (V-22, note in P4#live-to-vod-transition).',
  action='MPEG clarification package (M-4), if the verification does not settle it.')
U('template-variables', 'status', 'The Issue on $Time$ and $Number$ in one template is now a note "ISO verification pending" (V-08).',
  exc='$SubNumber$ is not used (P2#segment-addressing-features). Whether ISO/IEC 23009-1 permits $Time$ and $Number$ together awaits ISO verification (V-08, note in P2#template-variables); interim should-not rule, reported as an experimental warning.')
U('explicit-addressing', 'status', 'Decision 2.6 as qualified by the editor: SegmentTemplate@duration with a SegmentTimeline stays should not until ISO verification (V-08); P12-2-MPD-86 is experimental.',
  incon='Whether ISO/IEC 23009-1 prohibits SegmentTemplate@duration with a SegmentTimeline awaits ISO verification (V-08, note in P2#explicit-addressing); interim should not.',
  action='Q4 verification (V-08); shall not only if ISO prohibits it or as a recorded additional IOP constraint.')
U('mpd-anchors', 'status', 'The Issue on #t= is now a note "ISO verification pending" (V-14).',
  incon='For a dynamic MPD with Period@start, the reference point of #t= and the handling of a time in a gap between Periods await ISO verification (V-14, note in P11#mpd-anchors; IOP v5 issue #77).')

# --- Campaign 12 supplement, decision D3: Annexes Y and Z are not part of the published Part 1 5.0.0 ---------
# The web edition of Part 1 reproduces 5.0.0 without them; they are kept in the next technical edition of Part 1
# (development candidate). References to their anchors go to the published clause 7 or to the media parts.
U('mpd-profiles', 'stale', 'Part 1 Annex Y (identifier types) is not part of the published 5.0.0 and left the web edition (decision D3); the DASH-IF identifiers are in P1#dash-if-identifiers.',
  also_del=['P1#identifier-types-23009'], also_add=['P1#dash-if-identifiers'])
U('mpd-descriptors', 'stale', 'Part 1 Annex Y (identifier types) is not part of the published 5.0.0 and left the web edition (decision D3); scheme identifiers are catalogued as P1#dash-if-identifiers describes.',
  also_del=['P1#identifier-types-23009'], also_add=['P1#dash-if-identifiers'])
U('mime-codecs', 'stale', 'The home was Part 1 Annex Y.2.2 (identifier types), which is not part of the published 5.0.0 and left the web edition (decision D3); the constraints are in the media parts, so the home is P7#content-requirements.',
  owner='P7#content-requirements', also_del=['P7#content-requirements'])

# Anchors whose requirements all belong to the feature (for requirement and check tracing).
OWN_ALL = {
 'explicit-addressing': ['P2#explicit-addressing', 'P2#explicit-period-start'],
 'simple-addressing': ['P2#simple-addressing', 'P2#simple-addressing-inaccuracy', 'P2#simple-period-start', 'P2#simple-to-explicit'],
 'indexed-addressing': ['P2#indexed-addressing', 'P2#index-segment-structure', 'P2#indexed-period-start', 'P3#ondemand-profile'],
 'addressing-modes': ['P2#segment-information-general', 'P2#segment-information-inheritance', 'P3#segment-information-derivation', 'P4#live-segment-derivation'],
 'period-connectivity': ['P2#period-connectivity-general', 'P2#segment-overlap-period-connectivity'],
 'period-continuity': ['P2#period-continuity'],
 'period-boundary-samples': ['P2#samples-on-period-boundaries'],
 'clock-drift': ['P2#clock-drift-general', 'P2#clock-drift-workarounds'],
 'timescale-limits': ['P2#timescale-constraints'],
 'xml-durations': ['P2#xml-duration-constraints'],
 'utc-timing': ['P2#clock-sync', 'P4#live-sync-client', 'P4#live-sync-background'],
 'availability-window': ['P2#segment-availability-general', 'P4#availability-window', 'P4#live-timing-model', 'P4#live-edge'],
 'time-shift-buffer': ['P4#time-shift-buffer'],
 'mpd-suggested-presentation-delay': ['P4#presentation-delay'],
 'mpd-refresh': ['P4#live-mpd-refreshes', 'P4#live-mpd-snapshot-validity'],
 'end-of-live': ['P4#live-mpd-end', 'P4#live-mpd-last-segment'],
 'live-to-vod': ['P4#live-to-vod', 'P4#live-to-vod-scenarios', 'P4#live-to-vod-offering', 'P4#live-to-vod-scheduled', 'P4#live-to-vod-transition', 'P4#live-to-vod-client', 'P3#live-to-ondemand'],
 'segment-based-mpd-updates': ['P4#live-segment-based-requirements'],
 'll-segment-adaptation-set': ['P4#ll-segment-as'],
 'cmaf-chunked-delivery': ['P4#ll-chunked-as'],
 'resync': ['P4#ll-resync'],
 'll-client': ['P4#ll-client', 'P4#ll-client-guidelines-general', 'P4#ll-latency-control'],
 'mpd-static': ['P2#static-services', 'P3#common-mpd-requirements'],
 'mpd-updates': ['P2#mpd-updates', 'P4#live-updates-requirements', 'P4#live-mpd-update-constraints', 'P4#live-mpd-add-content', 'P4#live-mpd-remove-content', 'P4#live-updates-preliminaries'],
 'segment-gaps': ['P2#signalled-gaps', 'P2#gap-client-behaviour'],
 'text-standalone': ['P2#standalone-text-timing'],
 'subsegments': ['P2#subsegment-information'],
 'bandwidth': ['P2#bandwidth-signalling'],
 'necessary-segment-references': ['P2#necessary-references-static', 'P2#necessary-references-dynamic', 'P2#unnecessary-segment-references'],
 'mpd-timeline': ['P2#timing-model-general', 'P2#timing-model-differences', 'P2#mpd-timeline'],
 'sample-timeline': ['P2#timing-sampletimeline', 'P2#segment-time-mapping'],
 'producer-reference-time': ['P2#producer-reference-time', 'P4#ll-prft', 'P4#ll-prft-linkage'],
 'low-latency-live': ['P4#ll-so-general', 'P4#ll-legacy', 'P4#ll-dvb', 'P4#ll-definitions', 'P4#ll-adaptation-set'],
 'service-description': ['P4#ll-service-description'],
 'profile-isoff-on-demand': ['P3#client-operation'],
 'profile-isoff-live': ['P3#ondemand-live-profile-structures'],
 'profile-dashif-mixed': ['P3#mixed-on-demand'],
 'profile-dashif-low-latency': ['P4#ll-so-general'],
 'dynamic-mpd-live': ['P2#dynamic-services', 'P4#live-overview', 'P4#live-segment-derivation', 'P4#live-download-background'],
 'period-timing': ['P2#period-timing-general', 'P2#first-last-period-timing', 'P3#period-timing', 'P4#live-period-timing'],
 'multi-period': ['P2#good-multi-period', 'P2#multi-period-profile-signalling'],
 'live-client-join': ['P4#live-client-joining', 'P4#live-client-general'],
 'live-robustness': ['P4#live-robustness', 'P4#live-robust-general', 'P4#live-robust-http', 'P4#live-robust-segment-unavailability', 'P4#live-robust-encoder-failure', 'P4#live-robust-redundancy', 'P4#ll-failover'],
 'period-splitting': ['P2#period-splitting-general', 'P2#how-to-split', 'P2#non-equal-length-tracks-general', 'P2#cutting-strategy', 'P2#padding-strategy', 'P2#period-splitting-strategy', 'P2#mixed-strategy', 'P2#strategy-selection'],
 'cmaf-container': ['P2#cmaf-structural-model', 'P2#cmaf-exceptions', 'P2#mapping-considerations', 'P2#cmaf-to-dash-intro', 'P2#dashif-media-presentation'],
 'mpd-descriptors': ['P2#content-annotation'],
 'base-url': ['P2#locations', 'P2#mpd'],
 'adaptation-set-structure': ['P2#representation-general'],
 'segment-list': ['P2#segment-list'],
 'segment-timeline-extensions': ['P2#segment-addressing-features'], 'segment-sequences': ['P2#segment-addressing-features'],
 'template-variables': ['P2#template-variables'],
 'mpd-max-segment-duration': ['P2#segment-durations'],
 'availability-time-offset': ['P2#availability-time-offset'],
 'availability-time-complete': ['P2#availability-time-complete'],
 'profile-gap-free': ['P2#gap-free-constraints'],
 'profile-dashif-ondemand': ['P3#ondemand-profile', 'P3#ondemand-profile-mpd', 'P3#ondemand-presence-rules', 'P3#ondemand-thumbnails'],
 # Part 11 (revision 0.2)
 'trick-mode-attributes': ['P11#trick-mode-general', 'P11#trick-mode-adaptation-sets', 'P11#trick-mode-client', 'P11#trick-mode-live', 'P11#trick-mode-live-to-vod'],
 'thumbnails': ['P11#thumbnail-general', 'P11#thumbnail-tile-signalling', 'P11#thumbnail-timing', 'P11#thumbnail-client'],
 'mpd-patching': ['P11#mpd-patch'],
 'cmcd': ['P11#cmcd'],
 'content-steering': ['P11#content-steering'],
 'request-params': ['P11#url-parameters'],
 'varsub': ['P11#url-parameters'],
}

# Parts with a requirement inventory (docs/reconciliation/partNN/requirements.yaml).
INVENTORY_PARTS = (2, 3, 4, 11)
# Assignment of a feature (task C of campaign 10): every record has exactly one.
DISPOSITIONS = {
    'part': 'an IOP v5 part is authoritative (home clause)',
    'external': 'an external specification is authoritative; the home, if any, is the IOP v5 pointer',
    'unsupported': ('not supported in IOP v5 (no interoperability is described; one-line rationale); this is not a '
                    'prohibition: MPEG-DASH permits the feature, content can use it outside the IOP v5 claim, and '
                    'IOP v5 clients need not support it'),
    'future': 'future enhancement (target part and work item)',
}
# Coverage verdicts of the feature coverage matrix, from strongest to weakest.
VERDICTS = {
    'checked': 'IOP v5 text with requirements (or a published part) and at least one active Part 12 statement',
    'specified': 'IOP v5 text with requirements (or a published part), no active Part 12 statement',
    'informative': 'IOP v5 home without a traced requirement (informative text or note)',
    'by reference': 'external specification; IOP v5 adds no requirement (Part 12 statements of the external rules are counted)',
    'not supported': 'not supported in IOP v5',
    'future': 'future enhancement',
}

# Requirement sentences whose text does not name the feature (for example "If used, @value shall be
# set to 1"), assigned by hand. Prefer the feature_ids column of the Part 12 catalogue; this table is
# kept for requirements without a Part 12 statement.
EXTRA_REQ: dict[str, list[str]] = {
    # Campaign 10: the hand assignments were moved into the feature_ids column of
    # docs/reconciliation/part12/check-catalogue.csv (rows of the requirements concerned).
}

# Part 12 statements whose features are assigned by hand. Prefer the feature_ids column of the Part 12
# catalogue (the campaign 9 and 10 assignments of Parts 3, 5, 7, 8 and 9 are there).
P12_FEATURES: dict[str, list[str]] = {
    # Campaign 10: moved into the feature_ids column of docs/reconciliation/part12/check-catalogue.csv.
}


# CMAF exceptions and exclusions, as listed in P2#cmaf-exceptions (direction A). An exception permits
# the deviation for the Adaptation Set concerned; an exclusion is not used in IOP v5.
CMAF = {
    'text-standalone': ('exception', 'Stand-alone IMSC1 or WebVTT files, where a part or profile permits them; timing in P2#standalone-text-timing. Part 9 does not permit them (P9#scope).'),
    'text-non-cmaf': ('exception', 'The non-CMAF text profiles of IOP v4.3 to which Part 9 refers (P9#text-cmaf-media-profiles).'),
    'audio-non-cmaf': ('exception', 'Audio formats of IOP v4.3 without a CMAF media profile that Part 8 lists (P8#media-profiles).'),
    'thumbnails': ('exception', 'Image Segments of thumbnail Adaptation Sets, not CMAF Segments (P11#thumbnail-tracks, placeholder).'),
    'cmaf-chunked-delivery': ('exception', 'Legacy low-latency chunked Adaptation Sets need not conform to the DASH profile for CMAF content; their tracks are CMAF-compliant (P4#ll-legacy).'),
    'content-component': ('exclusion', 'Multiplexed Representations; ContentComponent is not used in any addressing mode.'),
    'profile-other-iso': ('exclusion', 'Other ISO/IEC 23009-1 profiles, in particular the MPEG-2 TS based profiles.'),
    'cmaf-video-profiles': ('exclusion', 'Non-CMAF video profiles of IOP v4.3 (P7#cmaf-media-profiles still refers to them; see the inconsistency table).'),
    'profile-dashif-legacy': ('exclusion', 'Identifiers of earlier DASH-IF interoperability points, listed for reference in P1#annex-interoperability-points.'),
}


# ---------------------------------------------------------------------------
# Engine: everything below derives from the records above and the sources.
# ---------------------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]
CSV_OUT = ROOT / 'docs/editor-candidate/feature-inventory-review.csv'
INC_OUT = ROOT / 'specs/part13-feature-inventory/02-inventory-tables.inc.md'
COVER_OUT = ROOT / 'docs/editor-candidate/feature-coverage-check.md'
MATRIX_CSV = ROOT / 'docs/editor-candidate/c10/feature-coverage-matrix.csv'
MATRIX_MD = ROOT / 'docs/editor-candidate/c10/feature-coverage-matrix.md'
MATRIX_INC = ROOT / 'specs/part13-feature-inventory/04-coverage-matrix.inc.md'
CATALOGUE = ROOT / 'docs/reconciliation/part12/check-catalogue.csv'
EXAMPLES = ROOT / 'tests/executable-examples.yaml'
SEED = ROOT / 'rag/features/feature-inventory.yaml'
# Commit of the sources that the records reflect, and the counts of the review of bc76d78.
BASIS = '34c82df'
# Revisions of the parts at BASIS (named in the generated text).
BASIS_REVS = 'Part 2 revision 0.5, Part 3 revision 0.4, Part 4 revision 0.7, Part 11 revision 0.2, Part 12 revision 0.9'
BEFORE = {'features': 182, 'supported': 49, 'constrained': 82, 'excluded': 10, 'not addressed': 41,
          'inconsistencies': 43, 'contradictions': 19, 'with_checks': 74, 'p2p4_homed': 85, 'p2p4_without_check': 15}


def sid_key(sid):
    m = re.match(r'P12-(\d+)-([A-Z]+)-(\d+)', sid)
    return (int(m.group(1)), m.group(2), int(m.group(3))) if m else (99, sid, 0)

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


LEVELS = {}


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
                    LEVELS.setdefault(part, []).append((anchor, len(ln) - len(ln.lstrip('#'))))
                else:
                    m2 = HHTML.search(ln)
                    if m2:
                        anchor = m2.group(1)
                acc.append((anchor, ln))
        lines[part] = acc
    return lines


def refs_of(f):
    out = []
    txt = ' '.join([f['owner'], f['cons'], f['exc'], f['incon'], f['res'], ' '.join(f['also'])])
    for p, a in REF.findall(txt):
        r = (int(p), a)
        if r not in out:
            out.append(r)
    return out


def parse_ref(s):
    p, a = s.split('#')
    return int(p[1:]), a


AGREEMENT = {}


def agreement_of(r):
    """agreed, editor-resolved or open, from the agreement field of an inventory requirement (the same
    reading as the class rule of tools/conformance/part12_catalogue.py)."""
    a = (r.get('agreement') or '').strip().lower()
    if a.startswith('editor-resolved'):
        return 'editor-resolved'
    if a.startswith(('agreed', 'published', 'change request r8', 'pre-published')) and 'not agreed' not in a:
        return 'agreed'
    return 'open'


PUBLISHED = (1, 5, 6, 7, 8, 9, 10)


def disposition(f):
    return f['disp'] or ('part' if f['owner'] else '')


def verdict(f):
    d = disposition(f)
    if d == 'unsupported':
        return 'not supported'
    if d == 'future':
        return 'future'
    hp = int(f['owner'][1:].split('#')[0]) if f['owner'] else None
    normative = bool(f['_reqs']) or (hp in PUBLISHED and f['status'] != 'not addressed')
    if d == 'external' and not f['_reqs']:
        return 'by reference'
    if not normative:
        return 'informative'
    return 'checked' if f['_stm'] else 'specified'


def agreement_cell(f):
    c = collections.Counter(AGREEMENT[r] for r in f['_reqs'])
    if not f['_reqs']:
        hp = int(f['owner'][1:].split('#')[0]) if f['owner'] else None
        return 'published' if hp in PUBLISHED and disposition(f) in ('part', 'external') and f['status'] != 'not addressed' else ''
    return ', '.join(f'{k} {c[k]}' for k in ('agreed', 'editor-resolved', 'open') if c[k])


def check_dispositions():
    errors = []
    for f in FEATURES:
        d = disposition(f)
        if d not in DISPOSITIONS:
            errors.append(f"{f['id']}: no assignment (part, external, unsupported or future)")
            continue
        if d == 'part' and not f['owner']:
            errors.append(f"{f['id']}: assigned to a part without a home anchor")
        if d == 'external' and not f['ext']:
            errors.append(f"{f['id']}: external assignment without the external specification")
        if d == 'future' and not f['target']:
            errors.append(f"{f['id']}: future enhancement without a target")
        if d in ('unsupported', 'future') and not f['why']:
            errors.append(f"{f['id']}: {d} without a rationale")
        if d in ('unsupported', 'future') and f['status'] != 'not addressed':
            errors.append(f"{f['id']}: {d} but status {f['status']}")
        if d in ('part', 'external') and f['status'] == 'not addressed':
            errors.append(f"{f['id']}: assigned to {d} but status not addressed")
    return errors


def analyse():
    lines = source_lines()
    anchors = {p: {a for a, _ in L if a} for p, L in lines.items()}

    def within(ref):
        """The anchor and the anchors of its subclauses (by heading level)."""
        p, a = ref
        out, level = set(), None
        for anc, lvl in LEVELS.get(p, []):
            if level is None:
                if anc == a:
                    level = lvl
                    out.add((p, anc))
            elif lvl is not None and lvl <= level:
                break
            else:
                out.add((p, anc))
        return out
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
    # Requirements of Parts 2 to 4 and Part 12 statements; retired ones are skipped.
    req, retired_req = {}, set()
    for p in INVENTORY_PARTS:
        y = yaml.safe_load((ROOT / f'docs/reconciliation/part{p:02d}/requirements.yaml').read_text(encoding='utf-8'))
        for r in y['requirements']:
            if r.get('status') == 'retired':
                retired_req.add(r['id'])
                continue
            req[r['id']] = (p, r.get('anchor'), r.get('text') or '')
            AGREEMENT[r['id']] = agreement_of(r)
    cat = collections.defaultdict(list)
    by_feature = collections.defaultdict(list)
    with open(CATALOGUE, encoding='utf-8') as fh:
        for row in csv.DictReader(fh):
            if row['statement_state'] == 'retired' or row['requirement_id'] in retired_req:
                continue
            cat[row['requirement_id']].append(row)
            for fid in row['feature_ids'].split() + P12_FEATURES.get(row['proposed_statement_id'], []):
                by_feature[fid].append(row)
                if fid not in seen:
                    errors.append(f"{row['proposed_statement_id']}: feature_ids names unknown feature {fid}")
    known = set(seen)
    for k, v in list(EXTRA_REQ.items()) + list(P12_FEATURES.items()):
        errors += [f'{k}: unknown feature {fid}' for fid in v if fid not in seen]
    for path, key in ((EXAMPLES, 'examples'), (SEED, 'features')):
        data = yaml.safe_load(path.read_text(encoding='utf-8')) or {}
        for e in data.get(key) or []:
            ids = e.get('covers_features', []) if key == 'examples' else [e['id']]
            for fid in ids:
                if fid not in known:
                    errors.append(f"{path.relative_to(ROOT)}: {e['id']} names {fid}, which is no Part 13 feature")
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
        refset = {r for r in refs_of(f) if r[0] in INVENTORY_PARTS}
        allset = {parse_ref(x) for x in OWN_ALL.get(f['id'], [])}
        reqs, rows, codes = [], [], set()
        for rid, (p, a, t) in req.items():
            if (p, a) in allset or ((p, a) in refset and rx.search(t)) or f['id'] in EXTRA_REQ.get(rid, ()):
                reqs.append(rid)
                rows += cat.get(rid, [])
        bound = by_feature.get(f['id'], [])
        reqs += [r['requirement_id'] for r in bound if r['requirement_id'] in req and r['requirement_id'] not in reqs]
        rows += bound
        stm = {}
        for row in rows:
            stm.setdefault(row['proposed_statement_id'], (row['proposed_statement_id'], row['coverage'], row['agreement_status']))
            codes.update(row['validator_code'].split())
        # Inventory order (part, then number), also for requirements bound through feature_ids.
        order = {rid: i for i, rid in enumerate(req)}
        f['_reqs'] = reqs = sorted(set(reqs), key=lambda rid: order[rid])
        f['_stm'] = sorted(stm.values(), key=lambda s: sid_key(s[0]))
        f['_codes'] = sorted(codes)
        home = within(parse_ref(f['owner'])) if f['owner'] else set()
        f['_home_reqs'] = [rid for rid in reqs if (req[rid][0], req[rid][1]) in home]
    errors += check_dispositions()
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
            'inconsistencies': f['incon'],
            'inconsistency_state': ('new' if f['new'] else 'open') if f['incon'] else '',
            'resolved_inconsistencies': f['res'],
            'proposed_action': f['action'],
            'assignment': disposition(f), 'authority': authority(f), 'coverage_verdict': verdict(f)})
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


COVERAGE_ORDER = ('covered', 'partial', 'missing', 'out-of-scope', 'not-assessed')


def p12_cell(f):
    if not f['_stm']:
        return '&mdash;'
    c = collections.Counter(s[1] for s in f['_stm'])
    parts = [f'{c[k]} {k}' for k in COVERAGE_ORDER if c[k]]
    return f"{len(f['_stm'])} ({', '.join(parts)})"


def inc_text():
    L = []
    w = L.append
    w('<!-- Generated by docs/editor-candidate/feature-inventory-review.py from its feature records. Do not edit by hand. -->')
    w('')
    w('# Feature inventory # {#feature-inventory}')
    w('')
    w('This clause lists each DASH feature with its IOP v5 support status, its owning part and the anchor of '
      'the clause that states the constraints. It reflects the sources of Parts 1 to 12 of the editor\'s '
      f'candidate at commit `{BASIS}` ({BASIS_REVS}). The same records, with requirement identifiers, Part 12 statement identifiers and validator '
      'codes, are in `docs/editor-candidate/feature-inventory-review.csv`. A link of the form P2#anchor '
      'points to the clause with that anchor in Part 2. Retired requirements and retired Part 12 statements '
      'are not counted.')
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
        w('  <thead><tr><th>Feature ID<th>Feature<th>Status<th>Home<th>Constraints and exceptions<th>Also in<th>Part 12 statements')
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
    w('# CMAF exceptions and exclusions # {#cmaf-exceptions}')
    w('')
    w('CMAF is the assumed media format of IOP v5, but it is not mandatory everywhere. CMAF container compliance '
      'is generally sufficient; media-specific constraints and explicitly identified media profile requirements '
      f'still apply. {link(2, "cmaf-exceptions")} lists the exceptions (permitted departures from CMAF for the '
      'Adaptation Sets concerned) and the exclusions (features outside the CMAF assumption that IOP v5 does '
      'not use). The table follows that list.')
    w('')
    w('<table class="data" id="table-cmaf-exceptions">')
    w('  <caption>CMAF exceptions and exclusions.</caption>')
    w('  <thead><tr><th>Feature ID<th>Kind<th>Departure from CMAF<th>Home')
    w('  <tbody>')
    for kind in ('exception', 'exclusion'):
        for f in FEATURES:
            if f['id'] in CMAF and CMAF[f['id']][0] == kind:
                where = linkify(f['owner']) if f['owner'] else 'none'
                w(f'    <tr><td><a href="#feature-{f["id"]}"><code>{f["id"]}</code></a><td>{kind}<td>{linkify(CMAF[f["id"]][1])}<td>{where}')
    w('</table>')
    w('')
    w('# Cross-part inconsistencies # {#cross-part-inconsistencies}')
    w('')
    n_open = sum(1 for f in FEATURES if f['incon'])
    n_res = sum(1 for f in FEATURES if f['res'])
    w(f'The review of commit `bc76d78` recorded {BEFORE["inconsistencies"]} inconsistencies between parts, or between a part and '
      f'the editor directions of 2026-12-24. At commit `{BASIS}`, {n_res} of the records are resolved by the revised '
      f'parts and {n_open} records have an open inconsistency; "new" marks those found at `{BASIS}`. Parts 1 and 5 to 10 '
      'are published; their inconsistencies are errata or next-edition candidates. '
      'Each open one is resolved in the part that owns the feature.')
    w('')
    w('<table class="data" id="table-cross-part-inconsistencies">')
    w('  <caption>Open cross-part inconsistencies.</caption>')
    w('  <thead><tr><th>Feature ID<th>State<th>Inconsistency<th>Proposed action')
    w('  <tbody>')
    for f in FEATURES:
        if f['incon']:
            w(f'    <tr><td><a href="#feature-{f["id"]}"><code>{f["id"]}</code></a><td>{"new" if f["new"] else "open"}'
              f'<td>{linkify(f["incon"])}<td>{linkify(f["action"]) or "&mdash;"}')
    w('</table>')
    w('')
    w('<table class="data" id="table-resolved-inconsistencies">')
    w(f'  <caption>Inconsistencies of the review of bc76d78 resolved at {BASIS}.</caption>')
    w('  <thead><tr><th>Feature ID<th>Resolution')
    w('  <tbody>')
    for f in FEATURES:
        if f['res']:
            w(f'    <tr><td><a href="#feature-{f["id"]}"><code>{f["id"]}</code></a><td>{linkify(f["res"])}')
    w('</table>')
    w('')
    return '\n'.join(L)


# ----------------------------------------------------------------- coverage check
def home_part(f):
    return int(f['owner'][1:].split('#')[0]) if f['owner'] else None


def cover_text():
    L = []
    w = L.append
    cnt = collections.Counter(f['status'] for f in FEATURES)
    w('# Part 13 feature coverage check')
    w('')
    w('Generated by `docs/editor-candidate/feature-inventory-review.py` (`--check` fails if it is stale). '
      f'Sources: the built files of Parts 1 to 12 at `{BASIS}`, `docs/reconciliation/part0{{2,3,4}}/requirements.yaml` '
      'and `docs/reconciliation/part12/check-catalogue.csv`, without retired requirements and retired statements. '
      'Before: the review of `bc76d78`.')
    w('')
    w('## 1. Counts by status')
    w('')
    w('| Status | Before | Now |')
    w('|---|---:|---:|')
    for s in STATUSES:
        w(f'| {s} | {BEFORE[s]} | {cnt[s]} |')
    w(f'| **all** | {BEFORE["features"]} | {len(FEATURES)} |')
    w('')
    homed = [f for f in FEATURES if home_part(f) in (2, 3, 4)]
    w('## 2. Features homed in Parts 2 to 4')
    w('')
    no_req = [f for f in homed if not f['_reqs']]
    no_stm = [f for f in homed if not f['_stm']]
    no_home_req = [f for f in homed if f['_reqs'] and not f['_home_reqs']]
    w(f'{len(homed)} features are homed in Parts 2 to 4 (before: {BEFORE["p2p4_homed"]}).')
    w('')
    w(f'- Without a requirement ID ({len(no_req)}): ' + (', '.join(f"`{f['id']}` ({f['status']}, {f['owner']})" for f in no_req) or 'none') + '.')
    w(f'- Without an active Part 12 statement ({len(no_stm)}; before: {BEFORE["p2p4_without_check"]}): '
      + (', '.join(f"`{f['id']}`" for f in no_stm) or 'none') + '.')
    w(f'- With requirements, but none of them in the home clause or its subclauses ({len(no_home_req)}): '
      + (', '.join(f"`{f['id']}` ({f['owner']})" for f in no_home_req) or 'none') + '.')
    w('')
    w('## 3. Features addressed by no part')
    w('')
    none = [f for f in FEATURES if f['status'] == 'not addressed']
    nohome = [f for f in none if not f['owner']]
    w(f'{len(none)} features are not addressed. {len(nohome)} have no home at all; each has an assignment '
      '(unsupported or future, in brackets; see `docs/editor-candidate/c10/feature-coverage-matrix.md`):')
    w('')
    for c, label in CATEGORIES:
        ids = [f for f in nohome if f['cat'] == c]
        if ids:
            w(f'- {label}: ' + ', '.join(f"`{f['id']}` ({disposition(f)})" for f in ids) + '.')
    w('')
    ph = [f for f in none if f['owner']]
    w(f'{len(ph)} have a home that is a placeholder or informative note only: '
      + ', '.join(f"`{f['id']}` ({f['owner']})" for f in ph) + '.')
    w('')
    w('## 4. Missing home anchors and requirements')
    w('')
    w('- Home anchors that do not exist in the built sources: none (the generator fails on any missing `Pn#anchor`).')
    w('- Requirement IDs or Part 12 statements that a record or the catalogue names but that do not exist or are '
      'retired: none (retired ones are skipped; `feature_ids` of the catalogue are checked against the records).')
    w('- Feature IDs of `tests/executable-examples.yaml` and `rag/features/feature-inventory.yaml` that are no '
      'Part 13 record: none (checked by the generator).')
    w('')
    w('## 5. Coverage per part')
    w('')
    w('Home: features whose home is in the part. Mentioned: features with a clause of the part outside the home. '
      'Open: open inconsistencies that name an anchor of the part (new ones in brackets).')
    w('')
    w('| Part | Home | supported | constrained | excluded | not addressed | Mentioned | Requirements traced | Features with statements | Open (new) |')
    w('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for p in range(1, 13):
        hs = [f for f in FEATURES if home_part(f) == p]
        st = collections.Counter(f['status'] for f in hs)
        mentioned = sum(1 for f in FEATURES if home_part(f) != p and any(q == p for q, _ in f['_cov']))
        reqs = {rid for f in FEATURES for rid in f['_reqs'] if rid.startswith(f'P{p}-')}
        stms = sum(1 for f in FEATURES if any(s[0].startswith(f'P12-{p}-') for s in f['_stm']))
        op = [f for f in FEATURES if f['incon'] and f'P{p}#' in f['incon']]
        nw = sum(1 for f in op if f['new'])
        rq = str(len(reqs)) if p in (2, 3, 4) else '&mdash;'
        w(f'| {p} | {len(hs)} | {st["supported"]} | {st["constrained"]} | {st["excluded"]} | {st["not addressed"]} | '
          f'{mentioned} | {rq} | {stms} | {len(op)} ({nw}) |')
    hs = [f for f in FEATURES if not f['owner']]
    w(f'| none | {len(hs)} | 0 | 0 | 0 | {len(hs)} | | | | |')
    w('')
    w('Parts 5, 7, 8 and 9 have feature-level experimental statements only (no requirement inventory); Parts 1, 6, '
      '10 and 11 have no Part 12 statements. Part 12 owns no feature by design.')
    w('')
    return '\n'.join(L)


# ----------------------------------------------------------------- feature coverage matrix
MATRIX_COLUMNS = ['feature_id', 'feature', 'category', 'support_status', 'assignment', 'authority', 'iop_pointer',
                  'requirement_ids', 'requirement_agreement', 'part12_statement_ids', 'part12_statement_classes',
                  'coverage_verdict', 'target_or_rationale', 'open_inconsistency']
FINDING_KINDS = [('assignment', 'feature without an authoritative home assigned'),
                 ('stale', 'record not updated after a change of the part'),
                 ('claim', 'record did not say what the source says'),
                 ('status', 'support status inconsistent with the text'),
                 ('resolved', 'open inconsistency resolved by the parts'),
                 ('open', 'inconsistency or open question found in this review')]


def authority(f):
    d = disposition(f)
    if d == 'external':
        return f['ext']
    if d == 'part':
        return f['owner']
    return ''


def stm_classes(f):
    c = collections.Counter(s[2] for s in f['_stm'])
    return ', '.join(f'{k} {c[k]}' for k in sorted(c))


def matrix_rows():
    rows = []
    for f in FEATURES:
        d = disposition(f)
        rows.append({
            'feature_id': f['id'], 'feature': f['name'], 'category': dict(CATEGORIES)[f['cat']],
            'support_status': f['status'], 'assignment': d, 'authority': authority(f),
            'iop_pointer': f['owner'] if d != 'part' else '',
            'requirement_ids': ' '.join(f['_reqs']), 'requirement_agreement': agreement_cell(f),
            'part12_statement_ids': ' '.join(s[0] for s in f['_stm']), 'part12_statement_classes': stm_classes(f),
            'coverage_verdict': verdict(f),
            'target_or_rationale': '; '.join(x for x in (f['target'], f['why']) if x),
            'open_inconsistency': f['incon']})
    return rows


def matrix_csv():
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=MATRIX_COLUMNS, lineterminator='\n')
    w.writeheader()
    w.writerows(matrix_rows())
    return buf.getvalue()


def home_label(f):
    hp = home_part(f)
    d = disposition(f)
    if d == 'part':
        return f'Part {hp}'
    if d == 'external':
        return 'external' + (f' (pointer in Part {hp})' if hp else '')
    return {'unsupported': 'not supported', 'future': 'future'}[d]


def counts():
    by_d = collections.Counter(disposition(f) for f in FEATURES)
    by_v = collections.Counter(verdict(f) for f in FEATURES)
    by_cat = collections.Counter((f['cat'], verdict(f)) for f in FEATURES)
    by_part = collections.Counter((home_part(f) if disposition(f) in ('part', 'external') and f['owner'] else None, verdict(f))
                                  for f in FEATURES)
    kinds = collections.Counter(k for f in FEATURES for k, _ in f['c10'])
    return by_d, by_v, by_cat, by_part, kinds


def part_key(p):
    return 99 if p is None else p


def matrix_md():
    by_d, by_v, by_cat, by_part, kinds = counts()
    V = list(VERDICTS)
    L = []
    w = L.append
    w('# Feature coverage matrix (Part 13 revision 0.4)')
    w('')
    w('Generated by `docs/editor-candidate/feature-inventory-review.py` (`--check` fails if it is stale) from the '
      f'feature records and the sources at `{BASIS}` ({BASIS_REVS}). The full matrix, one row per feature with '
      'its requirement identifiers and Part 12 statement identifiers, is `feature-coverage-matrix.csv`; Part 13 '
      'shows it in its clause "Feature coverage matrix".')
    w('')
    w(f'## 1. Assignment ({len(FEATURES)} features)')
    w('')
    w('| Assignment | Meaning | Features |')
    w('|---|---|---:|')
    for d, m in DISPOSITIONS.items():
        w(f'| {d} | {m} | {by_d[d]} |')
    w('')
    w('## 2. Coverage verdict')
    w('')
    w('| Verdict | Meaning | Features |')
    w('|---|---|---:|')
    for v, m in VERDICTS.items():
        w(f'| {v} | {m} | {by_v[v]} |')
    w('')
    w('## 3. By category')
    w('')
    w('| Category | ' + ' | '.join(V) + ' | Total |')
    w('|---|' + '---:|' * (len(V) + 1))
    for c, label in CATEGORIES:
        n = [by_cat[(c, v)] for v in V]
        w(f'| {label} | ' + ' | '.join(map(str, n)) + f' | {sum(n)} |')
    w('| **All** | ' + ' | '.join(str(by_v[v]) for v in V) + f' | {len(FEATURES)} |')
    w('')
    w('## 4. By authoritative part')
    w('')
    w('Home part of the features assigned to a part, or the part with the IOP v5 pointer for features assigned to an '
      'external specification; "none" for features not supported or future, and external features without a pointer.')
    w('')
    w('| Part | ' + ' | '.join(V) + ' | Total |')
    w('|---|' + '---:|' * (len(V) + 1))
    for p in sorted({k[0] for k in by_part}, key=part_key):
        n = [by_part[(p, v)] for v in V]
        w(f'| {p if p is not None else "none"} | ' + ' | '.join(map(str, n)) + f' | {sum(n)} |')
    w('')
    w('## 5. Features not assigned to an IOP v5 part')
    w('')
    w('| Feature | Assignment | Authority, target or rationale | IOP v5 pointer |')
    w('|---|---|---|---|')
    for f in FEATURES:
        d = disposition(f)
        if d != 'part':
            w(f"| `{f['id']}` | {d} | {(f['ext'] or '; '.join(x for x in (f['target'], f['why']) if x)).replace('|', '/')} | {f['owner'] or '-'} |")
    w('')
    w('## 6. Specified without a Part 12 statement')
    w('')
    spec = [f for f in FEATURES if verdict(f) == 'specified']
    w(f'{len(spec)} features: ' + ', '.join(f"`{f['id']}` ({home_label(f)})" for f in spec) + '.')
    w('')
    w('## 7. Consistency review of revision 0.4')
    w('')
    w('| Kind | Meaning | Findings |')
    w('|---|---|---:|')
    for k, m in FINDING_KINDS:
        w(f'| {k} | {m} | {kinds[k]} |')
    w(f'| **all** | | {sum(kinds.values())} |')
    w('')
    w(f"Records with at least one finding: {sum(1 for f in FEATURES if f['c10'])}. The findings are listed in Part 13, "
      'clause "Consistency review of revision 0.4".')
    w('')
    return '\n'.join(L)


def matrix_inc():
    by_d, by_v, by_cat, by_part, kinds = counts()
    V = list(VERDICTS)
    L = []
    w = L.append
    w('<!-- Generated by docs/editor-candidate/feature-inventory-review.py from its feature records. Do not edit by hand. -->')
    w('')
    w('# Feature coverage matrix # {#coverage-matrix}')
    w('')
    w('This clause traces each feature to its authority (an IOP v5 part and clause, or an external specification), '
      'to the requirement identifiers of the parts with a requirement inventory (Parts 2, 3, 4 and 11), to the active '
      'statements of the Part 12 check catalogue, and gives a coverage verdict. It reflects the sources at commit '
      f'`{BASIS}` ({BASIS_REVS}). The identifiers are in `docs/editor-candidate/c10/feature-coverage-matrix.csv`. '
      'Published parts (Parts 1 and 5 to 10) have no requirement inventory; their homes count as specified text.')
    w('')
    w('<table class="data" id="table-assignments">')
    w('  <caption>Assignment values.</caption>')
    w('  <thead><tr><th>Assignment<th>Meaning<th>Features')
    w('  <tbody>')
    for d, m in DISPOSITIONS.items():
        w(f'    <tr><td>{d}<td>{esc(m)}<td>{by_d[d]}')
    w('</table>')
    w('')
    w('<table class="data" id="table-verdicts">')
    w('  <caption>Coverage verdicts.</caption>')
    w('  <thead><tr><th>Verdict<th>Meaning<th>Features')
    w('  <tbody>')
    for v, m in VERDICTS.items():
        w(f'    <tr><td>{v}<td>{esc(m)}<td>{by_v[v]}')
    w('</table>')
    w('')
    w('<table class="data" id="table-verdicts-by-category">')
    w('  <caption>Coverage verdicts by category.</caption>')
    w('  <thead><tr><th>Category' + ''.join(f'<th>{v}' for v in V) + '<th>Total')
    w('  <tbody>')
    for c, label in CATEGORIES:
        n = [by_cat[(c, v)] for v in V]
        w(f'    <tr><td><a href="#inventory-{c}">{esc(label)}</a>' + ''.join(f'<td>{x}' for x in n) + f'<td>{sum(n)}')
    w('    <tr><td><b>All</b>' + ''.join(f'<td><b>{by_v[v]}</b>' for v in V) + f'<td><b>{len(FEATURES)}</b>')
    w('</table>')
    w('')
    w('<table class="data" id="table-verdicts-by-part">')
    w('  <caption>Coverage verdicts by authoritative part (for external features: the part with the IOP v5 pointer).</caption>')
    w('  <thead><tr><th>Part' + ''.join(f'<th>{v}' for v in V) + '<th>Total')
    w('  <tbody>')
    for p in sorted({k[0] for k in by_part}, key=part_key):
        n = [by_part[(p, v)] for v in V]
        w(f'    <tr><td>{p if p is not None else "none"}' + ''.join(f'<td>{x}' for x in n) + f'<td>{sum(n)}')
    w('</table>')
    w('')
    w('## Matrix ## {#coverage-matrix-table}')
    w('')
    w('<table class="data" id="table-coverage-matrix">')
    w('  <caption>Feature coverage matrix.</caption>')
    w('  <thead><tr><th>Feature ID<th>Status<th>Assignment<th>Authority<th>Requirements<th>Part 12 statements<th>Verdict')
    w('  <tbody>')
    for f in FEATURES:
        d = disposition(f)
        if d == 'part':
            auth = linkify(f['owner'])
        elif d == 'external':
            auth = esc(f['ext']) + (f' (pointer {linkify(f["owner"])})' if f['owner'] else '')
        else:
            auth = esc(f['target'] or f['why'])
        nreq = len(f['_reqs'])
        rq = f'{nreq} ({agreement_cell(f)})' if nreq else (agreement_cell(f) or '&mdash;')
        st = f"{len(f['_stm'])} ({stm_classes(f)})" if f['_stm'] else '&mdash;'
        w(f'    <tr><td><a href="#feature-{f["id"]}"><code>{f["id"]}</code></a><td>{f["status"]}<td>{d}<td>{auth}'
          f'<td>{rq}<td>{st}<td>{verdict(f)}')
    w('</table>')
    w('')
    w('## Assignment of the features without an IOP v5 home ## {#feature-assignments}')
    w('')
    w('Revision 0.3 listed 26 features without an authoritative home, and six with a placeholder or an informative '
      'note only as home. Revision 0.4 assigns each of them, with the rationale and the evidence below.')
    w('')
    w('<table class="data" id="table-feature-assignments">')
    w('  <caption>Assignment of the features without an IOP v5 home in revision 0.3.</caption>')
    w('  <thead><tr><th>Feature ID<th>Assignment<th>Authority, target or rationale<th>Evidence')
    w('  <tbody>')
    for f in FEATURES:
        ev = [t for k, t in f['c10'] if k == 'assignment' or (k == 'stale' and f['id'] in ('trick-mode-attributes', 'thumbnails'))]
        if not ev:
            continue
        d = disposition(f)
        if d == 'part':
            auth = linkify(f['owner'])
        elif d == 'external':
            auth = esc(f['ext']) + (f' (pointer {linkify(f["owner"])})' if f['owner'] else '')
        else:
            auth = esc('; '.join(x for x in (f['target'], f['why']) if x))
        w(f'    <tr><td><a href="#feature-{f["id"]}"><code>{f["id"]}</code></a><td>{d}<td>{auth}<td>{linkify(" ".join(ev))}')
    w('</table>')
    w('')
    w('## Consistency review of revision 0.4 ## {#consistency-review}')
    w('')
    w(f'Every record was checked against the sources at `{BASIS}`: whether the home clause and the cited clauses say '
      'what the record claims, whether the support status fits the text, and whether recorded inconsistencies are '
      'still present. The findings below are corrected in the records of [[#feature-inventory]]; findings that need '
      'a change in another part are open inconsistencies of [[#cross-part-inconsistencies]].')
    w('')
    w('<table class="data" id="table-consistency-kinds">')
    w('  <caption>Findings by kind.</caption>')
    w('  <thead><tr><th>Kind<th>Meaning<th>Findings')
    w('  <tbody>')
    for k, m in FINDING_KINDS:
        w(f'    <tr><td>{k}<td>{esc(m)}<td>{kinds[k]}')
    w(f'    <tr><td><b>All</b><td><td><b>{sum(kinds.values())}</b>')
    w('</table>')
    w('')
    w('<table class="data" id="table-consistency-findings">')
    w('  <caption>Consistency findings (other than assignments).</caption>')
    w('  <thead><tr><th>Feature ID<th>Kind<th>Finding')
    w('  <tbody>')
    for f in FEATURES:
        for k, t in f['c10']:
            if k != 'assignment':
                w(f'    <tr><td><a href="#feature-{f["id"]}"><code>{f["id"]}</code></a><td>{k}<td>{linkify(t)}')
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
    print('cmaf exceptions/exclusions', collections.Counter(v[0] for v in CMAF.values()))
    print('inconsistencies open', sum(1 for f in FEATURES if f['incon']), 'new', sum(1 for f in FEATURES if f['incon'] and f['new']),
          'resolved', sum(1 for f in FEATURES if f['res']))
    print('with P12 statements', sum(1 for f in FEATURES if f['_stm']), 'distinct statements', len(stm))
    print('active requirements of Parts 2, 3, 4 and 11 traced', len(used & set(req)), 'of', len(req))
    print('features without coverage outside home', sum(1 for f in FEATURES if not f['_cov']))
    nocheck = [f['id'] for f in FEATURES if f['owner'][:3] in ('P2#', 'P3#', 'P4#') and not f['_stm']]
    print('P2-P4 homed features without a P12 statement', len(nocheck), ' '.join(nocheck))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--check', action='store_true', help='fail if the generated files are not up to date')
    ap.add_argument('--summary', action='store_true', help='print counts')
    args = ap.parse_args()
    errors, req = analyse()
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    outputs = {CSV_OUT: csv_text(), INC_OUT: inc_text() + '\n', COVER_OUT: cover_text(),
               MATRIX_CSV: matrix_csv(), MATRIX_MD: matrix_md(), MATRIX_INC: matrix_inc() + '\n'}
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
