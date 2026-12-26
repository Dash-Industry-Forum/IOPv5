#!/usr/bin/env python3
"""Validate DASH-IF IOP v5 Part 4 (Live and Low-Latency) MPD signalling.

Checks one MPD. Rules that need several MPD snapshots, the Segments or a client are not
checked here. The severity follows the keyword of the requirement: ERROR for shall /
shall not, WARNING for should / should not. Each finding names the Part 4 requirement
identifiers it checks (docs/reconciliation/part04/requirements.yaml); REQUIREMENTS below
is the table the requirement inventory reads. Findings that do not come from a Part 4
requirement name their basis instead (OTHER_BASIS): a constraint of the MPD schema
(ERROR), or a plausibility check of this validator (WARNING).

SegmentTemplate and SegmentBase attributes are inherited from Period to Adaptation Set
to Representation, the lower level winning, as in ISO/IEC 23009-1.

Editor's candidate 0.5 (2026-12-24): UTCTiming is mandatory (P4-R063, D-P2-02); ProducerReferenceTime
may be on the Adaptation Set or on every Representation with the same mapping (P4-R094, D-T-01);
ServiceDescription may be on MPD or Period level (P4-R249).

Revision 0.6 (Part 2/4 reconciliation, docs/editor-candidate/p2-p4-consistency.md): rules that
Part 4 now references in Part 2 keep their finding codes, and the codes name the Part 2 identifier
as their basis (OTHER_BASIS), with the severity of the Part 2 validator: availability attributes
(Part 2 P2-R169, P2-R206), ProducerReferenceTime @id, @wallClockTime format, @presentationTime and
same-mapping rules (P2-R176, P2-R178, P2-R179, P2-R181). ProducerReferenceTime mapping differences
are warnings in both validators: Part 2 compares within the duration of one sample, which the MPD
alone does not give, and PRFT_TOLERANCE is the working value of D-T-03. UTCTiming schemes are
checked against the Part 2 list (P4-R063) and the low-latency subset (P4-R083).

The effective @availabilityTimeOffset of a Representation is computed per delivery path (one of the
BaseURL elements of each of the MPD, Period, Adaptation Set and Representation levels that have
any) by the module shared with the Part 2 validator (tools/validation/availability_offset.py,
Part 2 #availability-time-offset): the value of the segment information in effect (lowest level
wins) plus the values of the BaseURL elements of the path that are used to resolve the Segment URL.
Editor decision ED-12 supplement D5 (2026-12-26): offsets are additive, not overwritten; several
offsets on a path are no longer a finding. A check whose finding holds under the working reading of
Part 2 but not under every candidate reading of the ISO-pending combination and completeness details (V-56 to V-58) reports
P4_AVAILABILITY_TIME_OFFSET_READING (warning) instead of its own code. The effective
@availabilityTimeComplete of a path is the xs:boolean of the lowest-level element of the path that
gives it, true if none does.

Revision 0.7 (review fixes, docs/editor-candidate/review-fixes-p4.md): availability values compared
as numbers and xs:boolean (R4-19) and per BaseURL path (R4-20); media type also from the
Representation, ContentComponent and @codecs (R4-21); Adaptation Set ProducerReferenceTime offsets
with the timescale of each Representation (R4-22); every ProducerReferenceTime checked (R4-23);
Chunked Adaptation Sets identified by an effective @availabilityTimeOffset greater than 0, an
effective @availabilityTimeComplete false or a Resync element, and the Segment Adaptation Set rule
P4-R106 checked on its own (R4-24); ServiceDescription@id an error (R4-13); MPD validity event
streams are those with @value 1, other @value codes are reported for information (R4-18); the
live-edge rule for SegmentTimeline (P4-R175, R4-01) and the time shift buffer rule (P4-R020, R4-12)
checked.

A Media Presentation is a low-latency service (Part 2 #low-latency-service) if MPD@profiles has the
low-latency profile identifier or a ServiceDescription of the MPD or of a Period has a Latency
element with @target; this test, shared with the Part 2 validator, decides whether http-ntp is
permitted. The Low-Latency Service Offering checks apply when MPD@profiles contains the
low-latency profile identifier (Part 4 #ll-so-general); a low-latency service without it is a
legacy offering (#ll-legacy).

Campaign 12 (editor decision Q2, refined alternative B): an MPD-level Latency@referenceId in a
multi-Period MPD is a warning (P4-R284) unless the mapping of the identified ProducerReferenceTime
applies throughout, that is, every Period has ProducerReferenceTime elements of the same @type and
all of them give the same offset between wall-clock time and the MPD timeline (within
PRFT_TOLERANCE). A Period whose start cannot be derived counts as not shown to be continuous.
"""

from __future__ import annotations

import argparse
import itertools
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import availability_offset as ao  # noqa: E402  (shared effective @availabilityTimeOffset, ED-12 supplement D5)

LL_PROFILE = "http://www.dashif.org/guidelines/low-latency-live-v5"
MPD_VALIDITY_SCHEME = "urn:mpeg:dash:event:2012"
SEGMENT_INFO = ("SegmentTemplate", "SegmentBase", "SegmentList")

# Finding code -> Part 4 requirement identifiers it checks.
REQUIREMENTS = {
    "P4_TYPE_NOT_DYNAMIC": ("P4-R014",),
    "P4_AVAILABILITY_START_TIME_MISSING": ("P4-R015",),
    "P4_PUBLISH_TIME_MISSING": ("P4-R016",),
    "P4_MINIMUM_UPDATE_PERIOD_MISSING": ("P4-R017",),
    "P4_FIRST_PERIOD_START_MISSING": ("P4-R276",),
    "P4_UTC_TIMING_MISSING": ("P4-R063",),
    "P4_UTC_TIMING_SCHEME_NOT_PERMITTED": ("P4-R063",),
    "P4_LIVE_EDGE_TIMELINE": ("P4-R175",),
    "P4_TIME_SHIFT_BUFFER_DIFFERS": ("P4-R020",),
    "P4_SUGGESTED_PRESENTATION_DELAY_TOO_LARGE": ("P4-R182",),
    "P4_ADAPTATION_SET_ID_MISSING": ("P4-R191",),
    "P4_LL_SERVICE_DESCRIPTION_MISSING": ("P4-R075", "P4-R249"),
    "P4_LL_SERVICE_DESCRIPTION_ON_PERIOD": ("P4-R250",),
    "P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS": ("P4-R279",),
    "P4_LL_SERVICE_DESCRIPTION_ID_MISSING": ("P4-R275",),
    "P4_LL_LATENCY_REFERENCE_UNKNOWN": ("P4-R251",),
    "P4_LL_LATENCY_REFERENCE_MULTI_PERIOD": ("P4-R284",),
    "P4_LL_PRFT_NOT_ON_EVERY_REPRESENTATION": ("P4-R094",),
    "P4_LL_PRFT_MAPPING_DIFFERS": ("P4-R094",),
    "P4_LL_CHUNKED_ATO_INVALID": ("P4-R260",),
    "P4_LL_CHUNKED_ATC_NOT_FALSE": ("P4-R261",),
    "P4_LL_AVAILABILITY_NOT_ON_ADAPTATION_SET": ("P4-R262",),
    "P4_LL_LATENCY_TARGET_MISSING": ("P4-R077",),
    "P4_LL_PLAYBACK_RATE_EMPTY": ("P4-R081",),
    "P4_LL_LEAP_SECOND_INFORMATION_MISSING": ("P4-R208",),
    "P4_LL_UTC_TIMING_SCHEME": ("P4-R083",),
    "P4_LL_MPD_VALIDITY_EVENTS_MISSING": ("P4-R087",),
    "P4_LL_MPD_VALIDITY_EVENT_VALUE": ("P4-R088",),
    "P4_LL_ADAPTATION_SET_MISSING": ("P4-R089",),
    "P4_LL_PRFT_UTC_TIMING_DIFFERS": ("P4-R091",),
    "P4_LL_PRFT_TYPE_INVALID": ("P4-R095",),
    "P4_LL_PRFT_UTC_TIMING_MISSING": ("P4-R096",),
    "P4_LL_PRFT_WALL_CLOCK_TIME_MISSING": ("P4-R097",),
    "P4_LL_ADDRESSING": ("P4-R101",),
    "P4_LL_SEGMENT_DURATION_TOO_LONG": ("P4-R107",),
    "P4_LL_SEGMENT_DURATION_ABOVE_RECOMMENDED": ("P4-R107",),
    "P4_LL_SEGMENT_AVAILABILITY_PRESENT": ("P4-R106",),
    "P4_LL_CHUNKED_RESYNC_MISSING": ("P4-R112",),
    "P4_LL_CHUNKED_SEGMENT_DURATION": ("P4-R117", "P4-R118"),
    "P4_LL_CHUNKED_SEGMENT_DURATION_ABOVE_HALF": ("P4-R117", "P4-R118"),
}

# Finding code -> basis, for findings that do not check a Part 4 requirement.
SCHEMA = "MPD schema"
PLAUSIBILITY = "validator check, not a Part 4 requirement"
OTHER_BASIS = {
    "P4_PERIOD_MISSING": SCHEMA,
    "P4_FIRST_PERIOD_START_NEGATIVE": "Part 2 #first-last-period-timing (Part 4 refers to it)",
    "P4_AVAILABILITY_WINDOW_DIFFERS": "Part 2 P2-R169 #segment-availability-general (Part 4 refers to it)",
    "P4_AVAILABILITY_ON_REPRESENTATION": "Part 2 P2-R206 #segment-availability-general (Part 4 refers to it)",
    "P4_AVAILABILITY_TIME_OFFSET_READING": "Part 2 P2-R217 #availability-time-offset (Part 4 refers to it): a finding that "
                                           "depends on the ISO-pending combination and completeness details (V-56 to V-58)",
    "P4_LL_PRFT_MAPPING_CONFLICT": "Part 2 P2-R176 #producer-reference-time (Part 4 refers to it)",
    "P4_LL_PRFT_ID_NOT_UNIQUE": "Part 2 P2-R178 #producer-reference-time (Part 4 refers to it)",
    "P4_LL_PRFT_WALL_CLOCK_TIME_FORMAT": "Part 2 P2-R179 #producer-reference-time (Part 4 refers to it)",
    "P4_LL_PRFT_PRESENTATION_TIME": "Part 2 P2-R181 #producer-reference-time (Part 4 refers to it)",
    "P4_AVAILABILITY_TIME_OFFSET_INVALID": SCHEMA,
    "P4_LATENCY_TARGET_INVALID": SCHEMA,
    "P4_ADAPTATION_SET_MISSING": PLAUSIBILITY,
    "P4_AS_TYPE_MISSING": PLAUSIBILITY,
    "P4_SEGMENT_TIMING_MISSING": PLAUSIBILITY,
}

DATE_TIME_TZ = re.compile(r"^-?\d{4,}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$")
DURATION = re.compile(r"^P(?:(\d+(?:\.\d+)?)Y)?(?:(\d+(?:\.\d+)?)M)?(?:(\d+(?:\.\d+)?)D)?"
                      r"(?:T(?:(\d+(?:\.\d+)?)H)?(?:(\d+(?:\.\d+)?)M)?(?:(\d+(?:\.\d+)?)S)?)?$")
PRFT_TOLERANCE = 0.002  # seconds; working value of decision D-T-03, shared with the Part 2 validator
# UTCTiming schemes: Part 2 #clock-sync (P4-R063) and the low-latency subset (P4-R083)
PERMITTED_UTC_SCHEMES = {
    "urn:mpeg:dash:utc:http-xsdate:2014",
    "urn:mpeg:dash:utc:http-iso:2014",
    "urn:mpeg:dash:utc:http-head:2014",
    "urn:mpeg:dash:utc:direct:2014",
}
LL_UTC_SCHEMES = {
    "urn:mpeg:dash:utc:http-xsdate:2014",
    "urn:mpeg:dash:utc:http-iso:2014",
    "urn:mpeg:dash:utc:http-ntp:2014",
}
CODEC_TYPES = {"avc1": "video", "avc3": "video", "hev1": "video", "hvc1": "video", "dvh1": "video",
               "dvhe": "video", "vp09": "video", "av01": "video", "vvc1": "video", "vvi1": "video",
               "mp4a": "audio", "ac-3": "audio", "ec-3": "audio", "ac-4": "audio", "opus": "audio",
               "flac": "audio", "mha1": "audio", "mhm1": "audio", "dtsc": "audio", "dtsx": "audio",
               "stpp": "text", "wvtt": "text"}
NUMBER_ID = re.compile(r"\$Number(%0\d+d)?\$")
TIME_ID = re.compile(r"\$Time(%0\d+d)?\$")


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    message: str


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def children(element: ET.Element, name: str) -> list[ET.Element]:
    return [child for child in list(element) if local_name(child.tag) == name]


def descendants(element: ET.Element, name: str) -> list[ET.Element]:
    return [child for child in element.iter() if local_name(child.tag) == name]


def validate_number(value: str | None) -> bool:
    if value is None:
        return False
    try:
        return float(value) >= 0
    except ValueError:
        return False


def number(value: str | None) -> float | None:
    try:
        return float(value) if value is not None else None
    except ValueError:
        return None


def split_profiles(value: str | None) -> set[str]:
    return {p.strip() for p in (value or "").replace(",", " ").split() if p.strip()}


def finding(severity: str, code: str, message: str) -> Finding:
    basis = ", ".join(REQUIREMENTS.get(code, ())) or OTHER_BASIS.get(code, "")
    return Finding(severity, code, f"{message} [{basis}]" if basis else message)


def levels(period: ET.Element, adaptation_set: ET.Element,
           representation: ET.Element | None) -> list[ET.Element]:
    return [e for e in (period, adaptation_set, representation) if e is not None]


def representations_or_none(adaptation_set: ET.Element) -> list[ET.Element | None]:
    return list(children(adaptation_set, "Representation")) or [None]


def template_value(period: ET.Element, adaptation_set: ET.Element, representation: ET.Element | None,
                   name: str, elements: tuple[str, ...] = ("SegmentTemplate",)) -> str | None:
    """An attribute of the segment information in effect, with the lower level winning."""
    value = None
    for level in levels(period, adaptation_set, representation):
        for element_name in elements:
            for element in children(level, element_name):
                if element.get(name) is not None:
                    value = element.get(name)
    return value


def timeline(period: ET.Element, adaptation_set: ET.Element,
             representation: ET.Element | None) -> ET.Element | None:
    """The SegmentTimeline in effect: the one of the lowest level that has one."""
    found = None
    for level in levels(period, adaptation_set, representation):
        for template in children(level, "SegmentTemplate"):
            for element in children(template, "SegmentTimeline"):
                found = element
    return found


def has_segment_timing(period: ET.Element, adaptation_set: ET.Element) -> bool:
    return all(template_value(period, adaptation_set, r, "duration") is not None
               or timeline(period, adaptation_set, r) is not None
               for r in representations_or_none(adaptation_set))


def addressing_ok(period: ET.Element, adaptation_set: ET.Element) -> bool:
    """$Number$ with SegmentTemplate@duration, or a SegmentTimeline with $Number$ or $Time$, for every
    Representation. r8 9.X.4.3 item 3 reads "$Number$ and $Time$"; either is accepted here until the
    Working Group confirms the intended wording (Part 4 question P3)."""
    for representation in representations_or_none(adaptation_set):
        media = template_value(period, adaptation_set, representation, "media") or ""
        if timeline(period, adaptation_set, representation) is not None:
            ok = bool(NUMBER_ID.search(media) or TIME_ID.search(media))
        else:
            ok = template_value(period, adaptation_set, representation, "duration") is not None \
                and bool(NUMBER_ID.search(media))
        if not ok:
            return False
    return True


def max_segment_duration(period: ET.Element, adaptation_set: ET.Element) -> float | None:
    """The longest Segment duration in seconds of the Adaptation Set, from @duration or the SegmentTimeline."""
    longest = None
    for representation in representations_or_none(adaptation_set):
        timescale = number(template_value(period, adaptation_set, representation, "timescale")) or 1.0
        in_effect = timeline(period, adaptation_set, representation)
        if in_effect is not None:
            for s in children(in_effect, "S"):
                d = number(s.get("d"))
                if d is not None:
                    longest = max(longest or 0, d / timescale)
            continue
        duration = number(template_value(period, adaptation_set, representation, "duration"))
        if duration is not None:
            longest = max(longest or 0, duration / timescale)
    return longest


def xs_boolean(value: str | None, default: bool = True) -> bool | None:
    """An xs:boolean value: true/1, false/0 (surrounding white space ignored); `default` if absent."""
    if value is None:
        return default
    text = value.strip()
    return True if text in ("true", "1") else False if text in ("false", "0") else None


def base_paths(root: ET.Element, period: ET.Element, adaptation_set: ET.Element,
               representation: ET.Element | None) -> list[tuple[ET.Element, ...]]:
    """The BaseURL paths of a Representation: one BaseURL of every level that has BaseURL elements."""
    per_level = [children(level, "BaseURL") for level in [root, *levels(period, adaptation_set, representation)]]
    return [tuple(path) for path in itertools.product(*[bases for bases in per_level if bases])] or [()]


def delivery_paths(root: ET.Element, period: ET.Element, adaptation_set: ET.Element,
                   representation: ET.Element | None) -> list[ao.DeliveryPath]:
    """The delivery paths of a Representation with the effective @availabilityTimeOffset (working reading and
    candidate readings) and @availabilityTimeComplete, from the module shared with the Part 2 validator."""
    return ao.delivery_paths(root, period, adaptation_set, representation)


def path_availability(root: ET.Element, period: ET.Element, adaptation_set: ET.Element,
                      representation: ET.Element | None) -> list[tuple[float, bool | None]]:
    """(effective @availabilityTimeOffset, effective @availabilityTimeComplete) for every delivery path, working
    reading of Part 2 #availability-time-offset."""
    return [(p.offset, p.complete) for p in delivery_paths(root, period, adaptation_set, representation)]


def is_chunked(root: ET.Element, period: ET.Element, adaptation_set: ET.Element) -> bool:
    """A Chunked Adaptation Set: it has a Resync element, or some BaseURL path of some Representation has an
    effective @availabilityTimeOffset greater than 0 or an effective @availabilityTimeComplete false."""
    if descendants(adaptation_set, "Resync"):
        return True
    return any(ato > 0 or atc is False
               for r in representations_or_none(adaptation_set)
               for ato, atc in path_availability(root, period, adaptation_set, r))


def media_type(adaptation_set: ET.Element) -> str | None:
    """The media type of an Adaptation Set from @contentType or @mimeType of the Adaptation Set, its
    ContentComponent or its Representations, or from @codecs."""
    for element in [adaptation_set, *children(adaptation_set, "ContentComponent"),
                    *children(adaptation_set, "Representation")]:
        kind = element.get("contentType") or (element.get("mimeType") or "").split("/")[0]
        if kind:
            return kind
    for element in [adaptation_set, *children(adaptation_set, "Representation")]:
        for codec in (element.get("codecs") or "").split(","):
            kind = CODEC_TYPES.get(codec.strip().split(".")[0])
            if kind:
                return kind
    return None


def time_shift_buffers(root: ET.Element, period: ET.Element, adaptation_set: ET.Element,
                       representation: ET.Element | None) -> frozenset:
    """The time shift buffer depths in effect for a Representation, in seconds: the segment information value
    (lowest level wins) or MPD@timeShiftBufferDepth, and the BaseURL values of every path; for each delivery
    path key (the chosen BaseURL elements at and above the Adaptation Set level), the set of the depths of the
    paths with that key, so that Representations are compared path by path, not by the number of paths."""
    info = template_value(period, adaptation_set, representation, "timeShiftBufferDepth", SEGMENT_INFO)
    default = seconds(info if info is not None else root.get("timeShiftBufferDepth"))
    rep_bases = children(representation, "BaseURL")
    by_key: dict[tuple, set] = {}
    for path in base_paths(root, period, adaptation_set, representation):
        value = default
        for base in path:
            if base.get("timeShiftBufferDepth") is not None:
                value = seconds(base.get("timeShiftBufferDepth"))
        key = tuple(id(b) for b in path if not any(b is r for r in rep_bases))
        by_key.setdefault(key, set()).add(value)
    return frozenset((k, frozenset(v)) for k, v in by_key.items())


def seconds(value: str | None) -> float | None:
    """An xs:duration without years and months in seconds."""
    m = DURATION.match((value or "").strip())
    if not m or m.group(1) or m.group(2):
        return None
    d, h, mi, sec = (float(x) if x else 0.0 for x in m.groups()[2:])
    return ((d * 24 + h) * 60 + mi) * 60 + sec


def prft_offset(prft: ET.Element, timescale: float) -> float | None:
    """Offset of a ProducerReferenceTime mapping in seconds: wall clock minus presentation time (D-T-03)."""
    from datetime import datetime
    text = (prft.get("wallClockTime") or "").strip()
    presentation = number(prft.get("presentationTime"))
    if not DATE_TIME_TZ.match(text) or presentation is None:
        return None
    text = text.replace("Z", "+00:00")
    if "." in text:
        head, rest = text.split(".", 1)
        digits = re.match(r"\d*", rest).group(0)  # the fraction only, not the digits of the time zone
        text = head + "." + (digits[:6].ljust(6, "0")) + rest[len(digits):]
    try:
        return datetime.fromisoformat(text).timestamp() - presentation / timescale
    except ValueError:
        return None


def is_negative_duration(value: str | None) -> bool:
    return bool(value) and value.strip().startswith("-")


def descriptor_key(element: ET.Element) -> tuple[str, str]:
    return (element.get("schemeIdUri") or "", element.get("value") or "")


def timestamp(text: str | None) -> float | None:
    """An xs:dateTime with a time zone as a POSIX timestamp."""
    from datetime import datetime
    text = (text or "").strip()
    if not DATE_TIME_TZ.match(text):
        return None
    text = text.replace("Z", "+00:00")
    if "." in text:
        head, rest = text.split(".", 1)
        digits = re.match(r"\d*", rest).group(0)  # the fraction only, not the digits of the time zone
        text = head + "." + (digits[:6].ljust(6, "0")) + rest[len(digits):]
    try:
        return datetime.fromisoformat(text).timestamp()
    except ValueError:
        return None


def period_starts(periods: list[ET.Element]) -> list[float | None]:
    """The start of each Period on the MPD timeline in seconds (None if it cannot be derived)."""
    out: list[float | None] = []
    for i, period in enumerate(periods):
        start = seconds(period.get("start")) if period.get("start") is not None else None
        if start is None and i > 0 and out[-1] is not None and periods[i - 1].get("duration") is not None:
            previous = seconds(periods[i - 1].get("duration"))
            start = out[-1] + previous if previous is not None else None
        out.append(start)
    return out


def prft_mpd_offsets(periods: list[ET.Element]) -> list[list[tuple[ET.Element, str, float | None]]]:
    """Per Period: (ProducerReferenceTime, @type, wall-clock time minus MPD time in seconds or None),
    for each Representation to which the element applies."""
    out = []
    for period, start in zip(periods, period_starts(periods)):
        entries = []
        for adaptation_set in children(period, "AdaptationSet"):
            for r in representations_or_none(adaptation_set):
                prfts = children(adaptation_set, "ProducerReferenceTime") + \
                    (children(r, "ProducerReferenceTime") if r is not None else [])
                ts = number(template_value(period, adaptation_set, r, "timescale", SEGMENT_INFO)) or 1.0
                pto = number(template_value(period, adaptation_set, r, "presentationTimeOffset", SEGMENT_INFO)) or 0.0
                for p in prfts:
                    o = prft_offset(p, ts)
                    entries.append((p, p.get("type") or "encoder",
                                    None if o is None or start is None else o + pto / ts - start))
        out.append(entries)
    return out


def mapping_throughout(periods: list[ET.Element], reference: str) -> bool:
    """True if the mapping of the ProducerReferenceTime with @id `reference` applies in every Period."""
    per_period = prft_mpd_offsets(periods)
    own = [(t, v) for entries in per_period for p, t, v in entries if p.get("id") == reference]
    if not own or own[0][1] is None:
        return False
    prft_type, value = own[0]
    for entries in per_period:
        same = [v for _, t, v in entries if t == prft_type]
        if not same or any(v is None or abs(v - value) > PRFT_TOLERANCE for v in same):
            return False
    return True


def current_period(root: ET.Element, periods: list[ET.Element]) -> ET.Element | None:
    """The Period that contains MPD@publishTime on the MPD timeline (None if it cannot be determined)."""
    published, anchor = timestamp(root.get("publishTime")), timestamp(root.get("availabilityStartTime"))
    if published is None or anchor is None:
        return None
    now = published - anchor
    starts = period_starts(periods)
    for i, (period, start) in enumerate(zip(periods, starts)):
        if start is None or start > now:
            continue
        duration = seconds(period.get("duration")) if period.get("duration") is not None else None
        end = starts[i + 1] if i + 1 < len(periods) else (start + duration if duration is not None else None)
        if end is None or now < end:
            return period
    return None


def last_timeline_segment(element: ET.Element) -> tuple[float, float] | None:
    """(start, duration) of the last Segment of a SegmentTimeline whose last S element has a non-negative
    @r, in timescale units; None if the timeline repeats to the end of the Period, has no S element, or
    its first S element has no @t."""
    entries = children(element, "S")
    if not entries or entries[0].get("t") is None:
        return None
    t = 0.0
    start = duration = None
    for entry in entries:
        repeat, d = number(entry.get("r") or "0"), number(entry.get("d"))
        if repeat is None or d is None or repeat < 0:
            return None
        if entry.get("t") is not None:
            t = number(entry.get("t")) or 0.0
        start, duration = t + repeat * d, d
        t = start + d
    return (start, duration) if start is not None else None


def live_edge_problem(root: ET.Element, period: ET.Element, period_start: float | None,
                      adaptation_set: ET.Element) -> tuple[str | None, bool]:
    """P4-R175: the adjusted Segment availability start time of the last Segment of a SegmentTimeline with a
    non-negative last @r is before MPD@publishTime, and that time plus the Segment duration is after it.
    The largest effective @availabilityTimeOffset of the delivery paths is used; leap seconds are ignored. Returns
    (problem, settled): settled is False if the problem does not arise under every candidate reading of the
    ISO-pending combination details (Part 2 V-56 and V-57)."""
    published, anchor = timestamp(root.get("publishTime")), timestamp(root.get("availabilityStartTime"))
    if published is None or anchor is None or period_start is None:
        return None, True
    for representation in representations_or_none(adaptation_set):
        element = timeline(period, adaptation_set, representation)
        last = last_timeline_segment(element) if element is not None else None
        if last is None:
            continue
        timescale = number(template_value(period, adaptation_set, representation, "timescale", SEGMENT_INFO)) or 1.0
        pto = number(template_value(period, adaptation_set, representation, "presentationTimeOffset", SEGMENT_INFO)) or 0.0
        paths = delivery_paths(root, period, adaptation_set, representation)
        start, duration = last
        unadjusted = anchor + period_start + (start + duration - pto) / timescale

        def problem(ato: float) -> bool:
            adjusted = ao.adjusted_availability_start(unadjusted, ato)
            return ato != float("inf") and not (adjusted < published < adjusted + duration / timescale)

        ato = max(p.offset for p in paths)
        if problem(ato):
            settled = all(problem(max(p.readings[r] for p in paths)) for r in ao.CANDIDATE_READINGS)
            adjusted = unadjusted - ato
            return (f"the last Segment of the SegmentTimeline has the adjusted Segment availability start time "
                    f"{adjusted - anchor:g} s after MPD@availabilityStartTime (effective @availabilityTimeOffset "
                    f"{ato:g} s) and a duration of {duration / timescale:g} s; MPD@publishTime "
                    f"({published - anchor:g} s) shall be after the first and before their sum"), settled
    return None, True


def validate_low_latency(root: ET.Element) -> list[Finding]:
    findings: list[Finding] = []
    periods = children(root, "Period")
    descriptions = children(root, "ServiceDescription")
    period_descriptions = [d for period in periods for d in children(period, "ServiceDescription")]
    if not descriptions and (not periods or any(not children(period, "ServiceDescription") for period in periods)):
        findings.append(finding("ERROR", "P4_LL_SERVICE_DESCRIPTION_MISSING",
                                "A low-latency MPD shall contain a ServiceDescription element on MPD level, "
                                "or in every Period."))
    elif not descriptions:
        findings.append(finding("WARNING", "P4_LL_SERVICE_DESCRIPTION_ON_PERIOD",
                                "The ServiceDescription should be a child of the MPD element, except where the service "
                                "configuration changes intentionally at a Period boundary (not visible in the MPD)."))
    for level, label in [(root, "MPD")] + [(p, f"Period[{i}]") for i, p in enumerate(periods, 1)]:
        scopes: dict[tuple, int] = {}
        for description in children(level, "ServiceDescription"):
            key = tuple(sorted((s.get("schemeIdUri", ""), s.get("value", "")) for s in children(description, "Scope")))
            scopes[key] = scopes.get(key, 0) + 1
        for key, count in scopes.items():
            if count > 1:
                findings.append(finding("WARNING", "P4_LL_SERVICE_DESCRIPTION_AMBIGUOUS",
                                        f"{label}: {count} ServiceDescription elements "
                                        + ("without a Scope element" if not key else "with the same Scope")
                                        + "; at most one should be present (DVB-DASH 10.20.3: behaviour undefined)."))
    descriptions = descriptions + period_descriptions
    for description in descriptions:
        if description.get("id") is None:
            findings.append(finding("ERROR", "P4_LL_SERVICE_DESCRIPTION_ID_MISSING",
                                    "ServiceDescription@id shall be present (required by the 6th edition MPD schema)."))
    target_ms = None
    for description in descriptions:
        latencies = children(description, "Latency")
        if not latencies or all(latency.get("target") is None for latency in latencies):
            findings.append(finding("ERROR", "P4_LL_LATENCY_TARGET_MISSING",
                                    "ServiceDescription shall contain a Latency element with @target."))
        for latency in latencies:
            if target_ms is None and validate_number(latency.get("target")):
                target_ms = float(latency.get("target"))
        for rate in children(description, "PlaybackRate"):
            if rate.get("max") is None and rate.get("min") is None:
                findings.append(finding("ERROR", "P4_LL_PLAYBACK_RATE_EMPTY",
                                        "PlaybackRate shall contain at least one of @max and @min."))

    if not children(root, "LeapSecondInformation"):
        # P4-R208 is a "shall" unless the presentation does not remain accessible across a possible
        # leap second; the MPD does not tell, so the finding is a warning.
        findings.append(finding("WARNING", "P4_LL_LEAP_SECOND_INFORMATION_MISSING",
                                "The MPD has no LeapSecondInformation element; it shall be present unless the "
                                "presentation does not remain accessible across a possible leap second."))
    for utc in children(root, "UTCTiming"):
        if utc.get("schemeIdUri", "") not in LL_UTC_SCHEMES:
            findings.append(finding("ERROR", "P4_LL_UTC_TIMING_SCHEME",
                                    f"UTCTiming@schemeIdUri {utc.get('schemeIdUri', '')!r} is not one of the "
                                    f"low-latency schemes {sorted(LL_UTC_SCHEMES)}."))

    # An InbandEventStream of the scheme with @value 1 carries MPD validity expiration events. Other @value
    # codes of the scheme identify other MPD events (codes not checked against ISO/IEC 23009-1, R4-18), so
    # they are reported for information only.
    streams = [e for e in descendants(root, "InbandEventStream") if e.get("schemeIdUri") == MPD_VALIDITY_SCHEME]
    if not any((e.get("value") or "").strip() == "1" for e in streams):
        findings.append(finding("WARNING", "P4_LL_MPD_VALIDITY_EVENTS_MISSING",
                                f"Inband Event Streams with MPD validity expiration events ({MPD_VALIDITY_SCHEME}, "
                                f"@value 1) should be present."))
    for stream in streams:
        if (stream.get("value") or "").strip() != "1":
            findings.append(finding("INFO", "P4_LL_MPD_VALIDITY_EVENT_VALUE",
                                    f"InbandEventStream {MPD_VALIDITY_SCHEME} with @value {stream.get('value')!r} is not "
                                    f"an MPD validity expiration event stream (@value 1); other codes are not checked."))

    all_prfts = descendants(root, "ProducerReferenceTime")
    prft_ids = [p.get("id") for p in all_prfts]
    for duplicate in sorted({i for i in prft_ids if i is not None and prft_ids.count(i) > 1}):
        findings.append(finding("ERROR", "P4_LL_PRFT_ID_NOT_UNIQUE",
                                f"ProducerReferenceTime@id {duplicate!r} shall be unique within the MPD."))
    for description in descriptions:
        for latency in children(description, "Latency"):
            reference = latency.get("referenceId")
            if reference is not None and reference not in prft_ids:
                findings.append(finding("ERROR", "P4_LL_LATENCY_REFERENCE_UNKNOWN",
                                        f"Latency@referenceId {reference!r} shall be the @id of a ProducerReferenceTime element."))
    if len(periods) > 1:
        for description in children(root, "ServiceDescription"):
            for latency in children(description, "Latency"):
                reference = latency.get("referenceId")
                if reference is not None and reference in prft_ids and not mapping_throughout(periods, reference):
                    findings.append(finding("WARNING", "P4_LL_LATENCY_REFERENCE_MULTI_PERIOD",
                                            f"MPD-level Latency@referenceId {reference!r} in an MPD with {len(periods)} "
                                            f"Periods: it should not be present unless the mapping of the identified "
                                            f"ProducerReferenceTime applies throughout the Media Presentation (not "
                                            f"shown: a Period has no ProducerReferenceTime of the same @type with the "
                                            f"same offset to the MPD timeline)."))

    mpd_clocks = {descriptor_key(u) for u in children(root, "UTCTiming")}
    prft_clocks: set[tuple[tuple[str, str], ...]] = set()
    media_types: dict[str, bool] = {}
    for period in children(root, "Period"):
        for index, adaptation_set in enumerate(children(period, "AdaptationSet"), 1):
            label = f"Period {period.get('id') or '?'} AdaptationSet[{index}]"
            media = media_type(adaptation_set) or f"unknown ({label})"
            representations = children(adaptation_set, "Representation")
            as_prfts = children(adaptation_set, "ProducerReferenceTime")
            rep_prfts = {id(r): children(r, "ProducerReferenceTime") for r in representations}
            on_every = bool(representations) and all(rep_prfts[id(r)] for r in representations)
            if not as_prfts and any(rep_prfts.values()) and not on_every:
                findings.append(finding("ERROR", "P4_LL_PRFT_NOT_ON_EVERY_REPRESENTATION",
                                        f"{label}: ProducerReferenceTime shall be on the Adaptation Set or on every "
                                        f"Representation."))
            is_ll = bool(as_prfts) or on_every
            media_types[media] = media_types.get(media, False) or is_ll
            if not is_ll:
                continue  # not a Low-Latency Adaptation Set; R089 is checked per media type below
            # D-T-01/01a: per @type, the mappings of all Representations agree, and agree with the Adaptation Set.
            # The offset of an Adaptation Set element is computed with the timescale of each Representation.
            owners = representations_or_none(adaptation_set)
            for prft_type in sorted({p.get("type") or "encoder" for p in as_prfts + sum(rep_prfts.values(), [])}):
                rep_offsets, conflict = [], False
                for r in owners:
                    ts = number(template_value(period, adaptation_set, r, "timescale", SEGMENT_INFO)) or 1.0
                    own = [prft_offset(p, ts) for p in (rep_prfts[id(r)] if r is not None else [])
                           if (p.get("type") or "encoder") == prft_type]
                    own = [o for o in own if o is not None]
                    inherited = [prft_offset(p, ts) for p in as_prfts if (p.get("type") or "encoder") == prft_type]
                    inherited = [o for o in inherited if o is not None]
                    rep_offsets += own
                    if own and inherited and max(abs(a - b) for a in inherited for b in own) > PRFT_TOLERANCE:
                        conflict = True
                if rep_offsets and max(rep_offsets) - min(rep_offsets) > PRFT_TOLERANCE and not as_prfts:
                    findings.append(finding("WARNING", "P4_LL_PRFT_MAPPING_DIFFERS",
                                            f"{label}: the Representation-level ProducerReferenceTime elements of @type "
                                            f"{prft_type} differ by more than the working tolerance "
                                            f"({PRFT_TOLERANCE * 1000:g} ms); they shall describe the same mapping."))
                if conflict:
                    findings.append(finding("WARNING", "P4_LL_PRFT_MAPPING_CONFLICT",
                                            f"{label}: Adaptation Set and Representation ProducerReferenceTime of @type "
                                            f"{prft_type} differ by more than the working tolerance "
                                            f"({PRFT_TOLERANCE * 1000:g} ms); they shall describe the same mapping."))
            for prft in as_prfts + sum(rep_prfts.values(), []):
                prft_label = f"{label}/ProducerReferenceTime@id={prft.get('id')}"
                if prft.get("type") not in (None, "encoder", "captured"):
                    findings.append(finding("ERROR", "P4_LL_PRFT_TYPE_INVALID",
                                            f"{prft_label}@type shall be encoder or captured, not {prft.get('type')!r}."))
                clocks = children(prft, "UTCTiming")
                if not clocks or not any(descriptor_key(c) in mpd_clocks for c in clocks):
                    findings.append(finding("ERROR", "P4_LL_PRFT_UTC_TIMING_MISSING",
                                            f"{prft_label} shall contain a UTCTiming element identical to one in the MPD."))
                if clocks:  # a PRFT without UTCTiming is reported once, as R096
                    prft_clocks.add(tuple(sorted(descriptor_key(c) for c in clocks)))
                if prft.get("wallClockTime") is None:
                    findings.append(finding("ERROR", "P4_LL_PRFT_WALL_CLOCK_TIME_MISSING",
                                            f"{prft_label}@wallClockTime shall be present."))
                elif not DATE_TIME_TZ.match(prft.get("wallClockTime").strip()):
                    findings.append(finding("ERROR", "P4_LL_PRFT_WALL_CLOCK_TIME_FORMAT",
                                            f"{prft_label}@wallClockTime shall be an xs:dateTime with a time zone, "
                                            f"not {prft.get('wallClockTime')!r}."))
                prft_owners = [r for r in representations if prft in rep_prfts[id(r)]] or owners
                offsets = sorted({number(template_value(period, adaptation_set, r, "presentationTimeOffset",
                                                        SEGMENT_INFO) or "0")
                                  for r in prft_owners})
                # @presentationTime is required by the schema; its absence is a schema finding.
                if prft.get("presentationTime") is not None and \
                        any(number(prft.get("presentationTime")) != pto for pto in offsets):
                    shown = ", ".join(f"{pto:g}" for pto in offsets if pto is not None)
                    findings.append(finding("WARNING", "P4_LL_PRFT_PRESENTATION_TIME",
                                            f"{prft_label}@presentationTime should be @presentationTimeOffset ({shown}), "
                                            f"not {prft.get('presentationTime')}."))
            if not addressing_ok(period, adaptation_set):
                findings.append(finding("ERROR", "P4_LL_ADDRESSING",
                                        f"{label} shall use SegmentTemplate@duration with $Number$, or a SegmentTimeline "
                                        f"with $Number$/$Time$ in SegmentTemplate@media."))
            chunked = is_chunked(root, period, adaptation_set)
            if not chunked:
                scope = [e for level in (root, period) for e in children(level, "BaseURL")] + \
                    [e for name in SEGMENT_INFO for e in children(period, name)] + \
                    [e for name in (*SEGMENT_INFO, "BaseURL") for e in descendants(adaptation_set, name)]
                if any(e.get("availabilityTimeOffset") is not None or e.get("availabilityTimeComplete") is not None
                       for e in scope):
                    findings.append(finding("ERROR", "P4_LL_SEGMENT_AVAILABILITY_PRESENT",
                                            f"{label}: in a Low-Latency Segment Adaptation Set, @availabilityTimeOffset and "
                                            f"@availabilityTimeComplete shall be absent."))
            longest = max_segment_duration(period, adaptation_set)
            if target_ms is None or longest is None:
                continue
            target = target_ms / 1000.0
            if not chunked:
                if longest > 0.5 * target:
                    findings.append(finding("ERROR", "P4_LL_SEGMENT_DURATION_TOO_LONG",
                                            f"{label}: Segment duration {longest:g} s shall not exceed 50% of the target latency ({target:g} s)."))
                elif longest > 0.3 * target:
                    findings.append(finding("WARNING", "P4_LL_SEGMENT_DURATION_ABOVE_RECOMMENDED",
                                            f"{label}: Segment duration {longest:g} s should not exceed 30% of the target latency ({target:g} s)."))
                continue
            # Chunked Adaptation Set: the rules apply to every low-latency BaseURL path (effective
            # @availabilityTimeOffset > 0 or @availabilityTimeComplete false); a path with neither is a regular
            # path. Without any low-latency path (a Resync element only), every path is checked.
            all_paths = [p for r in owners for p in delivery_paths(root, period, adaptation_set, r)]
            ll_paths = [p for p in all_paths if p.offset > 0 or p.complete is False] or all_paths

            def out_of_bounds(ato: float) -> bool:
                return not (0 < ato < longest) or longest - ato >= target

            outside = [p for p in ll_paths if out_of_bounds(p.offset)]
            settled_outside = [p for p in outside if all(out_of_bounds(v) for v in p.candidates())]
            if settled_outside:
                path = settled_outside[0]
                findings.append(finding("ERROR", "P4_LL_CHUNKED_ATO_INVALID",
                                        f"{label}: the effective @availabilityTimeOffset {ao.fmt(path.offset)} s shall be greater "
                                        f"than 0, smaller than the maximum Segment duration ({longest:g} s), and the maximum "
                                        f"Segment duration minus it shall be smaller than the target latency ({target:g} s)."))
            elif outside:
                path = outside[0]
                findings.append(finding("WARNING", "P4_AVAILABILITY_TIME_OFFSET_READING",
                                        f"{label}: the effective @availabilityTimeOffset {ao.fmt(path.offset)} s of the working reading "
                                        f"of Part 2 is outside the bounds of P4-R260, but not under every reading of the ISO "
                                        f"combination rule ({', '.join(ao.fmt(v) for v in sorted(path.candidates()))} s; ISO "
                                        f"verification pending, V-56 and V-57)."))
            not_false = [p for p in ll_paths if p.complete is not False]
            settled_not_false = [p for p in not_false if all(c is not False for _v, c in p.candidate_values())]
            if settled_not_false:
                atc = settled_not_false[0].complete
                findings.append(finding("ERROR", "P4_LL_CHUNKED_ATC_NOT_FALSE",
                                        f"{label}: the effective @availabilityTimeComplete shall be false, not "
                                        f"{'true (default)' if atc else 'an invalid value'}."))
            elif not_false:
                findings.append(finding("WARNING", "P4_AVAILABILITY_TIME_OFFSET_READING",
                                        f"{label}: the effective @availabilityTimeComplete is not false under the working "
                                        f"reading of Part 2, but is false under another reading of which "
                                        f"@availabilityTimeComplete applies (ISO verification pending, V-58)."))
            # P4-R262: on the Adaptation Set level or above (including the low-latency BaseURL), and
            # @availabilityTimeComplete on one element only per delivery path. Several @availabilityTimeOffset values on
            # a path are additive and no longer a finding (ED-12 supplement D5).
            misplaced = False
            for r in owners:
                for path in delivery_paths(root, period, adaptation_set, r):
                    elements = path.segment_info + list(path.used)
                    if r is not None and any(e in list(r) for e in elements
                                             if e.get("availabilityTimeOffset") is not None
                                             or e.get("availabilityTimeComplete") is not None):
                        misplaced = True
                    if len([e for e in elements if e.get("availabilityTimeComplete") is not None]) > 1:
                        misplaced = True
            if misplaced:
                findings.append(finding("WARNING", "P4_LL_AVAILABILITY_NOT_ON_ADAPTATION_SET",
                                        f"{label}: @availabilityTimeOffset and @availabilityTimeComplete should be signalled "
                                        f"on the Adaptation Set level or above (including the low-latency BaseURL), and "
                                        f"@availabilityTimeComplete on one element only."))
            if any(not descendants(r, "Resync") for r in representations) and not children(adaptation_set, "Resync"):
                findings.append(finding("WARNING", "P4_LL_CHUNKED_RESYNC_MISSING",
                                        f"{label}: a Resync element should be assigned to each Representation."))
            if len(representations) > 1:
                # One of two options should be applied (P4-R117, P4-R118): (a) the maximum Segment duration is smaller
                # than the target latency (shall) and than half of it (should), or (b) the lowest-bandwidth
                # Representation has a Resync element with @type 1 or 2, @marker true and @dT at most the target
                # latency (and, recommended, smaller than half of it).
                best_dt = None
                rated = [r for r in representations if number(r.get("bandwidth")) is not None]
                lowest_rate = min((number(r.get("bandwidth")) for r in rated), default=None)
                for lowest in [r for r in rated if number(r.get("bandwidth")) == lowest_rate]:
                    timescale = number(template_value(period, adaptation_set, lowest, "timescale")) or 1.0
                    for resync in children(lowest, "Resync") + children(adaptation_set, "Resync"):
                        d_t = number(resync.get("dT"))
                        # xs:boolean: "true" or "1" (Part 4 writes TRUE, which is not an xs:boolean value)
                        if resync.get("type") in ("1", "2") and xs_boolean(resync.get("marker"), False) \
                                and d_t is not None and d_t / timescale <= target:
                            best_dt = d_t / timescale if best_dt is None else min(best_dt, d_t / timescale)
                if longest >= target and best_dt is None:
                    # The governing sentence is a "should" (one of two options should be applied).
                    findings.append(finding("WARNING", "P4_LL_CHUNKED_SEGMENT_DURATION",
                                            f"{label}: Segment duration {longest:g} s should be smaller than the target latency "
                                            f"({target:g} s), or the lowest-bandwidth Representation should have a Resync "
                                            f"element with @type 1 or 2, @marker true and @dT at most the target latency."))
                elif longest >= 0.5 * target and (best_dt is None or best_dt >= 0.5 * target):
                    findings.append(finding("WARNING", "P4_LL_CHUNKED_SEGMENT_DURATION_ABOVE_HALF",
                                            f"{label}: the maximum Segment duration ({longest:g} s) or the @dT of the Resync "
                                            f"element of the lowest-bandwidth Representation should be smaller than half of "
                                            f"the target latency ({target:g} s)."))
    if len(prft_clocks) > 1:
        findings.append(finding("ERROR", "P4_LL_PRFT_UTC_TIMING_DIFFERS",
                                "The UTCTiming elements in the ProducerReferenceTime elements shall be identical "
                                "for every Low-Latency Adaptation Set."))
    for media, has_ll in sorted(media_types.items()):
        if not has_ll:
            findings.append(finding("ERROR", "P4_LL_ADAPTATION_SET_MISSING",
                                    f"Media type {media}: at least one Low-Latency Adaptation Set (with ProducerReferenceTime) shall be present."))
    return findings


def low_latency_service(root: ET.Element) -> bool:
    """A low-latency service (Part 2 #low-latency-service, the same test as the Part 2 validator):
    MPD@profiles has the low-latency profile identifier, or a ServiceDescription of the MPD or of a
    Period has a Latency element with @target."""
    if LL_PROFILE in split_profiles(root.get("profiles")):
        return True
    return any(latency.get("target") is not None
               for level in [root, *children(root, "Period")]
               for description in children(level, "ServiceDescription")
               for latency in children(description, "Latency"))


def validate_mpd(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        return [Finding("ERROR", "MPD_XML_PARSE_ERROR", f"XML parse error: {exc}")]

    if local_name(root.tag) != "MPD":
        return [Finding("ERROR", "MPD_ROOT_NOT_MPD", "Root element is not MPD.")]

    if root.get("type") != "dynamic":
        findings.append(finding("ERROR", "P4_TYPE_NOT_DYNAMIC", "Live MPD@type shall be dynamic."))
    if not root.get("availabilityStartTime"):
        findings.append(finding("ERROR", "P4_AVAILABILITY_START_TIME_MISSING", "MPD@availabilityStartTime shall be present."))
    if not root.get("publishTime"):
        findings.append(finding("ERROR", "P4_PUBLISH_TIME_MISSING", "MPD@publishTime shall be present."))

    periods = children(root, "Period")
    end_known = root.get("mediaPresentationDuration") or (periods and periods[-1].get("duration"))
    if root.get("type") == "dynamic" and not end_known and not root.get("minimumUpdatePeriod"):
        findings.append(finding("ERROR", "P4_MINIMUM_UPDATE_PERIOD_MISSING",
                                "MPD@minimumUpdatePeriod shall be present when the presentation end time is not known "
                                "(no MPD@mediaPresentationDuration and no @duration of the last Period)."))

    if not children(root, "UTCTiming"):
        findings.append(finding("ERROR", "P4_UTC_TIMING_MISSING", "A live MPD shall contain at least one UTCTiming element."))
    # http-ntp is permitted in low-latency services (Part 2 #clock-sync, #low-latency-service).
    low_latency = low_latency_service(root)
    for utc in children(root, "UTCTiming"):
        scheme = utc.get("schemeIdUri", "")
        if scheme not in PERMITTED_UTC_SCHEMES and not (low_latency and scheme in LL_UTC_SCHEMES):
            findings.append(finding("ERROR", "P4_UTC_TIMING_SCHEME_NOT_PERMITTED",
                                    f"UTCTiming@schemeIdUri {scheme!r} is not permitted by Part 2 #clock-sync"
                                    + ("" if low_latency else " (http-ntp only in low-latency services)") + "."))

    spd, tsbd = seconds(root.get("suggestedPresentationDelay")), seconds(root.get("timeShiftBufferDepth"))
    if spd is not None and tsbd is not None and spd >= tsbd:
        findings.append(finding("ERROR", "P4_SUGGESTED_PRESENTATION_DELAY_TOO_LARGE",
                                f"MPD@suggestedPresentationDelay ({spd:g} s) shall not result in an effective time shift "
                                f"buffer of zero or negative duration (MPD@timeShiftBufferDepth {tsbd:g} s)."))

    if not periods:
        findings.append(finding("ERROR", "P4_PERIOD_MISSING", "At least one Period shall be present."))
    elif is_negative_duration(periods[0].get("start")):
        findings.append(finding("ERROR", "P4_FIRST_PERIOD_START_NEGATIVE",
                                "The first Period shall start at or after the zero point of the MPD timeline."))
    elif root.get("type") == "dynamic" and periods[0].get("start") is None:
        findings.append(finding("ERROR", "P4_FIRST_PERIOD_START_MISSING",
                                "The first Period of a dynamic MPD shall have a Period@start attribute (IOP v4.3 Tables 8 and 13)."))

    adaptation_sets = descendants(root, "AdaptationSet")
    period_of = {id(a): period for period in periods for a in children(period, "AdaptationSet")}
    starts = {id(period): start for period, start in zip(periods, period_starts(periods))}
    live_edge_period = current_period(root, periods)
    if not adaptation_sets:
        findings.append(finding("WARNING", "P4_ADAPTATION_SET_MISSING", "The MPD has no AdaptationSet."))

    for as_index, adaptation_set in enumerate(adaptation_sets, 1):
        label = f"AdaptationSet[{as_index}]"
        if root.get("minimumUpdatePeriod") is not None and adaptation_set.get("id") is None:
            findings.append(finding("ERROR", "P4_ADAPTATION_SET_ID_MISSING",
                                    f"{label}: AdaptationSet@id shall be present in an MPD that is updated."))
        period = period_of[id(adaptation_set)]
        owners = representations_or_none(adaptation_set)
        on_representation = any(
            e.get(attribute) is not None for r in owners if r is not None
            for name in (*SEGMENT_INFO, "BaseURL") for e in children(r, name)
            for attribute in ("availabilityTimeOffset", "availabilityTimeComplete"))
        window_differs, window_settled = ao.differs([delivery_paths(root, period, adaptation_set, r) for r in owners])
        if window_differs and window_settled:
            findings.append(finding("ERROR", "P4_AVAILABILITY_WINDOW_DIFFERS",
                                    f"{label}: @availabilityTimeOffset and @availabilityTimeComplete shall have the same "
                                    f"effective value for every Representation."))
        elif window_differs:
            findings.append(finding("WARNING", "P4_AVAILABILITY_TIME_OFFSET_READING",
                                    f"{label}: the effective availability values differ between Representations under the "
                                    f"working reading of Part 2, but not under every reading of the ISO combination and "
                                    f"completeness rules (ISO verification pending, V-56 to V-58)."))
            if on_representation:
                findings.append(finding("WARNING", "P4_AVAILABILITY_ON_REPRESENTATION",
                                        f"{label}: the availability attributes should be signalled on Adaptation Set level or above."))
        elif on_representation:
            findings.append(finding("WARNING", "P4_AVAILABILITY_ON_REPRESENTATION",
                                    f"{label}: the availability attributes should be signalled on Adaptation Set level or above."))
        if root.get("type") == "dynamic" and \
                len({time_shift_buffers(root, period, adaptation_set, r) for r in owners}) > 1:
            findings.append(finding("ERROR", "P4_TIME_SHIFT_BUFFER_DIFFERS",
                                    f"{label}: the time shift buffer depth in effect shall be the same for every "
                                    f"Representation."))
        problem, settled = live_edge_problem(root, period, starts.get(id(period)), adaptation_set) \
            if root.get("type") == "dynamic" and period is live_edge_period else (None, True)
        if problem and settled:
            findings.append(finding("ERROR", "P4_LIVE_EDGE_TIMELINE", f"{label}: {problem}."))
        elif problem:
            findings.append(finding("WARNING", "P4_AVAILABILITY_TIME_OFFSET_READING",
                                    f"{label}: under the working reading of Part 2, {problem}; not under every reading "
                                    f"of the ISO combination rule (ISO verification pending, V-56 and V-57)."))
        if not adaptation_set.get("mimeType") and not adaptation_set.get("contentType"):
            findings.append(finding("WARNING", "P4_AS_TYPE_MISSING", f"{label} has neither @mimeType nor @contentType."))
        if not has_segment_timing(period_of[id(adaptation_set)], adaptation_set):
            findings.append(finding("WARNING", "P4_SEGMENT_TIMING_MISSING",
                                    f"{label} has no SegmentTemplate@duration and no SegmentTimeline in effect "
                                    f"(Part 4 describes live timing with one of them)."))

    for name in (*SEGMENT_INFO, "BaseURL"):
        for element in descendants(root, name):
            ato = element.get("availabilityTimeOffset")
            if ato is not None and ato != "INF" and not validate_number(ato):
                findings.append(finding("ERROR", "P4_AVAILABILITY_TIME_OFFSET_INVALID",
                                        f"{name}@availabilityTimeOffset shall be numeric or INF, not {ato!r}."))

    for service_description in children(root, "ServiceDescription"):
        for latency in children(service_description, "Latency"):
            target = latency.get("target")
            if target is not None and not validate_number(target):
                findings.append(finding("ERROR", "P4_LATENCY_TARGET_INVALID", "ServiceDescription/Latency@target shall be numeric when present."))

    if LL_PROFILE in split_profiles(root.get("profiles")):
        findings += validate_low_latency(root)
    return findings


def format_findings(path: Path, findings: Iterable[Finding]) -> str:
    lines = [f"{path}:"]
    lines.extend(f"  {finding.severity}: {finding.code}: {finding.message}" for finding in findings)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mpd", nargs="+", type=Path)
    parser.add_argument("--warnings-as-errors", action="store_true")
    args = parser.parse_args(argv)

    exit_code = 0
    for mpd in args.mpd:
        findings = validate_mpd(mpd)
        if findings:
            print(format_findings(mpd, findings))
        else:
            print(f"{mpd}: OK")
        if any(f.severity == "ERROR" for f in findings) or (args.warnings_as_errors and findings):
            exit_code = 1
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
