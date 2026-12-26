#!/usr/bin/env python3
"""Validate DASH-IF IOP v5 Part 3 (On-Demand Services) MPD signalling.

Checks one MPD against the Part 3 text (revision 0.5, editor direction F, the review fixes of
docs/editor-candidate/review-fixes-p2-p3.md and the Campaign 12 editor decisions). Rules that
need the Segments (the `sidx` rules P3-R018, P3-R019, P3-R021, P3-R030, P3-R031) or a
client (P3-R026, P3-R029, P3-R038) are not checked here; the Part 12 segment checks
cover the `sidx` rules. The severity follows the keyword of the requirement: ERROR for
shall / shall not, WARNING for should / should not. Each finding names the Part 3
requirement identifiers it checks (docs/reconciliation/part03/requirements.yaml);
REQUIREMENTS below is the table the requirement inventory reads. Findings that do not
come from a Part 3 requirement name their basis instead (OTHER_BASIS): a Part 2 rule
that Part 3 refers to, a constraint of the MPD schema (ERROR), or a plausibility check
of this validator (WARNING).

P3-R002 requires conformance to the static-service rules of Part 2; the checks of
MPD@minimumUpdatePeriod, MPD@timeShiftBufferDepth, MPD@suggestedPresentationDelay and
of the presentation duration are reported against it (the Part 2 identifiers are
P2-R112 to P2-R114). The first Period start (Part 2 P2-R012) is reported with its
Part 2 basis. The duration of the last Period may be given by
MPD@mediaPresentationDuration alone, and signalled gaps are permitted (Part 2); the
coverage of the Periods is checked by the Part 2 validator.

SegmentTemplate, SegmentList and SegmentBase are inherited from Period to Adaptation Set to
Representation, the lower level winning, as in ISO/IEC 23009-1. The profile of a
Representation is the @profiles of the lowest level that has the attribute
(Representation, Adaptation Set, MPD).

The checks of the DASH-IF On-Demand Profile (P3-R016, P3-R017, P3-R020, P3-R032,
P3-R033) apply to Representations whose profile contains its identifier and, in mixed
on-demand content, to every Representation with indexed addressing, whatever on-demand
identifier it signals (P3-R035). They include the IOP v4.3 clause 3.2.4 presence rules for video
and audio Adaptation Sets (P3-R042, Campaign 12 question Q1), except the @lang rule for an audio
Adaptation Set referenced by a Preselection (Part 8). Whether the optional statuses of Part 8 for
@audioSamplingRate and AudioChannelConfiguration specify otherwise is open (Part 3 editor's note in
#ondemand-presence-rules): their absence alone is reported as P3_ONDEMAND_PRESENCE_RULES_PART8
(WARNING), never as the error P3_ONDEMAND_PRESENCE_RULES. Thumbnail Tile Adaptation Sets of Part 11
(@contentType image with the thumbnail_tile EssentialProperty) are excluded from the checks of the
DASH-IF On-Demand Profile and from the same-structure rule of mixed Periods (P3-R043, FR-04); outside
mixed content, their own @profiles names a profile whose addressing they use and no on-demand
profile, and MPD@profiles lists it (P3_ONDEMAND_THUMBNAIL_PROFILES; in mixed content the
P3_MIXED_* checks apply).
The identifier is required in MPD@profiles (P3-R039, outside
mixed content; P3-R036 in mixed content). The checks of
mixed on-demand content (P3-R028, P3-R035 to P3-R037) apply when MPD@profiles contains
http://dashif.org/guidelines/dash-if-mixed or the IOP v4.3 spelling
http://dashif.org/guidelines/dash-if-mixed-ondemand.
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
DASHIF_MIXED = "http://dashif.org/guidelines/dash-if-mixed"
DASHIF_MIXED_V43 = "http://dashif.org/guidelines/dash-if-mixed-ondemand"
LIVE_PROFILES = {"urn:mpeg:dash:profile:isoff-live:2011", "urn:mpeg:dash:profile:isoff-ext-live:2014",
                 "urn:mpeg:dash:profile:cmaf:2019"}
ONDEMAND_PROFILES = {"urn:mpeg:dash:profile:isoff-on-demand:2011", "urn:mpeg:dash:profile:isoff-ext-on-demand:2014",
                     DASHIF_ONDEMAND}
SEGMENT_INFO = ("SegmentTemplate", "SegmentList", "SegmentBase")
THUMBNAIL_TILE_SCHEME = "http://dashif.org/guidelines/thumbnail_tile"
PRESELECTION_SCHEME = "urn:mpeg:dash:preselection:2016"
TOLERANCE = 0.001  # seconds

# Finding code -> Part 3 requirement identifiers it checks.
REQUIREMENTS = {
    "P3_TYPE_NOT_STATIC": ("P3-R002",),
    "P3_PRESENTATION_DURATION_UNDETERMINED": ("P3-R002",),
    "P3_MINIMUM_UPDATE_PERIOD_PRESENT": ("P3-R002",),
    "P3_TIME_SHIFT_BUFFER_DEPTH_PRESENT": ("P3-R002",),
    "P3_SUGGESTED_PRESENTATION_DELAY_PRESENT": ("P3-R002",),
    "P3_ONDEMAND_NOT_INDEXED": ("P3-R016",),
    "P3_ONDEMAND_INDEX_RANGE_MISSING": ("P3-R017",),
    "P3_ONDEMAND_MPD_INFORMATION_MISSING": ("P3-R020",),
    "P3_ONDEMAND_SUBSEGMENT_ALIGNMENT": ("P3-R032", "P3-R020"),
    "P3_ONDEMAND_SUBSEGMENT_SAP": ("P3-R033", "P3-R020"),
    "P3_ONDEMAND_PRESENCE_RULES": ("P3-R042",),
    "P3_ONDEMAND_PRESENCE_RULES_PART8": ("P3-R042",),
    "P3_ONDEMAND_THUMBNAIL_PROFILES": ("P3-R045",),
    "P3_PERIOD_TIMING_NOT_EXPLICIT": ("P3-R023",),
    "P3_PERIOD_TIMING_INCONSISTENT": ("P3-R034",),
    "P3_MIXED_PERIOD_STRUCTURES_DIFFER": ("P3-R035",),
    "P3_MIXED_PROFILE_MISSING": ("P3-R028",),
    "P3_MIXED_IDENTIFIER_MISSING": ("P3-R041",),
    "P3_MIXED_PROFILE_MISMATCH": ("P3-R028", "P3-R035"),
    "P3_MIXED_PROFILE_NOT_IN_MPD": ("P3-R036",),
    "P3_ONDEMAND_PROFILE_NOT_IN_MPD": ("P3-R039",),
    "P3_MIXED_IDENTIFIER_V43": ("P3-R037",),
}

# Finding code -> basis, for findings that do not check a Part 3 requirement.
SCHEMA = "MPD schema"
PLAUSIBILITY = "validator check, not a Part 3 requirement"
OTHER_BASIS = {
    "P3_FIRST_PERIOD_START_NOT_ZERO": "Part 2 P2-R012, referenced by Part 3 period-timing",
    "P3_LAST_PERIOD_DURATION_NOT_POSITIVE": "Part 2 P2-R010 and P2-R016, referenced by Part 3 period-timing",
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


def effective_profiles(levels: list[ET.Element]) -> set[str]:
    """@profiles of the lowest level (Representation, Adaptation Set, MPD) that has the attribute."""
    for element in reversed(levels):
        if element.get("profiles") is not None:
            return split_profiles(element.get("profiles"))
    return set()


def structure_kind(kind: str | None) -> str | None:
    """live (SegmentTemplate) or on-demand (SegmentBase) Segment structure, None otherwise."""
    return {"SegmentTemplate": "live", "SegmentBase": "on-demand"}.get(kind or "")


def signalled_kinds(profiles: set[str]) -> set[str]:
    return ({"live"} if profiles & LIVE_PROFILES else set()) | ({"on-demand"} if profiles & ONDEMAND_PROFILES else set())


def is_thumbnail_tile_set(adaptation_set: ET.Element) -> bool:
    """A Thumbnail Tile Adaptation Set of Part 11: @contentType image and the thumbnail_tile descriptor
    on the Adaptation Set or on its Representations (Part 3 #ondemand-thumbnails, P3-R043)."""
    if adaptation_set.get("contentType") != "image":
        return False
    holders = [adaptation_set] + children(adaptation_set, "Representation")
    return any(d.get("schemeIdUri") == THUMBNAIL_TILE_SCHEME
               for h in holders for d in children(h, "EssentialProperty"))


def media_type(adaptation_set: ET.Element) -> str | None:
    """video or audio, from @contentType or @mimeType of the Adaptation Set or of its Representations."""
    if adaptation_set.get("contentType") in ("video", "audio"):
        return adaptation_set.get("contentType")
    mimes = [e.get("mimeType") for e in [adaptation_set] + children(adaptation_set, "Representation") if e.get("mimeType")]
    for kind in ("video", "audio"):
        if mimes and all(m.startswith(kind + "/") for m in mimes):
            return kind
    return None


def referenced_by_preselection(period: ET.Element, adaptation_set: ET.Element) -> bool:
    """An audio Adaptation Set referenced by a Preselection: Part 8 makes its @lang optional."""
    if any(d.get("schemeIdUri") == PRESELECTION_SCHEME
           for name in ("EssentialProperty", "SupplementalProperty") for d in children(adaptation_set, name)):
        return True
    as_id = adaptation_set.get("id")
    return as_id is not None and any(as_id in (p.get("preselectionComponents") or "").split()
                                     for p in children(period, "Preselection"))


def presence_rule_gaps(period: ET.Element, adaptation_set: ET.Element) -> tuple[list[str], list[str]]:
    """The IOP v4.3 clause 3.2.4 presence rules that an Adaptation Set does not meet (P3-R042): the gaps,
    and separately the gaps of @audioSamplingRate and AudioChannelConfiguration, for which Part 8 gives an
    optional status (open question, Part 3 #ondemand-presence-rules; reported as a warning only)."""
    kind = media_type(adaptation_set)
    reps = children(adaptation_set, "Representation")
    gaps: list[str] = []
    part8: list[str] = []
    if kind == "video":
        for wide, narrow in (("maxWidth", "width"), ("maxHeight", "height"), ("maxFrameRate", "frameRate")):
            if adaptation_set.get(wide) is None and adaptation_set.get(narrow) is None:
                gaps.append(f"AdaptationSet@{wide} (or @{narrow})")
        if adaptation_set.get("par") is None:
            gaps.append("AdaptationSet@par")
        for rep in reps:
            rid = rep.get("id", "?")
            for name in ("width", "height", "frameRate"):
                if rep.get(name) is None and adaptation_set.get(name) is None:
                    gaps.append(f"Representation[{rid}]@{name}")
            if rep.get("sar") is None:
                gaps.append(f"Representation[{rid}]@sar")
        for element in [adaptation_set] + reps:
            if element.get("scanType") not in (None, "progressive"):
                gaps.append(f"@scanType progressive or absent (found {element.get('scanType')})")
    elif kind == "audio":
        if adaptation_set.get("lang") is None and not referenced_by_preselection(period, adaptation_set):
            gaps.append("AdaptationSet@lang")
        for rep in reps:
            rid = rep.get("id", "?")
            if rep.get("audioSamplingRate") is None and adaptation_set.get("audioSamplingRate") is None:
                part8.append(f"Representation[{rid}]@audioSamplingRate")
            if not children(rep, "AudioChannelConfiguration") and not children(adaptation_set, "AudioChannelConfiguration"):
                part8.append(f"Representation[{rid}]/AudioChannelConfiguration")
    return gaps, part8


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

    # Static MPD (P3-R002 and the Part 2 static-service rules it refers to).
    if root.get("type", "static") != "static":
        add("ERROR", "P3_TYPE_NOT_STATIC", "MPD@type shall be static.")
    if root.get("minimumUpdatePeriod") is not None:
        add("ERROR", "P3_MINIMUM_UPDATE_PERIOD_PRESENT", "MPD@minimumUpdatePeriod shall not be present (Part 2 P2-R113).")
    for attribute, code in (("timeShiftBufferDepth", "P3_TIME_SHIFT_BUFFER_DEPTH_PRESENT"),
                            ("suggestedPresentationDelay", "P3_SUGGESTED_PRESENTATION_DELAY_PRESENT")):
        if root.get(attribute) is not None:
            add("WARNING", code, f"MPD@{attribute} should not be present in a static MPD (Part 2 P2-R114).")

    periods = children(root, "Period")
    if not periods:
        add("ERROR", "P3_PERIOD_MISSING", "The MPD has no Period.")
        return findings

    # Representations with their hierarchy and their profile.
    representations: list[tuple[str, list[ET.Element], set[str]]] = []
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
                levels = [root, period, adaptation_set, rep]
                representations.append((label, levels, effective_profiles([root, adaptation_set, rep])))

    # DASH-IF On-Demand Profile: Representations that signal it, and every Representation with indexed
    # addressing in mixed on-demand content, whatever on-demand identifier it signals (P3-R035).
    mpd_profiles = split_profiles(root.get("profiles"))
    mixed = bool(mpd_profiles & {DASHIF_MIXED, DASHIF_MIXED_V43})
    signalled_ondemand = [label for label, levels, _ in representations
                          if any(DASHIF_ONDEMAND in split_profiles(level.get("profiles")) for level in levels[2:])]
    if signalled_ondemand and DASHIF_ONDEMAND not in mpd_profiles and not mixed:  # mixed: P3_MIXED_PROFILE_NOT_IN_MPD
        add("ERROR", "P3_ONDEMAND_PROFILE_NOT_IN_MPD",
            f"{signalled_ondemand[0].rsplit('/', 1)[0]}: {DASHIF_ONDEMAND} is signalled on an Adaptation Set or "
            "Representation but not in MPD@profiles.")
    checked_sets: set[int] = set()
    for label, levels, profiles in representations:
        kind, _ = addressing(levels[1:])
        has_base_url = any(children(level, "BaseURL") for level in levels)
        if kind is None and not has_base_url:
            add("WARNING", "P3_SEGMENT_ADDRESSING_MISSING", f"{label}: no SegmentTemplate, SegmentList, SegmentBase or BaseURL.")
        if DASHIF_ONDEMAND not in profiles and not (mixed and kind == "SegmentBase"):
            continue
        if is_thumbnail_tile_set(levels[2]):
            continue  # Part 11 addressing instead of indexed addressing (P3-R043, #ondemand-thumbnails)
        if kind not in (None, "SegmentBase"):
            add("ERROR", "P3_ONDEMAND_NOT_INDEXED",
                f"{label}: the DASH-IF On-Demand Profile needs one Indexed Self-Initializing Media Segment "
                f"with indexed addressing (SegmentBase), not {kind}.")
            continue
        if inherited_attribute(levels[1:], "SegmentBase", "indexRange") is None:
            add("ERROR", "P3_ONDEMAND_INDEX_RANGE_MISSING", f"{label}: SegmentBase@indexRange shall be present.")
        missing = []
        if not children(levels[3], "BaseURL"):
            missing.append("Representation/BaseURL")
        if inherited_attribute(levels[1:], "SegmentBase", "timescale") is None:
            missing.append("SegmentBase@timescale")
        segment_base = effective(levels[1:], "SegmentBase")
        initialization = children(segment_base, "Initialization") if segment_base is not None else []
        if not initialization or initialization[0].get("range") is None:
            missing.append("SegmentBase/Initialization@range")
        if missing:
            add("ERROR", "P3_ONDEMAND_MPD_INFORMATION_MISSING",
                f"{label}: MPD information of the DASH-IF On-Demand Profile missing: {', '.join(missing)}.")
        adaptation_set = levels[2]
        if id(adaptation_set) in checked_sets:
            continue
        checked_sets.add(id(adaptation_set))
        set_label = label.rsplit("/", 1)[0]
        gaps, part8 = presence_rule_gaps(levels[1], adaptation_set)
        if gaps:
            add("ERROR", "P3_ONDEMAND_PRESENCE_RULES",
                f"{set_label}: the IOP v4.3 clause 3.2.4 presence rules of the DASH-IF On-Demand Profile are not met: "
                f"{', '.join(gaps)}.")
        if part8:
            add("WARNING", "P3_ONDEMAND_PRESENCE_RULES_PART8",
                f"{set_label}: the IOP v4.3 clause 3.2.4 presence rules for audio are not met: {', '.join(part8)}; "
                "Part 8 gives these an optional status, and whether that specifies otherwise is open "
                "(Part 3 #ondemand-presence-rules), so this is reported as a warning only.")
        if adaptation_set.get("subsegmentAlignment") != "true":
            add("ERROR", "P3_ONDEMAND_SUBSEGMENT_ALIGNMENT",
                f"{set_label}: AdaptationSet@subsegmentAlignment shall be true "
                f"(found {adaptation_set.get('subsegmentAlignment') or 'absent, default false'}).")
        if adaptation_set.get("subsegmentStartsWithSAP") not in ("1", "2"):
            add("ERROR", "P3_ONDEMAND_SUBSEGMENT_SAP",
                f"{set_label}: AdaptationSet@subsegmentStartsWithSAP shall be 1 or 2 "
                f"(found {adaptation_set.get('subsegmentStartsWithSAP') or 'absent, default 0'}).")

    # Thumbnail Tile Adaptation Sets in DASH-IF On-Demand Profile content (P3-R045); in mixed content the
    # P3_MIXED_* checks apply to them as to every Adaptation Set.
    if DASHIF_ONDEMAND in mpd_profiles and not mixed:
        for p_index, period in enumerate(periods, 1):
            for a_index, adaptation_set in enumerate(children(period, "AdaptationSet"), 1):
                if not is_thumbnail_tile_set(adaptation_set):
                    continue
                own = split_profiles(adaptation_set.get("profiles"))
                problem = ("has no @profiles of its own" if adaptation_set.get("profiles") is None
                           else f"signals an on-demand profile ({', '.join(sorted(own & ONDEMAND_PROFILES))})"
                           if own & ONDEMAND_PROFILES
                           else "signals no identifier of a profile for live-profile Segment structures"
                           if not own & LIVE_PROFILES
                           else f"signals identifiers not in MPD@profiles ({', '.join(sorted(own - mpd_profiles))})"
                           if own - mpd_profiles else "")
                if problem:
                    add("ERROR", "P3_ONDEMAND_THUMBNAIL_PROFILES",
                        f"Period[{p_index}]/AdaptationSet[{a_index}]: the Thumbnail Tile Adaptation Set {problem}; its "
                        "@profiles names the profile whose addressing it uses and no on-demand profile, and MPD@profiles "
                        "lists it.")

    # Period timing.
    first_start = seconds(periods[0].get("start"))
    if first_start is not None and abs(first_start) > TOLERANCE:
        add("ERROR", "P3_FIRST_PERIOD_START_NOT_ZERO", "The first Period of a static MPD shall start at 0 (Period@start).")
    bounds = period_bounds(root, periods)
    last_start, last_duration = bounds[-1]
    if root.get("mediaPresentationDuration") is None and (last_start is None or last_duration is None):
        add("ERROR", "P3_PRESENTATION_DURATION_UNDETERMINED",
            "The Media Presentation duration shall be determinable from the MPD: neither "
            "MPD@mediaPresentationDuration nor a duration of the last Period (Part 2 P2-R012, P2-R112).")
    if periods[-1].get("duration") is None and last_duration is not None and last_duration <= TOLERANCE:
        add("ERROR", "P3_LAST_PERIOD_DURATION_NOT_POSITIVE",
            f"The duration of the last Period derived from MPD@mediaPresentationDuration is {last_duration:g} s; "
            "it shall be greater than 0.")
    if len(periods) > 1:
        for i, period in enumerate(periods[1:], 2):
            if period.get("start") is None and periods[i - 2].get("duration") is None:
                add("ERROR", "P3_PERIOD_TIMING_NOT_EXPLICIT",
                    f"The start of Period[{i}] is not determinable: Period[{i}] has no @start and "
                    f"Period[{i - 1}] has no @duration.")
        for i in range(len(periods) - 1):
            start, duration = bounds[i][0], seconds(periods[i].get("duration"))  # start explicit or derived
            nxt = seconds(periods[i + 1].get("start"))
            if start is not None and duration is not None and nxt is not None and abs(start + duration - nxt) > TOLERANCE:
                add("ERROR", "P3_PERIOD_TIMING_INCONSISTENT",
                    f"Period[{i + 1}] start + duration ({start + duration:g} s) differs from Period[{i + 2}]@start ({nxt:g} s).")

    # Mixed on-demand content.
    if DASHIF_MIXED_V43 in mpd_profiles:
        add("WARNING", "P3_MIXED_IDENTIFIER_V43",
            f"MPD@profiles contains {DASHIF_MIXED_V43}, the IOP v4.3 clause 3.10.4 spelling; use {DASHIF_MIXED}.")
    if mpd_profiles & {DASHIF_MIXED, DASHIF_MIXED_V43}:
        for p_index, period in enumerate(periods, 1):
            kinds: set[str] = set()
            for a_index, adaptation_set in enumerate(children(period, "AdaptationSet"), 1):
                label = f"Period[{p_index}]/AdaptationSet[{a_index}]"
                reps = children(adaptation_set, "Representation")
                structures = {structure_kind(addressing([period, adaptation_set, rep])[0]) for rep in reps} - {None}
                if not is_thumbnail_tile_set(adaptation_set):  # excluded from the same-structure rule (P3-R043)
                    kinds |= structures
                if adaptation_set.get("profiles") is not None:
                    signalled = signalled_kinds(split_profiles(adaptation_set.get("profiles")))
                else:  # signalled on each Representation
                    per_rep = [signalled_kinds(split_profiles(rep.get("profiles"))) for rep in reps]
                    signalled = set.intersection(*per_rep) if per_rep and all(per_rep) else set()
                used = split_profiles(adaptation_set.get("profiles"))
                for rep in reps:
                    used |= split_profiles(rep.get("profiles"))
                if not signalled:
                    add("ERROR", "P3_MIXED_PROFILE_MISSING",
                        f"{label}: no live or on-demand profile identifier in the @profiles of the Adaptation Set "
                        "or of each of its Representations.")
                elif structures - signalled:
                    add("ERROR", "P3_MIXED_PROFILE_MISMATCH",
                        f"{label}: signals {'/'.join(sorted(signalled))} profile, but its Representations use "
                        f"{'/'.join(sorted(structures))} Segment structures.")
                # The @profiles that carries the structure identifier also lists the mixed identifier (P3-R041,
                # IOP v4.3 2.4.2); the v4.3 spelling counts here and is reported by P3_MIXED_IDENTIFIER_V43.
                carriers = ([split_profiles(adaptation_set.get("profiles"))] if adaptation_set.get("profiles") is not None
                            else [split_profiles(rep.get("profiles")) for rep in reps if rep.get("profiles") is not None])
                if signalled and any(not (c & {DASHIF_MIXED, DASHIF_MIXED_V43}) for c in carriers):
                    add("ERROR", "P3_MIXED_IDENTIFIER_MISSING",
                        f"{label}: the @profiles that signals the structure identifier does not also contain {DASHIF_MIXED}.")
                if used - mpd_profiles:
                    add("ERROR", "P3_MIXED_PROFILE_NOT_IN_MPD",
                        f"{label}: identifiers not in MPD@profiles: {', '.join(sorted(used - mpd_profiles))}.")
            if len(kinds) > 1:
                add("ERROR", "P3_MIXED_PERIOD_STRUCTURES_DIFFER",
                    f"Period[{p_index}] uses both live-profile Segment structures and the DASH-IF On-Demand Profile.")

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
