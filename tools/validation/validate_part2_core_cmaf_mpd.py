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
from pathlib import Path
from typing import Iterable

# Finding code -> Part 2 requirement identifiers (read by tools/reconciliation/part02_requirements.py).
REQUIREMENTS = {
    "P2_PROFILES_MISSING": ("P2-R004",),
    "P2_PROFILES_UNRECOGNIZED": (),
    "P2_PERIOD_MISSING": ("P2-R004",),
    "P2_PERIOD_ZERO_DURATION": ("P2-R010",),
    "P2_STATIC_FIRST_PERIOD_START": ("P2-R012",),
    "P2_STATIC_LAST_PERIOD_DURATION": ("P2-R012",),
    "P2_DYNAMIC_FIRST_PERIOD_START": ("P2-R013",),
    "P2_MPD_DURATION_MISMATCH": ("P2-R016",),
    "P2_TIMELINE_PERIOD_NOT_COVERED": ("P2-R022",),
    "P2_STATIC_MUP_PRESENT": ("P2-R113",),
    "P2_STATIC_DYNAMIC_ATTRIBUTE": ("P2-R114",),
    "P2_ADAPTATION_SET_MISSING": ("P2-R004",),
    "P2_AS_TYPE_MISSING": ("P2-R029",),
    "P2_REPRESENTATION_MISSING": ("P2-R004",),
    "P2_CODECS_MISSING": ("P2-R029",),
    "P2_BANDWIDTH_INVALID": ("P2-R108",),
    "P2_SEGMENT_ADDRESSING_MISSING": ("P2-R035",),
    "P2_ADDRESSING_MODE_UNDEFINED": ("P2-R138",),
    "P2_ADDRESSING_MODE_MIXED": ("P2-R031",),
    "P2_TIMESCALE_MISSING": ("P2-R020", "P2-R039"),
    "P2_SEGMENT_TIMESCALE_INVALID": ("P2-R020",),
    "P2_TIMESCALE_EXCEEDS_JS_MAX": ("P2-R134",),
    "P2_TIME_VALUE_EXCEEDS_JS_MAX": ("P2-R134",),
    "P2_SEGMENT_DURATION_INVALID": ("P2-R035",),
    "P2_SEGMENT_START_NUMBER_INVALID": ("P2-R035",),
    "P2_SEGMENT_MEDIA_MISSING": ("P2-R042", "P2-R046"),
    "P2_SEGMENT_INIT_MISSING": ("P2-R043", "P2-R047"),
    "P2_SEGMENT_TEMPLATE_VARIABLE_MISSING": ("P2-R044", "P2-R048"),
    "P2_TIMELINE_EMPTY": ("P2-R045",),
    "P2_S_N_PRESENT": ("P2-R142",),
    "P2_S_R_NEGATIVE_NOT_LAST": ("P2-R141",),
    "P2_EPTDELTA_WITH_TIMELINE": ("P2-R143",),
    "P2_INDEXED_BASEURL_MISSING": ("P2-R037",),
    "P2_INDEXED_INDEXRANGE_MISSING": ("P2-R038",),
    "P2_INDEXED_INIT_SOURCEURL": ("P2-R041",),
    "P2_UTCTIMING_MISSING_DYNAMIC": ("P2-R026",),
    "P2_UTCTIMING_SCHEME_INVALID": ("P2-R137",),
    "P2_DYNAMIC_PUBLISHTIME_MISSING": (),
    "P2_DYNAMIC_TIMESHIFT_DELAY_CONFLICT": (),
    "P2_PERIOD_CONNECTIVITY_CONFLICT": ("P2-R068",),
    "P2_CONNECTIVITY_PERIOD_UNKNOWN": (),
    "P2_CONNECTIVITY_REPRESENTATIONS_DIFFER": ("P2-R147",),
    "P2_CONNECTIVITY_ADDRESSING_DIFFERS": ("P2-R140",),
    "P2_FORBIDDEN_PRESENTATION_DURATION": ("P2-R131",),
    "P2_FORBIDDEN_AVAILABILITY_TIME_COMPLETE": ("P2-R132",),
    "P2_STANDALONE_TEXT_PTO_PRESENT": ("P2-R130",),
    "P2_XSDURATION_YEAR_MONTH": ("P2-R136",),
}

# ECMAScript safe integer limit (2^53 - 1)
JS_MAX_SAFE_INT = 9007199254740991

# Permitted UTCTiming schemes (Part 2, proposal PC-P2-02)
PERMITTED_UTC_SCHEMES = {
    "urn:mpeg:dash:utc:http-xsdate:2014",
    "urn:mpeg:dash:utc:http-iso:2014",
    "urn:mpeg:dash:utc:http-ntp:2014",
    "urn:mpeg:dash:utc:http-head:2014",
    "urn:mpeg:dash:utc:direct:2014",
}

PERIOD_CONNECTIVITY_SCHEME = "urn:mpeg:dash:period-connectivity:2015"
PERIOD_CONTINUITY_SCHEME = "urn:mpeg:dash:period-continuity:2015"

DURATION = re.compile(r"^-?P(?:(\d+)Y)?(?:(\d+)M)?(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:([\d.]+)S)?)?$")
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
    """Parse xs:duration to seconds (ignores Y/M, which Part 2 forbids)."""
    m = DURATION.match(value or "")
    if not value or not m:
        return None
    days, hours, minutes = (int(m.group(i) or 0) for i in (3, 4, 5))
    return days * 86400 + hours * 3600 + minutes * 60 + float(m.group(6) or 0)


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


def representations(root: ET.Element):
    for p_idx, period in enumerate(children(root, "Period"), 1):
        for as_idx, adaptation_set in enumerate(children(period, "AdaptationSet"), 1):
            for r_idx, rep in enumerate(children(adaptation_set, "Representation"), 1):
                label = f"Period[{p_idx}]/AdaptationSet[{as_idx}]/Representation[@id='{rep.get('id', r_idx)}']"
                yield period, adaptation_set, rep, Chain(period, adaptation_set, rep), label


def low_latency_chunked(adaptation_set: ET.Element) -> bool:
    """@availabilityTimeOffset > 0 applies to the Adaptation Set (Part 4 Low-Latency Chunked Adaptation Set)."""
    for e in adaptation_set.iter():
        try:
            if float(e.get("availabilityTimeOffset", "0")) > 0:
                return True
        except ValueError:
            pass
    return False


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
    for adaptation_set in descendants(root, "AdaptationSet"):
        allowed = is_dynamic and low_latency_chunked(adaptation_set)
        for elem in adaptation_set.iter():
            value = elem.get("availabilityTimeComplete")
            if value is not None and not (allowed and value.lower() == "false"):
                add("ERROR", "P2_FORBIDDEN_AVAILABILITY_TIME_COMPLETE",
                    f"AdaptationSet[@id='{adaptation_set.get('id', '?')}']: {local_name(elem.tag)}"
                    f"@availabilityTimeComplete='{value}' is allowed only as 'false' in Low-Latency "
                    "Chunked Adaptation Sets (Part 4).")
                break
    for elem in root.iter():
        if elem.get("availabilityTimeComplete") is not None and local_name(elem.tag) in ("MPD", "Period"):
            add("ERROR", "P2_FORBIDDEN_AVAILABILITY_TIME_COMPLETE",
                f"{local_name(elem.tag)}@availabilityTimeComplete is outside an Adaptation Set.")

    # xs:duration values anywhere in the MPD
    for elem in root.iter():
        for attr, val in elem.attrib.items():
            if DURATION.match(val) and val.startswith(("P", "-P")) and has_year_or_month(val):
                add("ERROR", "P2_XSDURATION_YEAR_MONTH",
                    f"{local_name(elem.tag)}@{attr}='{val}' uses year or month units.")

    # Profiles (MPD@profiles is mandatory in ISO/IEC 23009-1)
    profiles = root.get("profiles")
    if not profiles:
        add("ERROR", "P2_PROFILES_MISSING", "MPD@profiles shall be present.")
    elif "dash" not in profiles.lower() and "cmaf" not in profiles.lower():
        add("WARNING", "P2_PROFILES_UNRECOGNIZED", "MPD@profiles has no recognizable DASH or CMAF profile.")

    # Static and dynamic services
    if is_dynamic:
        if not root.get("publishTime"):
            add("ERROR", "P2_DYNAMIC_PUBLISHTIME_MISSING", "MPD@publishTime shall be present in dynamic presentations.")
        utc_timings = children(root, "UTCTiming")
        if not utc_timings:
            add("ERROR", "P2_UTCTIMING_MISSING_DYNAMIC", "Dynamic presentations shall include at least one UTCTiming element.")
        for utc in utc_timings:
            scheme = utc.get("schemeIdUri", "")
            if scheme not in PERMITTED_UTC_SCHEMES:
                add("ERROR", "P2_UTCTIMING_SCHEME_INVALID",
                    f"UTCTiming@schemeIdUri='{scheme}' is not permitted. Permitted: {sorted(PERMITTED_UTC_SCHEMES)}.")
        spd = parse_duration_seconds(root.get("suggestedPresentationDelay"))
        tsb = parse_duration_seconds(root.get("timeShiftBufferDepth"))
        if spd is not None and tsb is not None and spd >= tsb:
            add("WARNING", "P2_DYNAMIC_TIMESHIFT_DELAY_CONFLICT",
                f"MPD@suggestedPresentationDelay ({spd}s) >= MPD@timeShiftBufferDepth ({tsb}s).")
    else:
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
    if is_dynamic and periods[0].get("start", "").startswith("-"):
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
    if not is_dynamic and mpd_duration is not None and starts[-1] is not None and id(periods[-1]) in period_duration:
        end = starts[-1] + period_duration[id(periods[-1])]
        if abs(end - mpd_duration) > 0.001:
            add("ERROR", "P2_MPD_DURATION_MISMATCH",
                f"MPD@mediaPresentationDuration ({mpd_duration}s) does not match the end of the last Period ({end}s).")
    if not is_dynamic:
        first_secs = parse_duration_seconds(periods[0].get("start", "PT0S"))
        if first_secs not in (None, 0):
            add("ERROR", "P2_STATIC_FIRST_PERIOD_START", "In a static presentation, the first Period shall start at 0.")
        if not periods[-1].get("duration"):
            add("ERROR", "P2_STATIC_LAST_PERIOD_DURATION", "In a static presentation, the last Period shall have @duration.")

    # Adaptation Sets and Representations
    if not descendants(root, "AdaptationSet"):
        add("ERROR", "P2_ADAPTATION_SET_MISSING", "At least one AdaptationSet shall be present.")
    for as_index, adaptation_set in enumerate(descendants(root, "AdaptationSet"), 1):
        label = f"AdaptationSet[{as_index}]"
        mime = adaptation_set.get("mimeType", "")
        if not mime and not adaptation_set.get("contentType"):
            add("ERROR", "P2_AS_TYPE_MISSING", f"{label} shall provide @mimeType or @contentType.")
        reps = children(adaptation_set, "Representation")
        if not reps:
            add("ERROR", "P2_REPRESENTATION_MISSING", f"{label} shall contain at least one Representation.")
        for rep in reps:
            rep_label = f"{label}/Representation[@id='{rep.get('id', '?')}']"
            if not rep.get("codecs") and not adaptation_set.get("codecs"):
                add("ERROR", "P2_CODECS_MISSING", f"{rep_label} shall provide codec signalling.")
            if not validate_positive_int(rep.get("bandwidth")):
                add("ERROR", "P2_BANDWIDTH_INVALID", f"{rep_label}@bandwidth shall be a positive integer.")
        mime_all = (mime + " " + " ".join(r.get("mimeType", "") for r in reps)).lower()
        if any(k in mime_all for k in ("ttml", "vtt")) and not any(
                descendants(adaptation_set, n) for n in ("SegmentBase", "SegmentTemplate", "SegmentList")):
            for rep in reps:
                if rep.get("presentationTimeOffset") is not None:
                    add("ERROR", "P2_STANDALONE_TEXT_PTO_PRESENT",
                        f"{label}: @presentationTimeOffset shall not be present on stand-alone text Representations.")

    # Segment addressing, per Representation
    modes: dict[tuple[int, str], set[str]] = {}
    for period, adaptation_set, rep, chain, label in representations(root):
        mode = chain.mode()
        modes.setdefault((id(adaptation_set), adaptation_set.get("id", "?")), set()).add(mode)
        mime = (adaptation_set.get("mimeType", "") + rep.get("mimeType", "")).lower()
        standalone_text = mode == "none" and any(k in mime for k in ("ttml", "vtt"))
        if mode == "none" and not standalone_text:
            add("WARNING", "P2_SEGMENT_ADDRESSING_MISSING", f"{label}: no SegmentTemplate or SegmentBase applies.")
            continue
        if mode == "list":
            add("ERROR", "P2_ADDRESSING_MODE_UNDEFINED", f"{label}: SegmentList addressing is not defined in Part 2.")
            continue
        if standalone_text:
            continue
        element = "SegmentBase" if mode == "indexed" else "SegmentTemplate"
        timescale = chain.attr(element, "timescale")
        if timescale is None:
            add("ERROR", "P2_TIMESCALE_MISSING", f"{label}: {element}@timescale shall be present.")
        elif not validate_positive_int(timescale):
            add("ERROR", "P2_SEGMENT_TIMESCALE_INVALID", f"{label}: {element}@timescale shall be a positive integer.")
        elif int(timescale) > JS_MAX_SAFE_INT:
            add("ERROR", "P2_TIMESCALE_EXCEEDS_JS_MAX", f"{label}: @timescale exceeds 2^53 - 1.")
        pto = as_int(chain.attr(element, "presentationTimeOffset"))
        if pto is not None and pto > JS_MAX_SAFE_INT:
            add("ERROR", "P2_TIME_VALUE_EXCEEDS_JS_MAX", f"{label}: @presentationTimeOffset exceeds 2^53 - 1.")

        if mode == "indexed":
            if not chain.first("BaseURL") and not children(rep, "BaseURL"):
                add("ERROR", "P2_INDEXED_BASEURL_MISSING", f"{label}: a BaseURL shall point to the CMAF track file.")
            if chain.attr("SegmentBase", "indexRange") is None:
                add("ERROR", "P2_INDEXED_INDEXRANGE_MISSING", f"{label}: SegmentBase@indexRange shall be present.")
            for base in chain.first("SegmentBase"):
                for init in children(base, "Initialization"):
                    if init.get("sourceURL") is not None:
                        add("ERROR", "P2_INDEXED_INIT_SOURCEURL", f"{label}: Initialization@sourceURL shall not be used.")
            continue

        media = chain.attr("SegmentTemplate", "media")
        if not media:
            add("ERROR", "P2_SEGMENT_MEDIA_MISSING", f"{label}: SegmentTemplate@media shall be present.")
        elif "$Time$" not in media and "$Number" not in media:
            add("ERROR", "P2_SEGMENT_TEMPLATE_VARIABLE_MISSING", f"{label}: SegmentTemplate@media shall contain $Time$ or $Number$.")
        if not chain.attr("SegmentTemplate", "initialization"):
            add("ERROR", "P2_SEGMENT_INIT_MISSING", f"{label}: SegmentTemplate@initialization shall be present.")
        start_number = chain.attr("SegmentTemplate", "startNumber")
        if start_number is not None and not validate_positive_int(start_number):
            add("ERROR", "P2_SEGMENT_START_NUMBER_INVALID", f"{label}: SegmentTemplate@startNumber shall be a positive integer.")
        if mode == "simple":
            if not validate_positive_int(chain.attr("SegmentTemplate", "duration")):
                add("ERROR", "P2_SEGMENT_DURATION_INVALID", f"{label}: SegmentTemplate@duration shall be a positive integer.")
            continue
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
            t = as_int(s.get("t")) if s.get("t") is not None else t
            d = as_int(s.get("d")) or 0
            t = (t or 0) + d * (max(r, 0) + 1)
            if t > JS_MAX_SAFE_INT:
                add("ERROR", "P2_TIME_VALUE_EXCEEDS_JS_MAX", f"{label}: SegmentTimeline time values exceed 2^53 - 1.")
                break
        scale = as_int(timescale) if validate_positive_int(timescale) else None
        if not is_dynamic and scale and s_elements and id(period) in period_duration:
            offset = pto or 0
            begin = ((first_t or 0) - offset) / scale
            end = (t - offset) / scale
            if begin > 1 / scale or (not open_ended and end < period_duration[id(period)] - 1 / scale):
                add("ERROR", "P2_TIMELINE_PERIOD_NOT_COVERED",
                    f"{label}: the SegmentTimeline covers {begin:g}s to {end:g}s of a Period of {period_duration[id(period)]:g}s.")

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
            props = {sp.get("schemeIdUri", ""): sp for sp in descendants(adaptation_set, "SupplementalProperty")}
            if PERIOD_CONNECTIVITY_SCHEME in props and PERIOD_CONTINUITY_SCHEME in props:
                add("ERROR", "P2_PERIOD_CONNECTIVITY_CONFLICT",
                    f"{as_label}: period connectivity and period continuity shall not both be signalled.")
            for scheme in (PERIOD_CONNECTIVITY_SCHEME, PERIOD_CONTINUITY_SCHEME):
                if scheme not in props:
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
        if any(f.severity == "ERROR" for f in findings) or (args.warnings_as_errors and findings):
            exit_code = 1
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
