#!/usr/bin/env python3
"""Validate DASH-IF IOP v5 Part 3 (On-Demand Services) MPD signalling.

Checks one MPD against the Part 3 text as it stands. Rules that need the Segments (the
`sidx` rules P3-R018, P3-R019, P3-R021, P3-R022) or a client (P3-R012, P3-R025, P3-R026,
P3-R029) are not checked here. The severity follows the keyword of the requirement: ERROR
for shall / shall not, WARNING for should / should not. Each finding names the Part 3
requirement identifiers it checks (docs/reconciliation/part03/requirements.yaml);
REQUIREMENTS below is the table the requirement inventory reads. Findings that do not come
from a Part 3 requirement name their basis instead (OTHER_BASIS): a constraint of the MPD
schema (ERROR) or a plausibility check of this validator (WARNING).

SegmentTemplate, SegmentList and SegmentBase are inherited from Period to Adaptation Set to
Representation, the lower level winning, as in ISO/IEC 23009-1.

Not checked, because they depend on open decisions:
- MPD@availabilityStartTime in a static MPD and P3-R007 (availability independent of wall
  clock): IOP v4.3 Table 6 lists MPD@availabilityStartTime as optional for the On-Demand
  profile (D-P3-03).
- Profile signalling per Period for mixed on-demand content (P3-R028): Period@profiles is
  not an attribute of the MPD schema; the intended mechanism is open (D-P3-02).
- The single-`sidx` and `sidx` field rules (Segments; D-P3-04).

The checks of the DASH-IF On-Demand Profile (P3-R016, P3-R017) apply when MPD@profiles, or
the @profiles of an Adaptation Set or Representation, contains its identifier.
P3-R014 (the dynamic-service attributes shall not be used with live-profile Segment
structures) applies when a Representation is addressed with SegmentTemplate or SegmentList;
it is stricter than P3-R005/P3-R006 ("should not"), which then report nothing extra.
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

DASHIF_ONDEMAND = "http://dashif.org/guidelines/dash-if-ondemand"
SEGMENT_INFO = ("SegmentTemplate", "SegmentList", "SegmentBase")
TOLERANCE = 0.001  # seconds

# Finding code -> Part 3 requirement identifiers it checks.
REQUIREMENTS = {
    "P3_TYPE_NOT_STATIC": ("P3-R002",),
    "P3_PRESENTATION_DURATION_UNDETERMINED": ("P3-R003",),
    "P3_MINIMUM_UPDATE_PERIOD_PRESENT": ("P3-R004",),
    "P3_TIME_SHIFT_BUFFER_DEPTH_PRESENT": ("P3-R005",),
    "P3_SUGGESTED_PRESENTATION_DELAY_PRESENT": ("P3-R006",),
    "P3_FIRST_PERIOD_START_NOT_ZERO": ("P3-R008",),
    "P3_LAST_PERIOD_DURATION_MISSING": ("P3-R009",),
    "P3_PERIOD_NOT_COVERED": ("P3-R010",),
    "P3_LIVE_STRUCTURE_DYNAMIC_ATTRIBUTE": ("P3-R014",),
    "P3_ONDEMAND_NOT_INDEXED": ("P3-R016",),
    "P3_ONDEMAND_INDEX_RANGE_MISSING": ("P3-R017", "P3-R021"),
    "P3_PERIOD_TIMING_NOT_EXPLICIT": ("P3-R023",),
    "P3_PERIOD_TIMING_INCONSISTENT": ("P3-R023",),
}

# Finding code -> basis, for findings that do not check a Part 3 requirement.
SCHEMA = "MPD schema"
PLAUSIBILITY = "validator check, not a Part 3 requirement"
OTHER_BASIS = {
    "P3_PERIOD_MISSING": SCHEMA,
    "P3_PERIOD_PROFILES_NOT_IN_SCHEMA": SCHEMA,
    "P3_ADAPTATION_SET_MISSING": PLAUSIBILITY,
    "P3_REPRESENTATION_MISSING": PLAUSIBILITY,
    "P3_SEGMENT_ADDRESSING_MISSING": PLAUSIBILITY,
}

DURATION = re.compile(
    r"^(-)?P(?:(\d+(?:\.\d+)?)Y)?(?:(\d+(?:\.\d+)?)M)?(?:(\d+(?:\.\d+)?)D)?"
    r"(?:T(?:(\d+(?:\.\d+)?)H)?(?:(\d+(?:\.\d+)?)M)?(?:(\d+(?:\.\d+)?)S)?)?$")


@dataclass(frozen=True)
class Finding:
    severity: str
    code: str
    message: str


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def children(element: ET.Element, name: str) -> list[ET.Element]:
    return [child for child in list(element) if local_name(child.tag) == name]


def seconds(value: str | None) -> float | None:
    """xs:duration in seconds; years and months are not used in MPDs and give None."""
    if not value:
        return None
    m = DURATION.match(value.strip())
    if not m or value.strip() in ("P", "PT") or m.group(2) or m.group(3):
        return None
    days, hours, minutes, secs = (float(g) if g else 0.0 for g in m.groups()[3:])
    total = days * 86400 + hours * 3600 + minutes * 60 + secs
    return -total if m.group(1) else total


def number(value: str | None, default: float | None = None) -> float | None:
    try:
        return float(value) if value is not None else default
    except ValueError:
        return default


def split_profiles(value: str | None) -> set[str]:
    return {p.strip() for p in (value or "").split(",") if p.strip()}


def effective(levels: list[ET.Element], name: str) -> ET.Element | None:
    """The segment information element in force for a Representation (lowest level wins)."""
    for element in reversed(levels):
        found = children(element, name)
        if found:
            return found[0]
    return None


def addressing(levels: list[ET.Element]) -> tuple[str | None, ET.Element | None]:
    for element in reversed(levels):
        for name in SEGMENT_INFO:
            found = children(element, name)
            if found:
                return name, found[0]
    return None, None


def inherited_attribute(levels: list[ET.Element], name: str, attribute: str) -> str | None:
    """An attribute of a segment information element, merged over the hierarchy."""
    for element in reversed(levels):
        for found in children(element, name):
            if found.get(attribute) is not None:
                return found.get(attribute)
    return None


def period_bounds(root: ET.Element, periods: list[ET.Element]) -> list[tuple[float | None, float | None]]:
    """(start, duration) in seconds per Period, as far as the MPD determines them."""
    out = []
    previous_end = 0.0
    mpd_duration = seconds(root.get("mediaPresentationDuration"))
    starts = [seconds(p.get("start")) for p in periods]
    for i, period in enumerate(periods):
        start = starts[i] if starts[i] is not None else previous_end
        duration = seconds(period.get("duration"))
        if duration is None:
            nxt = starts[i + 1] if i + 1 < len(starts) else None
            if nxt is not None and start is not None:
                duration = nxt - start
            elif i == len(periods) - 1 and mpd_duration is not None and start is not None:
                duration = mpd_duration - start
        out.append((start, duration))
        previous_end = start + duration if start is not None and duration is not None else None
    return out


def covered_seconds(kind: str, element: ET.Element, levels: list[ET.Element]) -> float | None:
    """Media time covered by explicit segment references, from the Period start; None if open."""
    timescale = number(inherited_attribute(levels, kind, "timescale"), 1.0) or 1.0
    pto = number(inherited_attribute(levels, kind, "presentationTimeOffset"), 0.0)
    timeline = children(element, "SegmentTimeline")
    if timeline:
        t_end = None
        entries = children(timeline[0], "S")
        for s in entries:
            t = number(s.get("t"))
            d = number(s.get("d"))
            r = int(number(s.get("r"), 0))
            if d is None:
                return None
            if r < 0:
                return None  # repeats to the end of the Period
            start = t if t is not None else (t_end if t_end is not None else pto)
            t_end = start + d * (r + 1)
        return None if t_end is None else (t_end - pto) / timescale
    if kind == "SegmentList":
        duration = number(inherited_attribute(levels, kind, "duration"))
        urls = children(element, "SegmentURL")
        if duration is None:
            return None
        return len(urls) * duration / timescale
    return None  # SegmentTemplate@duration covers the Period by construction


def validate_mpd(path: Path) -> list[Finding]:
    findings: list[Finding] = []

    def add(severity: str, code: str, message: str) -> None:
        basis = ", ".join(REQUIREMENTS[code]) if code in REQUIREMENTS else OTHER_BASIS[code]
        findings.append(Finding(severity, code, f"{message} [{basis}]"))

    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        return [Finding("ERROR", "MPD_XML_PARSE_ERROR", f"XML parse error: {exc}")]
    if local_name(root.tag) != "MPD":
        return [Finding("ERROR", "MPD_ROOT_NOT_MPD", "Root element is not MPD.")]

    if root.get("type", "static") != "static":
        add("ERROR", "P3_TYPE_NOT_STATIC", "MPD@type shall be static.")
    if root.get("minimumUpdatePeriod") is not None:
        add("ERROR", "P3_MINIMUM_UPDATE_PERIOD_PRESENT", "MPD@minimumUpdatePeriod shall not be present.")

    periods = children(root, "Period")
    if not periods:
        add("ERROR", "P3_PERIOD_MISSING", "The MPD has no Period.")
        return findings

    # Representations with their hierarchy, and whether live-profile structures are used.
    representations: list[tuple[str, list[ET.Element], set[str]]] = []
    mpd_profiles = split_profiles(root.get("profiles"))
    for p_index, period in enumerate(periods, 1):
        if period.get("profiles") is not None:
            add("ERROR", "P3_PERIOD_PROFILES_NOT_IN_SCHEMA",
                f"Period[{p_index}]@profiles is not an attribute of the Period element in the MPD schema.")
        adaptation_sets = children(period, "AdaptationSet")
        if not adaptation_sets:
            add("WARNING", "P3_ADAPTATION_SET_MISSING", f"Period[{p_index}] has no AdaptationSet.")
        for a_index, adaptation_set in enumerate(adaptation_sets, 1):
            reps = children(adaptation_set, "Representation")
            if not reps:
                add("WARNING", "P3_REPRESENTATION_MISSING", f"Period[{p_index}]/AdaptationSet[{a_index}] has no Representation.")
            for r_index, rep in enumerate(reps, 1):
                label = f"Period[{p_index}]/AdaptationSet[{a_index}]/Representation[{rep.get('id') or r_index}]"
                profiles = mpd_profiles | split_profiles(adaptation_set.get("profiles")) | split_profiles(rep.get("profiles"))
                representations.append((label, [root, period, adaptation_set, rep], profiles))

    live_structures = False
    for label, levels, profiles in representations:
        kind, element = addressing(levels[1:])
        has_base_url = any(children(level, "BaseURL") for level in levels)
        if kind is None and not has_base_url:
            add("WARNING", "P3_SEGMENT_ADDRESSING_MISSING", f"{label}: no SegmentTemplate, SegmentList, SegmentBase or BaseURL.")
        if kind in ("SegmentTemplate", "SegmentList"):
            live_structures = True
        if DASHIF_ONDEMAND in profiles:
            if kind not in (None, "SegmentBase"):
                add("ERROR", "P3_ONDEMAND_NOT_INDEXED",
                    f"{label}: the DASH-IF On-Demand Profile needs one Indexed Self-Initializing Media Segment "
                    f"(SegmentBase), not {kind}.")
            elif inherited_attribute(levels[1:], "SegmentBase", "indexRange") is None:
                add("ERROR", "P3_ONDEMAND_INDEX_RANGE_MISSING", f"{label}: @indexRange shall be present.")

    for attribute, code in (("timeShiftBufferDepth", "P3_TIME_SHIFT_BUFFER_DEPTH_PRESENT"),
                            ("suggestedPresentationDelay", "P3_SUGGESTED_PRESENTATION_DELAY_PRESENT")):
        if root.get(attribute) is None:
            continue
        if live_structures:
            add("ERROR", "P3_LIVE_STRUCTURE_DYNAMIC_ATTRIBUTE",
                f"MPD@{attribute} shall not be used when live-profile Segment structures are used.")
        else:
            add("WARNING", code, f"MPD@{attribute} should not be present.")

    # Period timing.
    first_start = seconds(periods[0].get("start"))
    if first_start is not None and abs(first_start) > TOLERANCE:
        add("ERROR", "P3_FIRST_PERIOD_START_NOT_ZERO", "The first Period shall start at 0 (Period@start).")
    if periods[-1].get("duration") is None:
        add("ERROR", "P3_LAST_PERIOD_DURATION_MISSING", "The last Period shall have a Period@duration.")
    bounds = period_bounds(root, periods)
    last_start, last_duration = bounds[-1]
    if root.get("mediaPresentationDuration") is None and (last_start is None or last_duration is None):
        add("ERROR", "P3_PRESENTATION_DURATION_UNDETERMINED",
            "The Media Presentation duration shall be determinable from MPD@mediaPresentationDuration "
            "or from the duration of the last Period.")
    if len(periods) > 1:
        for i, period in enumerate(periods[1:], 2):
            if period.get("start") is None and periods[i - 2].get("duration") is None:
                add("ERROR", "P3_PERIOD_TIMING_NOT_EXPLICIT",
                    f"Period[{i}] has no @start and Period[{i - 1}] has no @duration.")
        for i in range(len(periods) - 1):
            start, duration = seconds(periods[i].get("start")), seconds(periods[i].get("duration"))
            nxt = seconds(periods[i + 1].get("start"))
            if start is not None and duration is not None and nxt is not None and abs(start + duration - nxt) > TOLERANCE:
                add("ERROR", "P3_PERIOD_TIMING_INCONSISTENT",
                    f"Period[{i + 1}] start + duration ({start + duration:g} s) differs from Period[{i + 2}]@start ({nxt:g} s).")

    # Coverage of each Period by explicit segment references.
    period_of = {id(period): bounds[i] for i, period in enumerate(periods)}
    for label, levels, _ in representations:
        _, duration = period_of[id(levels[1])]
        kind, element = addressing(levels[1:])
        if duration is None or kind not in ("SegmentTemplate", "SegmentList"):
            continue
        covered = covered_seconds(kind, element, levels[1:])
        if covered is not None and covered + TOLERANCE < duration:
            add("ERROR", "P3_PERIOD_NOT_COVERED",
                f"{label}: Segments cover {covered:g} s of a {duration:g} s Period.")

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
