#!/usr/bin/env python3
"""Validate DASH-IF IOP v5 Part 4 (Live and Low-Latency) MPD signalling.

Checks one MPD. Rules that need several MPD snapshots, the Segments or a client are not
checked here. The severity follows the keyword of the requirement: ERROR for shall /
shall not, WARNING for should / should not. Each finding names the Part 4 requirement
identifiers it checks (docs/reconciliation/part04/requirements.yaml); REQUIREMENTS below
is the table the requirement inventory reads.

Not checked yet, because they depend on open decisions: the UTCTiming rules (presence
"should" in the live clause, "shall" in the low-latency clause, and the list of schemes;
Part 2 decision D-P2-02) beyond the existing warning, @availabilityTimeComplete (D-P2-01),
and @availabilityTimeOffset or @availabilityTimeComplete on Representation level (Part 4
question P1).

The low-latency checks apply when MPD@profiles contains the low-latency profile
identifier.
"""

from __future__ import annotations

import argparse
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
    "P4_FIRST_PERIOD_START_NEGATIVE": ("P4-R004",),
    "P4_UTC_TIMING_MISSING": ("P4-R063",),
    "P4_LL_SERVICE_DESCRIPTION_MISSING": ("P4-R075",),
    "P4_LL_LATENCY_TARGET_MISSING": ("P4-R077",),
    "P4_LL_PLAYBACK_RATE_EMPTY": ("P4-R081",),
    "P4_LL_LEAP_SECOND_INFORMATION_MISSING": ("P4-R084",),
    "P4_LL_MPD_VALIDITY_EVENTS_MISSING": ("P4-R087",),
    "P4_LL_MPD_VALIDITY_EVENT_VALUE": ("P4-R088",),
    "P4_LL_ADAPTATION_SET_MISSING": ("P4-R089",),
    "P4_LL_PRFT_UTC_TIMING_DIFFERS": ("P4-R091",),
    "P4_LL_PRFT_TYPE_INVALID": ("P4-R095",),
    "P4_LL_PRFT_UTC_TIMING_MISSING": ("P4-R096",),
    "P4_LL_PRFT_WALL_CLOCK_TIME_MISSING": ("P4-R097",),
    "P4_LL_PRFT_PRESENTATION_TIME": ("P4-R098",),
    "P4_LL_ADDRESSING": ("P4-R101",),
    "P4_LL_SEGMENT_DURATION_TOO_LONG": ("P4-R107",),
    "P4_LL_SEGMENT_DURATION_ABOVE_RECOMMENDED": ("P4-R107",),
    "P4_LL_CHUNKED_RESYNC_MISSING": ("P4-R112",),
    "P4_LL_CHUNKED_SEGMENT_DURATION": ("P4-R117", "P4-R118"),
}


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
    ids = ", ".join(REQUIREMENTS.get(code, ()))
    return Finding(severity, code, f"{message} [{ids}]" if ids else message)


def has_segment_timing(adaptation_set: ET.Element) -> bool:
    for template in descendants(adaptation_set, "SegmentTemplate"):
        if template.get("duration") or children(template, "SegmentTimeline"):
            return True
    return False


def templates(period: ET.Element, adaptation_set: ET.Element) -> list[ET.Element]:
    """The SegmentTemplate elements that apply to the Adaptation Set or its Representations."""
    own = children(period, "SegmentTemplate") + children(adaptation_set, "SegmentTemplate")
    for representation in children(adaptation_set, "Representation"):
        own += children(representation, "SegmentTemplate")
    return own


def template_value(period: ET.Element, adaptation_set: ET.Element, representation: ET.Element | None,
                   name: str) -> str | None:
    """An attribute of the SegmentTemplate in effect, with the lower level winning."""
    value = None
    for level in (period, adaptation_set, representation):
        if level is None:
            continue
        for template in children(level, "SegmentTemplate"):
            if template.get(name) is not None:
                value = template.get(name)
    return value


def max_segment_duration(period: ET.Element, adaptation_set: ET.Element) -> float | None:
    """The longest Segment duration in seconds of the Adaptation Set, from @duration or the SegmentTimeline."""
    longest = None
    for representation in children(adaptation_set, "Representation") or [None]:
        timescale = number(template_value(period, adaptation_set, representation, "timescale")) or 1.0
        duration = number(template_value(period, adaptation_set, representation, "duration"))
        if duration is not None:
            longest = max(longest or 0, duration / timescale)
        for level in (period, adaptation_set, representation):
            for template in children(level, "SegmentTemplate") if level is not None else []:
                for timeline in children(template, "SegmentTimeline"):
                    for s in children(timeline, "S"):
                        d = number(s.get("d"))
                        if d is not None:
                            longest = max(longest or 0, d / timescale)
    return longest


def is_negative_duration(value: str | None) -> bool:
    return bool(value) and value.strip().startswith("-")


def descriptor_key(element: ET.Element) -> tuple[str, str]:
    return (element.get("schemeIdUri") or "", element.get("value") or "")


def validate_low_latency(root: ET.Element) -> list[Finding]:
    findings: list[Finding] = []
    descriptions = children(root, "ServiceDescription")
    if not descriptions:
        findings.append(finding("ERROR", "P4_LL_SERVICE_DESCRIPTION_MISSING",
                                "A low-latency MPD shall contain at least one ServiceDescription element."))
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
        findings.append(finding("WARNING", "P4_LL_LEAP_SECOND_INFORMATION_MISSING",
                                "Low-latency content should provide a LeapSecondInformation element."))

    validity = [e for e in descendants(root, "InbandEventStream") if e.get("schemeIdUri") == MPD_VALIDITY_SCHEME]
    if not validity:
        findings.append(finding("WARNING", "P4_LL_MPD_VALIDITY_EVENTS_MISSING",
                                f"Inband Event Streams with MPD validity expiration events ({MPD_VALIDITY_SCHEME}) should be present."))
    for stream in validity:
        if stream.get("value") != "1":
            findings.append(finding("ERROR", "P4_LL_MPD_VALIDITY_EVENT_VALUE",
                                    f"InbandEventStream {MPD_VALIDITY_SCHEME}@value shall be 1, not {stream.get('value')!r}."))

    mpd_clocks = {descriptor_key(u) for u in children(root, "UTCTiming")}
    prft_clocks: set[tuple[tuple[str, str], ...]] = set()
    media_types: dict[str, bool] = {}
    for period in children(root, "Period"):
        for index, adaptation_set in enumerate(children(period, "AdaptationSet"), 1):
            label = f"Period {period.get('id') or '?'} AdaptationSet[{index}]"
            media = adaptation_set.get("contentType") or (adaptation_set.get("mimeType") or "").split("/")[0] or "?"
            prfts = children(adaptation_set, "ProducerReferenceTime")
            media_types[media] = media_types.get(media, False) or bool(prfts)
            if not prfts:
                continue  # not a Low-Latency Adaptation Set; R089 is checked per media type below
            for prft in prfts:
                prft_label = f"{label}/ProducerReferenceTime@id={prft.get('id')}"
                if prft.get("type") not in (None, "encoder", "captured"):
                    findings.append(finding("ERROR", "P4_LL_PRFT_TYPE_INVALID",
                                            f"{prft_label}@type shall be encoder or captured, not {prft.get('type')!r}."))
                clocks = children(prft, "UTCTiming")
                if not clocks or not any(descriptor_key(c) in mpd_clocks for c in clocks):
                    findings.append(finding("ERROR", "P4_LL_PRFT_UTC_TIMING_MISSING",
                                            f"{prft_label} shall contain a UTCTiming element identical to one in the MPD."))
                prft_clocks.add(tuple(sorted(descriptor_key(c) for c in clocks)))
                if prft.get("wallClockTime") is None:
                    findings.append(finding("ERROR", "P4_LL_PRFT_WALL_CLOCK_TIME_MISSING",
                                            f"{prft_label}@wallClockTime shall be present."))
                pto = template_value(period, adaptation_set, None, "presentationTimeOffset") or "0"
                if prft.get("presentationTime") is not None and number(prft.get("presentationTime")) != number(pto):
                    findings.append(finding("ERROR", "P4_LL_PRFT_PRESENTATION_TIME",
                                            f"{prft_label}@presentationTime shall be @presentationTimeOffset ({pto}), "
                                            f"not {prft.get('presentationTime')}."))
            addressing_ok = False
            for template in templates(period, adaptation_set):
                media_url = template.get("media") or ""
                if template.get("duration") and "$Number$" in media_url:
                    addressing_ok = True
                # r8 9.X.4.3 item 3 reads "$Number$ and $Time$" for SegmentTimeline; either is accepted
                # here until the Working Group confirms the intended wording.
                if children(template, "SegmentTimeline") and ("$Number$" in media_url or "$Time$" in media_url):
                    addressing_ok = True
            if not addressing_ok:
                findings.append(finding("ERROR", "P4_LL_ADDRESSING",
                                        f"{label} shall use SegmentTemplate@duration with $Number$, or a SegmentTimeline "
                                        f"with $Number$/$Time$ in SegmentTemplate@media."))
            chunked = bool(descendants(adaptation_set, "Resync")) or any(
                e.get("availabilityTimeOffset") is not None
                for name in (*SEGMENT_INFO, "BaseURL") for e in descendants(adaptation_set, name))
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
                representations = children(adaptation_set, "Representation")
                if any(not descendants(r, "Resync") for r in representations) and not children(adaptation_set, "Resync"):
                    findings.append(finding("WARNING", "P4_LL_CHUNKED_RESYNC_MISSING",
                                            f"{label}: a Resync element should be assigned to each Representation."))
                if len(representations) > 1 and longest >= target:
                    resync_ok = False
                    lowest = min(representations, key=lambda r: number(r.get("bandwidth")) or 0)
                    for resync in children(lowest, "Resync") + children(adaptation_set, "Resync"):
                        timescale = number(template_value(period, adaptation_set, lowest, "timescale")) or 1.0
                        d_t = number(resync.get("dT"))
                        if resync.get("type") in ("1", "2") and resync.get("marker") in ("true", "TRUE", "1") \
                                and d_t is not None and d_t / timescale <= target:
                            resync_ok = True
                    if not resync_ok:
                        findings.append(finding("ERROR", "P4_LL_CHUNKED_SEGMENT_DURATION",
                                                f"{label}: Segment duration {longest:g} s shall be smaller than the target latency "
                                                f"({target:g} s), unless the lowest-bandwidth Representation has a Resync element "
                                                f"with @type 1 or 2, @marker true and @dT at most the target latency."))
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
        findings.append(finding("WARNING", "P4_UTC_TIMING_MISSING", "Live MPD should include UTCTiming or document an explicit waiver."))

    if not periods:
        findings.append(Finding("ERROR", "P4_PERIOD_MISSING", "At least one Period shall be present."))
    elif is_negative_duration(periods[0].get("start")):
        findings.append(finding("ERROR", "P4_FIRST_PERIOD_START_NEGATIVE",
                                "The first Period shall start at or after the zero point of the MPD timeline."))

    adaptation_sets = descendants(root, "AdaptationSet")
    if not adaptation_sets:
        findings.append(Finding("ERROR", "P4_ADAPTATION_SET_MISSING", "At least one AdaptationSet shall be present."))

    for as_index, adaptation_set in enumerate(adaptation_sets, 1):
        label = f"AdaptationSet[{as_index}]"
        if not adaptation_set.get("mimeType") and not adaptation_set.get("contentType"):
            findings.append(Finding("ERROR", "P4_AS_TYPE_MISSING", f"{label} shall provide @mimeType or @contentType."))
        if not has_segment_timing(adaptation_set):
            findings.append(Finding("ERROR", "P4_SEGMENT_TIMING_MISSING", f"{label} shall provide live segment timing via SegmentTemplate duration or SegmentTimeline."))

    for name in (*SEGMENT_INFO, "BaseURL"):
        for element in descendants(root, name):
            ato = element.get("availabilityTimeOffset")
            if ato is not None and ato != "INF" and not validate_number(ato):
                findings.append(Finding("ERROR", "P4_AVAILABILITY_TIME_OFFSET_INVALID",
                                        f"{name}@availabilityTimeOffset shall be numeric or INF, not {ato!r}."))

    for service_description in children(root, "ServiceDescription"):
        for latency in children(service_description, "Latency"):
            target = latency.get("target")
            if target is not None and not validate_number(target):
                findings.append(Finding("ERROR", "P4_LATENCY_TARGET_INVALID", "ServiceDescription/Latency@target shall be numeric when present."))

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
