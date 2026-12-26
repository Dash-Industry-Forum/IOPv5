#!/usr/bin/env python3
"""Validate DASH-IF IOP v5 Part 2 (Core principles and CMAF mapping) MPD signalling.

Checks the requirements of Part 2 that can be decided from the MPD alone. Every
finding code is mapped to the requirement identifiers of
docs/reconciliation/part02/requirements.yaml in REQUIREMENTS below; codes mapped to
no identifier check ISO/IEC 23009-1 rules or heuristics that Part 2 does not state.

Usage:
    python tools/validation/validate_part2_core_cmaf_mpd.py MPD [MPD ...] [--warnings-as-errors]
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable

sys.path.insert(0, str(Path(__file__).resolve().parent))
import availability_offset as ao  # noqa: E402  (shared effective @availabilityTimeOffset, ED-12 supplement D5)

# Finding code -> Part 2 requirement identifiers (read by tools/reconciliation/requirements_inventory.py).
REQUIREMENTS = {
    "P2_PROFILES_MISSING": ("P2-R004",),
    "P2_PROFILES_UNRECOGNIZED": (),
    "P2_PROFILES_NOT_SUBSET": ("P2-R215",),  # experimental: interim rule of an open question
    "P2_PERIOD_MISSING": ("P2-R004",),
    "P2_PERIOD_ZERO_DURATION": ("P2-R010",),
    "P2_PERIOD_OVERLAP": (),  # Periods are consecutive (ISO/IEC 23009-1)
    "P2_PERIOD_GAP": (),  # WARNING: an early terminated Period (IOP v4.3; permitted, like a signalled gap)
    "P2_STATIC_FIRST_PERIOD_START": ("P2-R012",),
    "P2_STATIC_LAST_PERIOD_DURATION": ("P2-R012",),
    "P2_STATIC_AVAILABILITY_ATTRIBUTE": ("P2-R170",),
    "P2_DYNAMIC_FIRST_PERIOD_START": ("P2-R013",),
    "P2_MPD_DURATION_MISMATCH": ("P2-R016",),
    "P2_TIMELINE_PERIOD_NOT_COVERED": ("P2-R022", "P2-R198"),  # WARNING: a gap signalled at the Period start or end
    "P2_UNNECESSARY_SEGMENT_REFERENCE": ("P2-R163",),
    "P2_STATIC_MUP_PRESENT": ("P2-R113",),
    "P2_STATIC_DYNAMIC_ATTRIBUTE": ("P2-R114",),
    "P2_ADAPTATION_SET_MISSING": ("P2-R004",),
    "P2_AS_TYPE_MISSING": (),  # ISO/IEC 23009-1: @mimeType on the Adaptation Set or every Representation (not @contentType)
    "P2_REPRESENTATION_MISSING": ("P2-R004",),
    "P2_CODECS_MISSING": (),  # ISO/IEC 23009-1 and CMAF codec signalling; P2-R029 is informative
    "P2_BANDWIDTH_INVALID": ("P2-R108",),
    "P2_SEGMENT_ADDRESSING_MISSING": ("P2-R035",),
    "P2_ADDRESSING_MODE_UNDEFINED": ("P2-R138", "P2-R184"),
    "P2_ADDRESSING_FEATURE_NOT_PERMITTED": ("P2-R185",),
    "P2_CONTENT_COMPONENT_PRESENT": ("P2-R205",),
    "P2_PROFILE_MP2T": ("P2-R213",),
    "P2_SEGMENT_INFO_MIXED": ("P2-R186",),
    "P2_SEGMENT_TIMELINE_MULTIPLE": ("P2-R187",),
    "P2_ADDRESSING_MODE_MIXED": ("P2-R031",),
    "P2_TIMESCALE_MISSING": ("P2-R020", "P2-R039"),
    "P2_SEGMENT_TIMESCALE_INVALID": ("P2-R020",),
    "P2_TIMESCALE_EXCEEDS_JS_MAX": ("P2-R134",),
    "P2_TIME_VALUE_EXCEEDS_JS_MAX": ("P2-R134",),
    "P2_SEGMENT_DURATION_INVALID": ("P2-R035",),
    "P2_SEGMENT_START_NUMBER_INVALID": (),  # schema type xs:unsignedLong
    "P2_SEGMENT_MEDIA_MISSING": ("P2-R042", "P2-R046"),
    "P2_SEGMENT_INIT_MISSING": ("P2-R043", "P2-R047"),
    "P2_SEGMENT_TEMPLATE_VARIABLE_MISSING": ("P2-R044", "P2-R048"),
    "P2_INIT_TEMPLATE_VARIABLE": ("P2-R189",),
    "P2_SIMPLE_TIME_ADDRESSING": ("P2-R190",),
    "P2_SEGMENT_DURATION_EXCEEDS_MAX": ("P2-R191",),
    "P2_TIMELINE_EMPTY": ("P2-R045",),
    "P2_TIMELINE_GAP": ("P2-R198",),  # WARNING: a gap signalled between S elements (permitted)
    "P2_TIMELINE_OVERLAP": ("P2-R160",),
    "P2_GAP_FREE_VIOLATION": ("P2-R202", "P2-R203", "P2-R210"),
    "P2_TIMELINE_WITH_DURATION": ("P2-R212",),  # experimental: ISO verification pending (V-08)
    "P2_TEMPLATE_NUMBER_AND_TIME": ("P2-R211",),  # experimental: interim rule of an open question
    "P2_S_N_PRESENT": ("P2-R142",),
    "P2_S_R_NEGATIVE_NOT_LAST": ("P2-R141",),
    "P2_EPTDELTA_WITH_TIMELINE": ("P2-R143",),
    "P2_EPTDELTA_OUT_OF_RANGE": ("P2-R209",),
    "P2_INDEXED_BASEURL_MISSING": ("P2-R037",),
    "P2_INDEXED_INDEXRANGE_MISSING": ("P2-R038",),
    "P2_INDEXED_INIT_RANGE_MISSING": ("P2-R040",),
    "P2_INDEXED_INIT_SOURCEURL": ("P2-R041",),
    "P2_UTCTIMING_MISSING_DYNAMIC": ("P2-R026",),
    "P2_UTCTIMING_SCHEME_INVALID": ("P2-R137", "P2-R159", "P2-R165"),
    "P2_UTCTIMING_MISSING_STATIC_AST": ("P2-R214",),
    "P2_DYNAMIC_PUBLISHTIME_MISSING": (),
    "P2_DYNAMIC_TIMESHIFT_DELAY_CONFLICT": (),  # rule stated in Part 4 (P4-R182, Timing Model statement 53)
    "P2_PERIOD_CONNECTIVITY_CONFLICT": ("P2-R068",),
    "P2_CONNECTIVITY_PERIOD_UNKNOWN": (),  # signalling defined by ISO/IEC 23009-1, described in Part 2
    "P2_CONNECTIVITY_AS_ID_MISSING": ("P2-R147",),
    "P2_CONNECTIVITY_REPRESENTATIONS_DIFFER": ("P2-R147",),
    "P2_CONNECTIVITY_ADDRESSING_DIFFERS": ("P2-R140",),
    "P2_FORBIDDEN_PRESENTATION_DURATION": ("P2-R131",),
    "P2_FORBIDDEN_AVAILABILITY_TIME_COMPLETE": ("P2-R172", "P2-R173"),  # code kept; rule changed (editor direction D)
    "P2_AVAILABILITY_TIME_COMPLETE_TRUE": ("P2-R174",),
    "P2_AVAILABILITY_WINDOW_DIFFERS": ("P2-R169",),
    "P2_AVAILABILITY_REPRESENTATION_LEVEL": ("P2-R206",),
    # Code kept, rule changed (ED-12 supplement D5): an INFO observation that several offsets add; it checks no
    # requirement (P2-R171, one offset per path, is retired).
    "P2_AVAILABILITY_TIME_OFFSET_MULTIPLE": (),
    "P2_AVAILABILITY_TIME_OFFSET_READING": ("P2-R217",),
    "P2_PRFT_LEVEL": ("P2-R175",),
    "P2_PRFT_MAPPING_DIFFERS": ("P2-R175", "P2-R176"),
    "P2_PRFT_TYPE_DUPLICATE": ("P2-R177",),
    "P2_PRFT_ID_DUPLICATE": ("P2-R178",),
    "P2_PRFT_WALLCLOCK_FORMAT": ("P2-R179",),
    "P2_PRFT_PRESENTATION_TIME_NOT_PTO": ("P2-R181",),
    "P2_STANDALONE_TEXT_PTO_PRESENT": ("P2-R130",),
    "P2_XSDURATION_YEAR_MONTH": ("P2-R136",),
}

# ECMAScript safe integer limit (2^53 - 1)
JS_MAX_SAFE_INT = 9007199254740991

# Permitted UTCTiming schemes (Part 2 clock-sync; editor direction E, D-P2-02 option a)
PERMITTED_UTC_SCHEMES = {
    "urn:mpeg:dash:utc:http-xsdate:2014",
    "urn:mpeg:dash:utc:http-iso:2014",
    "urn:mpeg:dash:utc:http-head:2014",
    "urn:mpeg:dash:utc:direct:2014",
}

LOW_LATENCY_UTC_SCHEMES = {"urn:mpeg:dash:utc:http-ntp:2014"}  # low-latency services only (r8)
LOW_LATENCY_PROFILE = "http://www.dashif.org/guidelines/low-latency-live-v5"  # Part 4 #ll-so-general

PERIOD_CONNECTIVITY_SCHEME = "urn:mpeg:dash:period-connectivity:2015"
PERIOD_CONTINUITY_SCHEME = "urn:mpeg:dash:period-continuity:2015"

DURATION = re.compile(r"^-?P(?=\d|T\d)(?:(\d+)Y)?(?:(\d+)M)?(?:(\d+)D)?(?:T(?=\d)(?:(\d+)H)?(?:(\d+)M)?(?:([\d.]+)S)?)?$")
# Attributes of type xs:duration on MPD and Period (ISO/IEC 23009-1 schema)
DURATION_ATTRIBUTES = {"mediaPresentationDuration", "minimumUpdatePeriod", "minBufferTime", "timeShiftBufferDepth",
                       "suggestedPresentationDelay", "maxSegmentDuration", "maxSubsegmentDuration", "start", "duration"}
TEMPLATE_VARIABLE = re.compile(r"\$(Time|Number)(%0\d+[diuxX])?\$")
TIME_VARIABLE = re.compile(r"\$Time(%0\d+[diuxX])?\$")
NUMBER_VARIABLE = re.compile(r"\$Number(%0\d+[diuxX])?\$")
GAP_FREE_IDENTIFIER = "http://dashif.org/guidelines/gap-free-v5"
MP2T_PROFILES = {"urn:mpeg:dash:profile:mp2t-main:2011", "urn:mpeg:dash:profile:mp2t-simple:2011"}  # profile-other-iso
# xs:dateTime with a time zone indicator (Z or +hh:mm / -hh:mm)
DATETIME_WITH_ZONE = re.compile(r"^-?\d{4,}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$")
AVAILABILITY_ATTRIBUTES = ("availabilityTimeOffset", "availabilityTimeComplete")
# Working tolerance for comparing ProducerReferenceTime mappings (seconds). Part 2 compares within the
# duration of one sample, which the MPD alone does not give; 2 ms is the working value of D-T-03, shared
# with the Part 4 validator. Differences above it are warnings until the tolerance is agreed (D-T-01).
PRFT_TOLERANCE = 0.002
DYNAMIC_ONLY = ("timeShiftBufferDepth", "suggestedPresentationDelay")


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


def validate_positive_int(value: str | None) -> bool:
    try:
        return value is not None and int(value) > 0
    except ValueError:
        return False


def as_int(value: str | None) -> int | None:
    try:
        return int(value) if value is not None else None
    except ValueError:
        return None


def parse_duration_seconds(value: str | None) -> float | None:
    """Parse xs:duration to signed seconds (ignores Y/M, which Part 2 forbids)."""
    m = DURATION.match(value or "")
    if not value or not m:
        return None
    days, hours, minutes = (int(m.group(i) or 0) for i in (3, 4, 5))
    secs = days * 86400 + hours * 3600 + minutes * 60 + float(m.group(6) or 0)
    return -secs if value.startswith("-") else secs


def has_year_or_month(duration: str | None) -> bool:
    m = DURATION.match(duration or "")
    return bool(m and (m.group(1) or m.group(2)))


class Chain:
    """Segment information that applies to a Representation (Period, Adaptation Set, Representation)."""

    def __init__(self, period: ET.Element, adaptation_set: ET.Element, representation: ET.Element):
        self.levels = [period, adaptation_set, representation]

    def first(self, name: str) -> list[ET.Element]:
        return [e for level in self.levels for e in children(level, name)]

    def attr(self, element_name: str, attribute: str) -> str | None:
        value = None
        for e in self.first(element_name):
            value = e.get(attribute, value)
        return value

    def mode(self) -> str:
        if self.first("SegmentList"):
            return "list"
        templates = self.first("SegmentTemplate")
        if templates:
            if any(children(t, "SegmentTimeline") for t in templates):
                return "explicit"
            return "simple"
        if self.first("SegmentBase"):
            return "indexed"
        return "none"


def is_standalone_text(chain: "Chain", adaptation_set: ET.Element, rep: ET.Element) -> bool:
    """A text Representation without SegmentTemplate, SegmentList or index: a single stand-alone text file."""
    mime = (adaptation_set.get("mimeType", "") + " " + rep.get("mimeType", "")).lower()
    return (any(k in mime for k in ("ttml", "vtt")) and not chain.first("SegmentTemplate")
            and not chain.first("SegmentList") and chain.attr("SegmentBase", "indexRange") is None)


THUMBNAIL_TILE_SCHEME = "http://dashif.org/guidelines/thumbnail_tile"


def is_thumbnail_tile(adaptation_set: ET.Element, rep: ET.Element) -> bool:
    """A Representation of a Thumbnail Tile Adaptation Set (Part 11 #terms: @contentType image and the
    thumbnail_tile EssentialProperty). Its Segments are image files, not CMAF Segments (Part 2
    #cmaf-exceptions item 4), it has no Initialization Segment (Part 11 P11-R023), and @timescale
    and @codecs may be absent (Part 2 #cmaf-exceptions item 4, IOP v4.3 6.2.6)."""
    if adaptation_set.get("contentType") != "image":
        return False
    return any(d.get("schemeIdUri") == THUMBNAIL_TILE_SCHEME
               for e in (adaptation_set, rep) for d in children(e, "EssentialProperty"))


def representations(root: ET.Element):
    for p_idx, period in enumerate(children(root, "Period"), 1):
        for as_idx, adaptation_set in enumerate(children(period, "AdaptationSet"), 1):
            for r_idx, rep in enumerate(children(adaptation_set, "Representation"), 1):
                label = f"Period[{p_idx}]/AdaptationSet[{as_idx}]/Representation[@id='{rep.get('id', r_idx)}']"
                yield period, adaptation_set, rep, Chain(period, adaptation_set, rep), label


SEGMENT_INFO = ("BaseURL", "SegmentBase", "SegmentTemplate", "SegmentList")


def applying_elements(root: ET.Element, period: ET.Element, adaptation_set: ET.Element, rep: ET.Element) -> list[ET.Element]:
    """BaseURL and segment information elements that apply to a Representation, outermost first."""
    found = children(root, "BaseURL")
    for level in (period, adaptation_set, rep):
        found += [e for name in SEGMENT_INFO for e in children(level, name)]
    return found


def low_latency_service(root: ET.Element) -> bool:
    """A low-latency service as defined in Part 2 #low-latency-service (the same test as the Part 4 validator):
    MPD@profiles has the Part 4 low-latency identifier, or a ServiceDescription of the MPD or of a Period has
    a Latency element with @target."""
    if LOW_LATENCY_PROFILE in re.split(r"[,\s]+", root.get("profiles") or ""):
        return True
    return any(latency.get("target") is not None
               for level in [root, *children(root, "Period")]
               for sd in children(level, "ServiceDescription")
               for latency in children(sd, "Latency"))


def check_availability(root: ET.Element, is_dynamic: bool, add) -> None:
    """Part 2 segment availability rules (editor direction D; ED-12 supplement D5, 2026-12-26)."""
    reported: set[tuple[int, str]] = set()

    def once(elem: ET.Element, key: str) -> bool:
        if (id(elem), key) in reported:
            return False
        reported.add((id(elem), key))
        return True

    for period, adaptation_set, rep, _chain, label in representations(root):
        elements = applying_elements(root, period, adaptation_set, rep)
        rep_level = [e for name in SEGMENT_INFO for e in children(rep, name)]
        for elem in elements:
            present = [a for a in AVAILABILITY_ATTRIBUTES if elem.get(a) is not None]
            if not present:
                continue
            if not is_dynamic and once(elem, "static"):
                add("WARNING", "P2_STATIC_AVAILABILITY_ATTRIBUTE",
                    f"{label}: {local_name(elem.tag)}@{present[0]} should not be present in a static MPD.")
            if any(elem is r for r in rep_level) and once(elem, "rep"):
                add("WARNING", "P2_AVAILABILITY_REPRESENTATION_LEVEL",
                    f"{label}: {local_name(elem.tag)}@{present[0]} should be given on the Adaptation Set level or above, "
                    "not on a Representation-level element.")
            if elem.get("availabilityTimeComplete") is not None and elem.get("availabilityTimeOffset") is None \
                    and once(elem, "atc"):
                add("ERROR", "P2_FORBIDDEN_AVAILABILITY_TIME_COMPLETE",
                    f"{label}: {local_name(elem.tag)}@availabilityTimeComplete='{elem.get('availabilityTimeComplete')}' "
                    "is given on an element without @availabilityTimeOffset.")
            elif (elem.get("availabilityTimeComplete") or "").strip() in ("true", "1") and once(elem, "atc-true"):
                add("WARNING", "P2_AVAILABILITY_TIME_COMPLETE_TRUE",
                    f"{label}: {local_name(elem.tag)}@availabilityTimeComplete='true' is the default and should not be "
                    "signalled.")
        paths = ao.delivery_paths(root, period, adaptation_set, rep)
        # ED-12 supplement D5: several applicable offsets are additive; an informative observation, no finding.
        # Contributions are the non-zero values given (working reading); every path with several is listed.
        if is_dynamic:
            several = [p for p in paths if len(p.contributions) > 1]
            if several:
                shown = "; ".join(" + ".join(f"{local_name(e.tag)} {ao.fmt(v)}" for e, v in p.contributions) +
                                  f" = {ao.fmt(p.offset)} s" for p in several)
                add("INFO", "P2_AVAILABILITY_TIME_OFFSET_MULTIPLE",
                    f"{label}: several non-zero @availabilityTimeOffset values are given on {len(several)} of "
                    f"{len(paths)} delivery path(s); the effective offset of a path is their sum ({shown}).")
        # P2-R173: false only with an effective offset greater than 0 and finite, on every path where it applies.
        def bad(value: float) -> bool:
            return not (0 < value < float("inf"))
        failing = [p for p in paths if p.complete is False and bad(p.offset)]
        settled = [p for p in failing if all(c is False and bad(v) for v, c in p.candidate_values())]
        if failing:
            if settled:
                if once(rep, "atc-false"):
                    add("ERROR", "P2_FORBIDDEN_AVAILABILITY_TIME_COMPLETE",
                        f"{label}: @availabilityTimeComplete='false' requires an effective @availabilityTimeOffset "
                        f"greater than 0 and finite (effective {ao.fmt(settled[0].offset)} s).")
            elif once(rep, "atc-false-reading"):
                add("WARNING", "P2_AVAILABILITY_TIME_OFFSET_READING",
                    f"{label}: @availabilityTimeComplete='false' with an effective @availabilityTimeOffset of "
                    f"{ao.fmt(failing[0].offset)} s under the working reading of Part 2; other readings of the ISO "
                    f"combination and completeness rules give "
                    f"{', '.join(f'{ao.fmt(v)} s/{str(c).lower()}' for v, c in sorted(failing[0].candidate_values(), key=repr))} "
                    "(ISO verification pending, V-56 to V-58).")


def effective_availability(root: ET.Element, period: ET.Element, adaptation_set: ET.Element,
                           rep: ET.Element) -> list[ao.DeliveryPath]:
    """Delivery paths of a Representation with their effective @availabilityTimeOffset and
    @availabilityTimeComplete (shared computation, tools/validation/availability_offset.py)."""
    return ao.delivery_paths(root, period, adaptation_set, rep)


def check_availability_window(root: ET.Element, add) -> None:
    """P2-R169: for each delivery path, the same effective availability values for every Representation."""
    for p_idx, period in enumerate(children(root, "Period"), 1):
        for as_idx, adaptation_set in enumerate(children(period, "AdaptationSet"), 1):
            groups = [effective_availability(root, period, adaptation_set, r)
                      for r in children(adaptation_set, "Representation")]
            working, settled = ao.differs(groups)
            if not working:
                continue
            shown = "; ".join(
                f"Representation {r.get('id', i)}: " + ", ".join(
                    f"path {'/'.join((b.text or '').strip() for b in p.key) or '(no BaseURL)'} "
                    f"{ao.fmt(p.offset)} s/{str(p.complete).lower()}" for p in g)
                for i, (r, g) in enumerate(zip(children(adaptation_set, "Representation"), groups), 1))
            label = f"Period[{p_idx}]/AdaptationSet[{as_idx}]"
            if settled:
                add("ERROR", "P2_AVAILABILITY_WINDOW_DIFFERS",
                    f"{label}: @availabilityTimeOffset and @availabilityTimeComplete shall have, for each delivery path, "
                    f"the same effective values for every Representation (found {shown}).")
            else:
                add("WARNING", "P2_AVAILABILITY_TIME_OFFSET_READING",
                    f"{label}: the effective availability values differ between Representations under the working "
                    f"reading of Part 2 (found {shown}), but not under every reading of the ISO combination and "
                    "completeness rules (ISO verification pending, V-56 to V-58).")


def prft_offset(prft: ET.Element, timescale: int | None) -> float | None:
    """O_mpd = W - P / TS in seconds, or None if it cannot be computed."""
    wall = (prft.get("wallClockTime") or "").strip()
    if not DATETIME_WITH_ZONE.match(wall) or not timescale:
        return None
    try:
        w = datetime.fromisoformat(wall.replace("Z", "+00:00")).timestamp()
        return w - int(prft.get("presentationTime", "0")) / timescale
    except ValueError:
        return None


def check_prft(root: ET.Element, add) -> None:
    """Part 2 ProducerReferenceTime rules (editor direction E; D-T-01 to D-T-07)."""
    ids: dict[str, int] = {}
    permitted = PERMITTED_UTC_SCHEMES | (LOW_LATENCY_UTC_SCHEMES if low_latency_service(root) else set())
    for prft in descendants(root, "ProducerReferenceTime"):
        if prft.get("id") is not None:
            ids[prft.get("id")] = ids.get(prft.get("id"), 0) + 1
        wall = prft.get("wallClockTime")
        if wall is not None and not DATETIME_WITH_ZONE.match(wall.strip()):
            add("ERROR", "P2_PRFT_WALLCLOCK_FORMAT",
                f"ProducerReferenceTime[@id='{prft.get('id')}']@wallClockTime='{wall}' is not an xs:dateTime with a time zone.")
        for utc in children(prft, "UTCTiming"):
            if utc.get("schemeIdUri", "") not in permitted:
                add("ERROR", "P2_UTCTIMING_SCHEME_INVALID",
                    f"ProducerReferenceTime[@id='{prft.get('id')}']/UTCTiming@schemeIdUri='{utc.get('schemeIdUri', '')}' "
                    "is not permitted.")
    for rid, count in ids.items():
        if count > 1:
            add("ERROR", "P2_PRFT_ID_DUPLICATE", f"ProducerReferenceTime@id='{rid}' is used {count} times in the MPD.")
    for p_idx, period in enumerate(children(root, "Period"), 1):
        for as_idx, adaptation_set in enumerate(children(period, "AdaptationSet"), 1):
            label = f"Period[{p_idx}]/AdaptationSet[{as_idx}]"
            reps = children(adaptation_set, "Representation")
            for owner in [adaptation_set, *reps]:
                types = [p.get("type", "encoder") for p in children(owner, "ProducerReferenceTime")]
                for t in sorted({t for t in types if types.count(t) > 1}):
                    add("ERROR", "P2_PRFT_TYPE_DUPLICATE",
                        f"{label}: more than one ProducerReferenceTime with @type='{t}' in one {local_name(owner.tag)}.")
            as_prft = {p.get("type", "encoder"): p for p in children(adaptation_set, "ProducerReferenceTime")}
            rep_types: set[str] = set()
            for r in reps:
                rep_types |= {p.get("type", "encoder") for p in children(r, "ProducerReferenceTime")}
            for t in sorted(rep_types):
                carrying = [r for r in reps
                            if any(p.get("type", "encoder") == t for p in children(r, "ProducerReferenceTime"))]
                if t not in as_prft and len(carrying) != len(reps):
                    add("ERROR", "P2_PRFT_LEVEL",
                        f"{label}: ProducerReferenceTime @type='{t}' is signalled on {len(carrying)} of {len(reps)} "
                        "Representations; signal it on the Adaptation Set or on every Representation.")
            for t in sorted(rep_types | set(as_prft)):
                offsets = []
                for r in reps:
                    chain = Chain(period, adaptation_set, r)
                    ts = as_int(chain.attr("SegmentTemplate", "timescale") or chain.attr("SegmentBase", "timescale"))
                    pto = as_int(chain.attr("SegmentTemplate", "presentationTimeOffset")
                                 or chain.attr("SegmentBase", "presentationTimeOffset")) or 0
                    own = [p for p in children(r, "ProducerReferenceTime") if p.get("type", "encoder") == t]
                    for p in ([as_prft[t]] if t in as_prft else []) + own:
                        o = prft_offset(p, ts)
                        if o is not None:
                            offsets.append(o)
                        if p.get("presentationTime") is not None and as_int(p.get("presentationTime")) != pto:
                            add("WARNING", "P2_PRFT_PRESENTATION_TIME_NOT_PTO",
                                f"{label}/Representation[@id='{r.get('id')}']: ProducerReferenceTime@presentationTime="
                                f"{p.get('presentationTime')} differs from @presentationTimeOffset ({pto}).")
                if offsets and max(offsets) - min(offsets) > PRFT_TOLERANCE:
                    add("WARNING", "P2_PRFT_MAPPING_DIFFERS",
                        f"{label}: ProducerReferenceTime @type='{t}' mappings differ by "
                        f"{(max(offsets) - min(offsets)) * 1000:.1f} ms between Representations or levels "
                        f"(working tolerance {PRFT_TOLERANCE * 1000:g} ms; they shall describe the same mapping).")


def validate_mpd(path: Path) -> list[Finding]:  # noqa: C901
    findings: list[Finding] = []

    def add(severity: str, code: str, message: str) -> None:
        findings.append(Finding(severity, code, message))

    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        return [Finding("ERROR", "MPD_XML_PARSE_ERROR", f"XML parse error: {exc}")]
    if local_name(root.tag) != "MPD":
        return [Finding("ERROR", "MPD_ROOT_NOT_MPD", "Root element is not MPD.")]

    is_dynamic = root.get("type", "static") == "dynamic"

    # Forbidden techniques
    for elem in root.iter():
        if elem.get("presentationDuration") is not None:
            add("ERROR", "P2_FORBIDDEN_PRESENTATION_DURATION",
                f"{local_name(elem.tag)}@presentationDuration shall not be used.")
            break
    check_availability(root, is_dynamic, add)
    check_availability_window(root, add)
    check_prft(root, add)
    gap_free = GAP_FREE_IDENTIFIER in re.split(r"[,\s]+", root.get("profiles") or "")
    for _elem in descendants(root, "ContentComponent"):
        add("ERROR", "P2_CONTENT_COMPONENT_PRESENT", "ContentComponent shall not be used (no multiplexed content).")
        break

    # Later-edition addressing features (editor direction B); @pdDelta is permitted by Part 5 and not checked
    for elem in root.iter():
        name = local_name(elem.tag)
        features = []
        if name == "Pattern":
            features.append("Pattern element")
        if name in ("SegmentTemplate", "SegmentBase", "SegmentList", "S") and elem.get("k") is not None:
            features.append(f"{name}@k")
        if name == "S":
            features += [f"S@{a}" for a in ("p", "pE", "ssp") if elem.get(a) is not None]
        if name in ("SegmentSequenceProperties", "FailoverContent"):
            features.append(f"{name} element")
        if name == "SegmentTemplate":
            features += [f"SegmentTemplate@{a}" for a in ("endNumber", "endSubNumber", "tolerance")
                         if elem.get(a) is not None]
            if "$SubNumber" in (elem.get("media") or ""):
                features.append("$SubNumber$")
        for feature in features:
            add("ERROR", "P2_ADDRESSING_FEATURE_NOT_PERMITTED",
                f"{feature} is not part of the addressing modes of Part 2 and no other part permits it.")

    # xs:duration values of the MPD and its Periods
    for elem in [root, *children(root, "Period")]:
        for attr, val in elem.attrib.items():
            if attr in DURATION_ATTRIBUTES and has_year_or_month(val):
                add("ERROR", "P2_XSDURATION_YEAR_MONTH",
                    f"{local_name(elem.tag)}@{attr}='{val}' uses year or month units.")

    # Profiles (MPD@profiles is mandatory in ISO/IEC 23009-1)
    profiles = root.get("profiles")
    if not profiles:
        add("ERROR", "P2_PROFILES_MISSING", "MPD@profiles shall be present.")
    elif "dash" not in profiles.lower() and "cmaf" not in profiles.lower():
        add("WARNING", "P2_PROFILES_UNRECOGNIZED", "MPD@profiles has no recognizable DASH or CMAF profile.")
    mpd_profiles = set(re.split(r"[,\s]+", profiles or "")) - {""}
    for p_idx, period in enumerate(children(root, "Period"), 1):
        for as_idx, adaptation_set in enumerate(children(period, "AdaptationSet"), 1):
            as_profiles = set(re.split(r"[,\s]+", adaptation_set.get("profiles") or "")) - {""}
            if as_profiles - mpd_profiles:
                add("WARNING", "P2_PROFILES_NOT_SUBSET",
                    f"Period[{p_idx}]/AdaptationSet[{as_idx}]@profiles has identifiers not in MPD@profiles: "
                    f"{', '.join(sorted(as_profiles - mpd_profiles))} (experimental check of an open question).")
            parent = as_profiles if adaptation_set.get("profiles") is not None else mpd_profiles
            for rep in children(adaptation_set, "Representation"):
                rep_profiles = set(re.split(r"[,\s]+", rep.get("profiles") or "")) - {""}
                if rep_profiles - parent:
                    add("WARNING", "P2_PROFILES_NOT_SUBSET",
                        f"Period[{p_idx}]/AdaptationSet[{as_idx}]/Representation[@id='{rep.get('id')}']@profiles has "
                        f"identifiers not in the higher level: {', '.join(sorted(rep_profiles - parent))} "
                        "(experimental check of an open question).")
    for elem in [root, *descendants(root, "AdaptationSet"), *descendants(root, "Representation")]:
        for ident in sorted(MP2T_PROFILES & set(re.split(r"[,\s]+", elem.get("profiles") or ""))):
            add("ERROR", "P2_PROFILE_MP2T",
                f"{local_name(elem.tag)}@profiles contains {ident}, an MPEG-2 TS based profile excluded from IOP v5.")

    # UTCTiming schemes (children of MPD, static or dynamic)
    permitted = PERMITTED_UTC_SCHEMES | (LOW_LATENCY_UTC_SCHEMES if low_latency_service(root) else set())
    for utc in children(root, "UTCTiming"):
        scheme = utc.get("schemeIdUri", "")
        if scheme not in permitted:
            add("ERROR", "P2_UTCTIMING_SCHEME_INVALID",
                f"UTCTiming@schemeIdUri='{scheme}' is not permitted. Permitted: {sorted(permitted)}"
                + ("" if low_latency_service(root) else "; http-ntp only in low-latency services") + ".")

    # Static and dynamic services
    if is_dynamic:
        if not root.get("publishTime"):
            add("ERROR", "P2_DYNAMIC_PUBLISHTIME_MISSING", "MPD@publishTime shall be present in dynamic presentations.")
        if not children(root, "UTCTiming"):
            add("ERROR", "P2_UTCTIMING_MISSING_DYNAMIC", "Dynamic presentations shall include at least one UTCTiming element.")
        spd = parse_duration_seconds(root.get("suggestedPresentationDelay"))
        tsb = parse_duration_seconds(root.get("timeShiftBufferDepth"))
        if spd is not None and tsb is not None and spd >= tsb:
            add("ERROR", "P2_DYNAMIC_TIMESHIFT_DELAY_CONFLICT",
                f"MPD@suggestedPresentationDelay ({spd}s) >= MPD@timeShiftBufferDepth ({tsb}s): the effective time shift "
                "buffer would be empty (Part 4 #presentation-delay).")
    else:
        if root.get("availabilityStartTime") is not None and not children(root, "UTCTiming"):
            add("WARNING", "P2_UTCTIMING_MISSING_STATIC_AST",
                "A static MPD with MPD@availabilityStartTime should contain at least one UTCTiming element.")
        if root.get("minimumUpdatePeriod") is not None:
            add("ERROR", "P2_STATIC_MUP_PRESENT", "MPD@minimumUpdatePeriod shall not be present in a static MPD.")
        for attr in DYNAMIC_ONLY:
            if root.get(attr) is not None:
                add("WARNING", "P2_STATIC_DYNAMIC_ATTRIBUTE", f"MPD@{attr} should not be present in a static MPD.")

    # Periods
    periods = children(root, "Period")
    if not periods:
        add("ERROR", "P2_PERIOD_MISSING", "At least one Period shall be present.")
        return findings
    for p_idx, period in enumerate(periods, 1):
        secs = parse_duration_seconds(period.get("duration"))
        if secs == 0:
            add("ERROR", "P2_PERIOD_ZERO_DURATION", f"Period[{p_idx}]@duration is zero.")
    first_start = parse_duration_seconds(periods[0].get("start"))
    if is_dynamic and first_start is not None and first_start < 0:
        add("ERROR", "P2_DYNAMIC_FIRST_PERIOD_START",
            "In a dynamic presentation, the first Period shall start at or after the zero point of the MPD timeline.")
    starts: list[float | None] = []
    for period in periods:
        start = parse_duration_seconds(period.get("start")) if period.get("start") else None
        if start is None and starts and starts[-1] is not None:
            prev = parse_duration_seconds(periods[len(starts) - 1].get("duration"))
            start = starts[-1] + prev if prev is not None else None
        if start is None and not starts:
            start = 0.0 if not is_dynamic else None
        starts.append(start)
    mpd_duration = parse_duration_seconds(root.get("mediaPresentationDuration"))
    period_duration: dict[int, float] = {}
    for i, period in enumerate(periods):
        dur = parse_duration_seconds(period.get("duration"))
        if dur is None and starts[i] is not None:
            nxt = starts[i + 1] if i + 1 < len(periods) else mpd_duration
            dur = nxt - starts[i] if nxt is not None else None
        if dur is not None:
            period_duration[id(period)] = dur
    for i in range(len(periods) - 1):
        if starts[i] is None or starts[i + 1] is None:
            continue
        if starts[i + 1] == starts[i] and periods[i].get("duration") is None:
            add("ERROR", "P2_PERIOD_ZERO_DURATION", f"Period[{i + 1}] has an implicit duration of zero.")
        dur = parse_duration_seconds(periods[i].get("duration"))
        if starts[i + 1] < starts[i] or (dur is not None and starts[i] + dur > starts[i + 1] + 0.001):
            add("ERROR", "P2_PERIOD_OVERLAP", f"Period[{i + 1}] overlaps Period[{i + 2}].")
        elif dur is not None and periods[i + 1].get("start") and starts[i] + dur < starts[i + 1] - 0.001:
            add("WARNING", "P2_PERIOD_GAP",
                f"Period[{i + 1}] ends at {starts[i] + dur:g}s, before Period[{i + 2}]@start ({starts[i + 1]:g}s): "
                "an early terminated Period.")
            if gap_free:
                add("ERROR", "P2_GAP_FREE_VIOLATION",
                    f"Period[{i + 1}] is an early terminated Period in an MPD that declares the gap-free constraint set.")
    last_derived = periods[-1].get("duration") is None and id(periods[-1]) in period_duration
    if last_derived and period_duration[id(periods[-1])] <= 0:
        derived = period_duration[id(periods[-1])]
        if abs(derived) <= 0.001:
            add("ERROR", "P2_PERIOD_ZERO_DURATION",
                f"Period[{len(periods)}] has a duration of zero (MPD@mediaPresentationDuration equals its start).")
        else:
            add("ERROR", "P2_MPD_DURATION_MISMATCH",
                f"MPD@mediaPresentationDuration ({mpd_duration:g}s) is before the start of the last Period "
                f"({starts[-1]:g}s).")
    elif mpd_duration is not None and starts[-1] is not None and id(periods[-1]) in period_duration:
        end = starts[-1] + period_duration[id(periods[-1])]
        if abs(end - mpd_duration) > 0.001:
            add("ERROR", "P2_MPD_DURATION_MISMATCH",
                f"MPD@mediaPresentationDuration ({mpd_duration}s) does not match the end of the last Period ({end}s).")
    if not is_dynamic:
        first_secs = parse_duration_seconds(periods[0].get("start", "PT0S"))
        if first_secs not in (None, 0):
            add("ERROR", "P2_STATIC_FIRST_PERIOD_START", "In a static presentation, the first Period shall start at 0.")
        if not periods[-1].get("duration") and root.get("mediaPresentationDuration") is None:
            add("ERROR", "P2_STATIC_LAST_PERIOD_DURATION",
                "In a static presentation, the duration of the last Period shall be signalled by Period@duration or "
                "MPD@mediaPresentationDuration.")

    # Adaptation Sets and Representations
    if not descendants(root, "AdaptationSet"):
        add("ERROR", "P2_ADAPTATION_SET_MISSING", "At least one AdaptationSet shall be present.")
    for as_index, adaptation_set in enumerate(descendants(root, "AdaptationSet"), 1):
        label = f"AdaptationSet[{as_index}]"
        reps = children(adaptation_set, "Representation")
        if not adaptation_set.get("mimeType") and not (reps and all(r.get("mimeType") for r in reps)):
            add("ERROR", "P2_AS_TYPE_MISSING",
                f"{label}: @mimeType shall be present on the Adaptation Set or on every Representation "
                "(ISO/IEC 23009-1; @contentType does not replace it).")
        if not reps:
            add("ERROR", "P2_REPRESENTATION_MISSING", f"{label} shall contain at least one Representation.")
        period = next(p for p in children(root, "Period") if adaptation_set in list(p))
        for rep in reps:
            rep_label = f"{label}/Representation[@id='{rep.get('id', '?')}']"
            text = is_standalone_text(Chain(period, adaptation_set, rep), adaptation_set, rep)
            thumbnail = is_thumbnail_tile(adaptation_set, rep)  # @codecs may be absent (P2 #cmaf-exceptions item 4)
            if not rep.get("codecs") and not adaptation_set.get("codecs") and not text and not thumbnail:
                add("ERROR", "P2_CODECS_MISSING", f"{rep_label} shall provide codec signalling.")
            if not validate_positive_int(rep.get("bandwidth")):
                add("ERROR", "P2_BANDWIDTH_INVALID", f"{rep_label}@bandwidth shall be a positive integer.")
            if text and Chain(period, adaptation_set, rep).attr("SegmentBase", "presentationTimeOffset") is not None:
                add("ERROR", "P2_STANDALONE_TEXT_PTO_PRESENT",
                    f"{rep_label}: @presentationTimeOffset shall not be present on stand-alone text Representations.")

    # Segment addressing, per Representation
    modes: dict[tuple[int, str], set[str]] = {}
    max_segment = parse_duration_seconds(root.get("maxSegmentDuration"))
    for period, adaptation_set, rep, chain, label in representations(root):
        mode = chain.mode()
        if chain.first("SegmentTemplate") and chain.first("SegmentBase"):
            add("ERROR", "P2_SEGMENT_INFO_MIXED",
                f"{label}: SegmentTemplate and SegmentBase both apply; use one kind of segment information.")
        if len([tl for t in chain.first("SegmentTemplate") for tl in children(t, "SegmentTimeline")]) > 1:
            add("ERROR", "P2_SEGMENT_TIMELINE_MULTIPLE", f"{label}: more than one SegmentTimeline applies.")
        modes.setdefault((id(adaptation_set), adaptation_set.get("id", "?")), set()).add(mode)
        standalone_text = is_standalone_text(chain, adaptation_set, rep)
        if standalone_text:
            continue
        if mode == "none":
            add("WARNING", "P2_SEGMENT_ADDRESSING_MISSING", f"{label}: no SegmentTemplate or SegmentBase applies.")
            continue
        if mode == "list":
            add("ERROR", "P2_ADDRESSING_MODE_UNDEFINED", f"{label}: SegmentList addressing is not defined in Part 2.")
            continue
        element = "SegmentBase" if mode == "indexed" else "SegmentTemplate"
        timescale = chain.attr(element, "timescale")
        if timescale is None and is_thumbnail_tile(adaptation_set, rep):
            pass  # Segment duration in seconds (P2 #cmaf-exceptions item 4, IOP v4.3 6.2.6)
        elif timescale is None:
            add("ERROR", "P2_TIMESCALE_MISSING", f"{label}: {element}@timescale shall be present.")
        elif not validate_positive_int(timescale):
            add("ERROR", "P2_SEGMENT_TIMESCALE_INVALID", f"{label}: {element}@timescale shall be a positive integer.")
        elif int(timescale) > JS_MAX_SAFE_INT:
            add("ERROR", "P2_TIMESCALE_EXCEEDS_JS_MAX", f"{label}: @timescale exceeds 2^53 - 1.")
        pto = as_int(chain.attr(element, "presentationTimeOffset"))
        if pto is not None and pto > JS_MAX_SAFE_INT:
            add("ERROR", "P2_TIME_VALUE_EXCEEDS_JS_MAX", f"{label}: @presentationTimeOffset exceeds 2^53 - 1.")

        if mode == "indexed":
            if not children(rep, "BaseURL"):
                add("ERROR", "P2_INDEXED_BASEURL_MISSING", f"{label}: a Representation/BaseURL shall point to the CMAF track file.")
            if chain.attr("SegmentBase", "indexRange") is None:
                add("ERROR", "P2_INDEXED_INDEXRANGE_MISSING", f"{label}: SegmentBase@indexRange shall be present.")
            inits = [i for base in chain.first("SegmentBase") for i in children(base, "Initialization")]
            if not inits or inits[-1].get("range") is None:
                add("ERROR", "P2_INDEXED_INIT_RANGE_MISSING",
                    f"{label}: SegmentBase/Initialization@range shall identify the byte range of the Initialization Segment.")
            for base in chain.first("SegmentBase"):
                for init in children(base, "Initialization"):
                    if init.get("sourceURL") is not None:
                        add("ERROR", "P2_INDEXED_INIT_SOURCEURL", f"{label}: Initialization@sourceURL shall not be used.")
            continue

        media = chain.attr("SegmentTemplate", "media")
        if not media:
            add("ERROR", "P2_SEGMENT_MEDIA_MISSING", f"{label}: SegmentTemplate@media shall be present.")
        elif TIME_VARIABLE.search(media) and NUMBER_VARIABLE.search(media):
            add("WARNING", "P2_TEMPLATE_NUMBER_AND_TIME",
                f"{label}: SegmentTemplate@media should not contain both $Time$ and $Number$ "
                "(experimental check of an open question).")
        elif not TEMPLATE_VARIABLE.search(media):
            add("ERROR", "P2_SEGMENT_TEMPLATE_VARIABLE_MISSING", f"{label}: SegmentTemplate@media shall contain $Time$ or $Number$.")
        initialization = chain.attr("SegmentTemplate", "initialization")
        if not initialization and is_thumbnail_tile(adaptation_set, rep):
            pass  # image Segments without an Initialization Segment (P2 #cmaf-exceptions item 4; P11-R023)
        elif not initialization:
            add("ERROR", "P2_SEGMENT_INIT_MISSING", f"{label}: SegmentTemplate@initialization shall be present.")
        elif TEMPLATE_VARIABLE.search(initialization):
            add("ERROR", "P2_INIT_TEMPLATE_VARIABLE",
                f"{label}: SegmentTemplate@initialization shall not contain $Time$ or $Number$.")
        start_number = chain.attr("SegmentTemplate", "startNumber")
        if start_number is not None and (as_int(start_number) is None or as_int(start_number) < 0):
            add("ERROR", "P2_SEGMENT_START_NUMBER_INVALID", f"{label}: SegmentTemplate@startNumber shall be a non-negative integer.")
        scale = as_int(timescale) if validate_positive_int(timescale) else None
        if mode == "simple":
            duration = chain.attr("SegmentTemplate", "duration")
            if not validate_positive_int(duration):
                add("ERROR", "P2_SEGMENT_DURATION_INVALID", f"{label}: SegmentTemplate@duration shall be a positive integer.")
            elif scale and max_segment is not None and int(duration) / scale > max_segment + 1e-9:
                add("ERROR", "P2_SEGMENT_DURATION_EXCEEDS_MAX",
                    f"{label}: SegmentTemplate@duration ({int(duration) / scale:g}s) exceeds MPD@maxSegmentDuration "
                    f"({max_segment:g}s).")
            ept = as_int(chain.attr("SegmentTemplate", "eptDelta"))
            if ept is not None and validate_positive_int(duration) and (
                    ept > 0 or ept <= -int(duration) or (pto or 0) + ept < 0):
                add("ERROR", "P2_EPTDELTA_OUT_OF_RANGE",
                    f"{label}: SegmentTemplate@eptDelta={ept} shall be greater than -@duration ({-int(duration)}) and "
                    f"not greater than 0, and @presentationTimeOffset + @eptDelta ({(pto or 0) + ept}) shall not be "
                    "negative.")
            if media and TIME_VARIABLE.search(media) and not NUMBER_VARIABLE.search(media):
                add("WARNING", "P2_SIMPLE_TIME_ADDRESSING",
                    f"{label}: simple addressing should use $Number$ rather than $Time$.")
            continue
        if chain.attr("SegmentTemplate", "duration") is not None:
            add("WARNING", "P2_TIMELINE_WITH_DURATION",
                f"{label}: SegmentTemplate@duration should not be present together with SegmentTimeline "
                "(experimental check; ISO verification pending, V-08).")
        if chain.attr("SegmentTemplate", "eptDelta") is not None:
            add("ERROR", "P2_EPTDELTA_WITH_TIMELINE", f"{label}: SegmentTemplate@eptDelta shall not be present with SegmentTimeline.")
        timeline = [tl for t in chain.first("SegmentTemplate") for tl in children(t, "SegmentTimeline")][-1]
        s_elements = children(timeline, "S")
        if not s_elements:
            add("ERROR", "P2_TIMELINE_EMPTY", f"{label}: SegmentTimeline shall contain at least one S element.")
        t = 0
        first_t = as_int(s_elements[0].get("t", "0")) if s_elements else None
        open_ended = False
        for i, s in enumerate(s_elements):
            if s.get("n") is not None:
                add("ERROR", "P2_S_N_PRESENT", f"{label}: S@n shall not be used.")
            r = as_int(s.get("r", "0")) or 0
            open_ended = r < 0
            if r < 0 and i != len(s_elements) - 1:
                add("ERROR", "P2_S_R_NEGATIVE_NOT_LAST", f"{label}: only the last S element may have a negative @r.")
            if s.get("t") is not None and i > 0:
                st = as_int(s.get("t")) or 0
                if st > t:
                    add("WARNING", "P2_TIMELINE_GAP", f"{label}: signalled gap before S[{i + 1}] (S@t={st}, previous end {t}).")
                    if gap_free:
                        add("ERROR", "P2_GAP_FREE_VIOLATION",
                            f"{label}: gap before S[{i + 1}] in an MPD that declares the gap-free constraint set.")
                elif st < t:
                    add("ERROR", "P2_TIMELINE_OVERLAP", f"{label}: S[{i + 1}] overlaps the previous Media Segment (S@t={st}, previous end {t}).")
            t = as_int(s.get("t")) if s.get("t") is not None else t
            d = as_int(s.get("d")) or 0
            if scale and max_segment is not None and d / scale > max_segment + 1e-9:
                add("ERROR", "P2_SEGMENT_DURATION_EXCEEDS_MAX",
                    f"{label}: S[{i + 1}]@d ({d / scale:g}s) exceeds MPD@maxSegmentDuration ({max_segment:g}s).")
            if (not is_dynamic and scale and id(period) in period_duration and r < 0 and d
                    and ((t or 0) - (pto or 0)) / scale >= period_duration[id(period)]):
                add("ERROR", "P2_UNNECESSARY_SEGMENT_REFERENCE",
                    f"{label}: S[{i + 1}] with a negative @r starts at or after the Period end and references only "
                    "Media Segments outside the Period.")
            if (not is_dynamic and scale and id(period) in period_duration and r >= 0):
                first_start = ((t or 0) - (pto or 0)) / scale  # Media Segments of one S are consecutive
                last_start = first_start + r * d / scale
                if d and (first_start + d / scale <= 0 or last_start >= period_duration[id(period)]):
                    add("ERROR", "P2_UNNECESSARY_SEGMENT_REFERENCE",
                        f"{label}: S[{i + 1}] references a Media Segment entirely outside the Period.")
            t = (t or 0) + d * (max(r, 0) + 1)
            if t > JS_MAX_SAFE_INT:
                add("ERROR", "P2_TIME_VALUE_EXCEEDS_JS_MAX", f"{label}: SegmentTimeline time values exceed 2^53 - 1.")
                break
        if not is_dynamic and scale and s_elements and id(period) in period_duration:
            offset = pto or 0
            begin = ((first_t or 0) - offset) / scale
            end = (t - offset) / scale
            if begin > 1 / scale or (not open_ended and end < period_duration[id(period)] - 1 / scale):
                covered = f"{begin:g}s to the Period end" if open_ended else f"{begin:g}s to {end:g}s"
                add("WARNING", "P2_TIMELINE_PERIOD_NOT_COVERED",
                    f"{label}: the SegmentTimeline covers {covered} of a Period of {period_duration[id(period)]:g}s "
                    "(a gap signalled at the Period start or end).")
                if gap_free:
                    add("ERROR", "P2_GAP_FREE_VIOLATION",
                        f"{label}: the Period is not covered in an MPD that declares the gap-free constraint set.")

    for (_, as_id), used in modes.items():
        used.discard("none")
        if len(used) > 1:
            add("ERROR", "P2_ADDRESSING_MODE_MIXED",
                f"AdaptationSet[@id='{as_id}']: Representations use different addressing modes ({', '.join(sorted(used))}).")

    # Period connectivity and continuity
    earlier: dict[str, ET.Element] = {}
    for p_idx, period in enumerate(periods, 1):
        for adaptation_set in children(period, "AdaptationSet"):
            as_label = f"Period[{p_idx}]/AdaptationSet[@id='{adaptation_set.get('id', '?')}']"
            props = {sp.get("schemeIdUri", ""): sp for sp in children(adaptation_set, "SupplementalProperty")}
            if PERIOD_CONNECTIVITY_SCHEME in props and PERIOD_CONTINUITY_SCHEME in props:
                add("ERROR", "P2_PERIOD_CONNECTIVITY_CONFLICT",
                    f"{as_label}: period connectivity and period continuity shall not both be signalled.")
            for scheme in (PERIOD_CONNECTIVITY_SCHEME, PERIOD_CONTINUITY_SCHEME):
                if scheme not in props:
                    continue
                if adaptation_set.get("id") is None:
                    add("ERROR", "P2_CONNECTIVITY_AS_ID_MISSING",
                        f"{as_label}: a period-connected Adaptation Set shall have an @id.")
                    continue
                ref = props[scheme].get("value", "")
                previous = earlier.get(ref)
                if previous is None:
                    add("ERROR", "P2_CONNECTIVITY_PERIOD_UNKNOWN",
                        f"{as_label}: descriptor @value='{ref}' is not the @id of an earlier Period.")
                    continue
                match = [a for a in children(previous, "AdaptationSet") if a.get("id") == adaptation_set.get("id")]
                reps_here = {r.get("id") for r in children(adaptation_set, "Representation")}
                if not match or {r.get("id") for r in children(match[0], "Representation")} != reps_here:
                    add("ERROR", "P2_CONNECTIVITY_REPRESENTATIONS_DIFFER",
                        f"{as_label}: no Adaptation Set with the same @id and the same Representation@id values in Period '{ref}'.")
                    continue
                for rep in children(adaptation_set, "Representation"):
                    old = [r for r in children(match[0], "Representation") if r.get("id") == rep.get("id")][0]
                    if Chain(period, adaptation_set, rep).mode() != Chain(previous, match[0], old).mode():
                        add("ERROR", "P2_CONNECTIVITY_ADDRESSING_DIFFERS",
                            f"{as_label}/Representation[@id='{rep.get('id')}']: addressing mode differs from Period '{ref}'.")
        if period.get("id"):
            earlier[period.get("id")] = period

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
        print(format_findings(mpd, findings) if findings else f"{mpd}: OK")
        if any(f.severity == "ERROR" for f in findings) or \
                (args.warnings_as_errors and any(f.severity == "WARNING" for f in findings)):
            exit_code = 1
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
