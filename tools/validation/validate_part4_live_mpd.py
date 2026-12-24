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

The effective @availabilityTimeOffset of a Representation is computed here as the value of the
segment information in effect (lowest level wins) plus the values of the BaseURL elements of the
MPD, Period, Adaptation Set and Representation levels. Part 2 #availability-time-offset permits
at most one of them, so that the sum and the lowest-level value agree.

The low-latency checks apply when MPD@profiles contains the low-latency profile
identifier.
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

LL_PROFILE = "http://www.dashif.org/guidelines/low-latency-live-v5"
MPD_VALIDITY_SCHEME = "urn:mpeg:dash:event:2012"
SEGMENT_INFO = ("SegmentTemplate", "SegmentBase", "SegmentList")

# Finding code -> Part 4 requirement identifiers it checks.
REQUIREMENTS = {
    "P4_TYPE_NOT_DYNAMIC": ("P4-R014",),
    "P4_AVAILABILITY_START_TIME_MISSING": ("P4-R015",),
    "P4_PUBLISH_TIME_MISSING": ("P4-R016",),
    "P4_MINIMUM_UPDATE_PERIOD_MISSING": ("P4-R017",),
    "P4_UTC_TIMING_MISSING": ("P4-R063",),
    "P4_UTC_TIMING_SCHEME_NOT_PERMITTED": ("P4-R063",),
    "P4_SUGGESTED_PRESENTATION_DELAY_TOO_LARGE": ("P4-R182",),
    "P4_ADAPTATION_SET_ID_MISSING": ("P4-R191",),
    "P4_LL_SERVICE_DESCRIPTION_MISSING": ("P4-R075", "P4-R249"),
    "P4_LL_SERVICE_DESCRIPTION_ON_PERIOD": ("P4-R250",),
    "P4_LL_SERVICE_DESCRIPTION_ID_MISSING": ("P4-R250",),
    "P4_LL_LATENCY_REFERENCE_UNKNOWN": ("P4-R251",),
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
    "P4_LL_CHUNKED_RESYNC_MISSING": ("P4-R112",),
    "P4_LL_CHUNKED_SEGMENT_DURATION": ("P4-R117", "P4-R118"),
}

# Finding code -> basis, for findings that do not check a Part 4 requirement.
SCHEMA = "MPD schema"
PLAUSIBILITY = "validator check, not a Part 4 requirement"
OTHER_BASIS = {
    "P4_PERIOD_MISSING": SCHEMA,
    "P4_FIRST_PERIOD_START_NEGATIVE": "Part 2 #first-last-period-timing (Part 4 refers to it)",
    "P4_AVAILABILITY_WINDOW_DIFFERS": "Part 2 P2-R169 #segment-availability-general (Part 4 refers to it)",
    "P4_AVAILABILITY_ON_REPRESENTATION": "Part 2 P2-R206 #segment-availability-general (Part 4 refers to it)",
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


def is_chunked(root: ET.Element, period: ET.Element, adaptation_set: ET.Element) -> bool:
    """A Chunked Adaptation Set: it has a Resync element, or an @availabilityTimeOffset or
    @availabilityTimeComplete="false" applies to it from any level (MPD and Period BaseURL, Period,
    Adaptation Set and Representation segment information)."""
    if descendants(adaptation_set, "Resync"):
        return True
    scope = children(root, "BaseURL") + children(period, "BaseURL") + \
        [e for name in SEGMENT_INFO for e in children(period, name)] + \
        [e for name in (*SEGMENT_INFO, "BaseURL") for e in descendants(adaptation_set, name)]
    return any(e.get("availabilityTimeOffset") is not None or e.get("availabilityTimeComplete") == "false"
               for e in scope)


def seconds(value: str | None) -> float | None:
    """An xs:duration without years and months in seconds."""
    m = DURATION.match((value or "").strip())
    if not m or m.group(1) or m.group(2):
        return None
    d, h, mi, sec = (float(x) if x else 0.0 for x in m.groups()[2:])
    return ((d * 24 + h) * 60 + mi) * 60 + sec


def availability_signalling(root: ET.Element, period: ET.Element, adaptation_set: ET.Element,
                            representation: ET.Element | None) -> tuple:
    """The availability attributes that apply to a Representation, level by level."""
    out = []
    for level in [root, *levels(period, adaptation_set, representation)]:
        for name in (*SEGMENT_INFO, "BaseURL"):
            for element in children(level, name)[:1]:
                for attribute in ("availabilityTimeOffset", "availabilityTimeComplete"):
                    if element.get(attribute) is not None:
                        out.append((local_name(level.tag), name, attribute, element.get(attribute)))
    return tuple(out)


def effective_availability(root: ET.Element, period: ET.Element, adaptation_set: ET.Element,
                           representation: ET.Element | None) -> tuple[float, str | None]:
    """Effective @availabilityTimeOffset (segment information in effect plus BaseURL values) and
    effective @availabilityTimeComplete (lowest level wins)."""
    ato = number(template_value(period, adaptation_set, representation, "availabilityTimeOffset", SEGMENT_INFO)) or 0.0
    atc = None
    for level in [root, *levels(period, adaptation_set, representation)]:
        for base in children(level, "BaseURL")[:1]:
            ato += number(base.get("availabilityTimeOffset")) or 0.0
            atc = base.get("availabilityTimeComplete", atc)
        for name in SEGMENT_INFO:
            for element in children(level, name):
                atc = element.get("availabilityTimeComplete", atc)
    return ato, atc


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
        digits = "".join(ch for ch in rest if ch.isdigit())
        text = head + "." + (digits[:6].ljust(6, "0")) + rest[len(digits):]
    try:
        return datetime.fromisoformat(text).timestamp() - presentation / timescale
    except ValueError:
        return None


def is_negative_duration(value: str | None) -> bool:
    return bool(value) and value.strip().startswith("-")


def descriptor_key(element: ET.Element) -> tuple[str, str]:
    return (element.get("schemeIdUri") or "", element.get("value") or "")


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
                                "The ServiceDescription should be a child of the MPD element."))
    descriptions = descriptions + period_descriptions
    for description in descriptions:
        if description.get("id") is None:
            findings.append(finding("WARNING", "P4_LL_SERVICE_DESCRIPTION_ID_MISSING",
                                    "ServiceDescription@id should be present."))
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

    validity = [e for e in descendants(root, "InbandEventStream") if e.get("schemeIdUri") == MPD_VALIDITY_SCHEME]
    if not validity:
        findings.append(finding("WARNING", "P4_LL_MPD_VALIDITY_EVENTS_MISSING",
                                f"Inband Event Streams with MPD validity expiration events ({MPD_VALIDITY_SCHEME}) should be present."))
    for stream in validity:
        if stream.get("value") != "1":
            findings.append(finding("ERROR", "P4_LL_MPD_VALIDITY_EVENT_VALUE",
                                    f"InbandEventStream {MPD_VALIDITY_SCHEME}@value shall be 1, not {stream.get('value')!r}."))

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

    mpd_clocks = {descriptor_key(u) for u in children(root, "UTCTiming")}
    prft_clocks: set[tuple[tuple[str, str], ...]] = set()
    media_types: dict[str, bool] = {}
    for period in children(root, "Period"):
        for index, adaptation_set in enumerate(children(period, "AdaptationSet"), 1):
            label = f"Period {period.get('id') or '?'} AdaptationSet[{index}]"
            media = adaptation_set.get("contentType") or (adaptation_set.get("mimeType") or "").split("/")[0] or "?"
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
            for prft_type in sorted({p.get("type") or "encoder" for p in as_prfts + sum(rep_prfts.values(), [])}):
                as_offsets = []
                for prft in as_prfts:
                    if (prft.get("type") or "encoder") == prft_type:
                        ts = number(template_value(period, adaptation_set, None, "timescale", SEGMENT_INFO)) or 1.0
                        as_offsets.append(prft_offset(prft, ts))
                rep_offsets = []
                for r in representations:
                    ts = number(template_value(period, adaptation_set, r, "timescale", SEGMENT_INFO)) or 1.0
                    rep_offsets += [prft_offset(p, ts) for p in rep_prfts[id(r)] if (p.get("type") or "encoder") == prft_type]
                rep_offsets = [o for o in rep_offsets if o is not None]
                as_offsets = [o for o in as_offsets if o is not None]
                if rep_offsets and max(rep_offsets) - min(rep_offsets) > PRFT_TOLERANCE and not as_prfts:
                    findings.append(finding("WARNING", "P4_LL_PRFT_MAPPING_DIFFERS",
                                            f"{label}: the Representation-level ProducerReferenceTime elements of @type "
                                            f"{prft_type} differ by more than the working tolerance "
                                            f"({PRFT_TOLERANCE * 1000:g} ms); they shall describe the same mapping."))
                if as_offsets and rep_offsets and max(abs(a - b) for a in as_offsets for b in rep_offsets) > PRFT_TOLERANCE:
                    findings.append(finding("WARNING", "P4_LL_PRFT_MAPPING_CONFLICT",
                                            f"{label}: Adaptation Set and Representation ProducerReferenceTime of @type "
                                            f"{prft_type} differ by more than the working tolerance "
                                            f"({PRFT_TOLERANCE * 1000:g} ms); they shall describe the same mapping."))
            prfts = as_prfts or sum(rep_prfts.values(), [])
            for prft in prfts:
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
                owners = [r for r in representations if prft in rep_prfts[id(r)]] or representations_or_none(adaptation_set)
                offsets = sorted({number(template_value(period, adaptation_set, r, "presentationTimeOffset",
                                                        ("SegmentTemplate", "SegmentBase", "SegmentList")) or "0")
                                  for r in owners})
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
            else:
                effective = [effective_availability(root, period, adaptation_set, r)
                             for r in representations_or_none(adaptation_set)]
                for ato, atc in effective:
                    if not (0 < ato < longest) or longest - ato >= target:
                        findings.append(finding("ERROR", "P4_LL_CHUNKED_ATO_INVALID",
                                                f"{label}: the effective @availabilityTimeOffset {ato:g} s shall be greater than 0, "
                                                f"smaller than the maximum Segment duration ({longest:g} s), and the maximum Segment "
                                                f"duration minus it shall be smaller than the target latency ({target:g} s)."))
                        break
                for ato, atc in effective:
                    if atc not in ("false", "0"):
                        findings.append(finding("ERROR", "P4_LL_CHUNKED_ATC_NOT_FALSE",
                                                f"{label}: the effective @availabilityTimeComplete shall be false, not {atc or 'absent'}."))
                        break
                signalled = [e for name in (*SEGMENT_INFO, "BaseURL")
                             for e in children(root, name) + children(period, name) + descendants(adaptation_set, name)
                             if e.get("availabilityTimeOffset") is not None or e.get("availabilityTimeComplete") is not None]
                on_as = [e for e in children(adaptation_set, "SegmentTemplate")
                         if e.get("availabilityTimeOffset") is not None and e.get("availabilityTimeComplete") is not None]
                if not on_as or len(signalled) > 1:
                    findings.append(finding("WARNING", "P4_LL_AVAILABILITY_NOT_ON_ADAPTATION_SET",
                                            f"{label}: @availabilityTimeOffset and @availabilityTimeComplete should be signalled "
                                            f"once, on the SegmentTemplate of the Adaptation Set."))
                if any(not descendants(r, "Resync") for r in representations) and not children(adaptation_set, "Resync"):
                    findings.append(finding("WARNING", "P4_LL_CHUNKED_RESYNC_MISSING",
                                            f"{label}: a Resync element should be assigned to each Representation."))
                if len(representations) > 1 and longest >= target:
                    resync_ok = False
                    rated = [r for r in representations if number(r.get("bandwidth")) is not None]
                    lowest_rate = min((number(r.get("bandwidth")) for r in rated), default=None)
                    for lowest in [r for r in rated if number(r.get("bandwidth")) == lowest_rate]:
                        timescale = number(template_value(period, adaptation_set, lowest, "timescale")) or 1.0
                        for resync in children(lowest, "Resync") + children(adaptation_set, "Resync"):
                            d_t = number(resync.get("dT"))
                            # xs:boolean: "true" or "1" (Part 4 writes TRUE, which is not an xs:boolean value)
                            if resync.get("type") in ("1", "2") and resync.get("marker") in ("true", "1") \
                                    and d_t is not None and d_t / timescale <= target:
                                resync_ok = True
                    if not resync_ok:
                        # The governing sentence is a "should" (one of two options should be applied).
                        findings.append(finding("WARNING", "P4_LL_CHUNKED_SEGMENT_DURATION",
                                                f"{label}: Segment duration {longest:g} s should be smaller than the target latency "
                                                f"({target:g} s), or the lowest-bandwidth Representation should have a Resync "
                                                f"element with @type 1 or 2, @marker true and @dT at most the target latency."))
    if len(prft_clocks) > 1:
        findings.append(finding("ERROR", "P4_LL_PRFT_UTC_TIMING_DIFFERS",
                                "The UTCTiming elements in the ProducerReferenceTime elements shall be identical "
                                "for every Low-Latency Adaptation Set."))
    for media, has_ll in sorted(media_types.items()):
        if not has_ll:
            findings.append(finding("ERROR", "P4_LL_ADAPTATION_SET_MISSING",
                                    f"Media type {media}: at least one Low-Latency Adaptation Set (with ProducerReferenceTime) shall be present."))
    return findings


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
    # http-ntp is permitted in low-latency services (Part 2 #clock-sync). A service is taken as
    # low-latency if it signals the low-latency profile or a ServiceDescription with a Latency
    # element on MPD or Period level, the same test as the Part 2 validator.
    low_latency = LL_PROFILE in split_profiles(root.get("profiles")) or any(
        children(description, "Latency") for level in [root, *children(root, "Period")]
        for description in children(level, "ServiceDescription"))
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

    adaptation_sets = descendants(root, "AdaptationSet")
    period_of = {id(a): period for period in periods for a in children(period, "AdaptationSet")}
    if not adaptation_sets:
        findings.append(finding("WARNING", "P4_ADAPTATION_SET_MISSING", "The MPD has no AdaptationSet."))

    for as_index, adaptation_set in enumerate(adaptation_sets, 1):
        label = f"AdaptationSet[{as_index}]"
        if root.get("minimumUpdatePeriod") is not None and adaptation_set.get("id") is None:
            findings.append(finding("ERROR", "P4_ADAPTATION_SET_ID_MISSING",
                                    f"{label}: AdaptationSet@id shall be present in an MPD that is updated."))
        period = period_of[id(adaptation_set)]
        signalling = {availability_signalling(root, period, adaptation_set, r)
                      for r in representations_or_none(adaptation_set)}
        if len({effective_availability(root, period, adaptation_set, r)
                for r in representations_or_none(adaptation_set)}) > 1:
            findings.append(finding("ERROR", "P4_AVAILABILITY_WINDOW_DIFFERS",
                                    f"{label}: @availabilityTimeOffset and @availabilityTimeComplete shall have the same "
                                    f"effective value for every Representation."))
        elif any(level == "Representation" for entry in signalling for (level, *_rest) in entry):
            findings.append(finding("WARNING", "P4_AVAILABILITY_ON_REPRESENTATION",
                                    f"{label}: the availability attributes should be signalled on Adaptation Set level or above."))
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
