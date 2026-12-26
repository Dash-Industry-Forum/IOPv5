#!/usr/bin/env python3
"""Validate DASH-IF IOP v5 Part 11 (Additional Functionalities) MPD signalling.

Checks one MPD against the Part 11 text (revision 0.2): Trick-Mode Adaptation Sets
(#trick-mode-adaptation-sets, #trick-mode-live) and Thumbnail Tile Adaptation Sets
(#thumbnail-tile-signalling). Rules that need the Segments (time alignment P11-R005,
coding dependency P11-R007, tile @bandwidth P11-R025, tile layout P11-R027) or a client
(P11-R010, P11-R015, P11-R030, P11-R032) are not checked here; they are proposed to Part 12
(docs/editor-candidate/c10/part11-to-part12-handoff.md). The functionalities that Part 11
specifies by reference (MPD Patch, CMCD, Content Steering, URL parameters, MPD anchors) are
not checked here.

The severity follows the keyword of the requirement, not its status: ERROR for shall /
shall not, WARNING for should / should not. Each finding names the Part 11 requirement
identifiers it checks (docs/reconciliation/part11/requirements.yaml); REQUIREMENTS below is
the table the requirement inventory reads. Findings that do not come from a Part 11
requirement name their basis instead (OTHER_BASIS): a definition of Part 11 or the MPD
schema (ERROR), or a plausibility check of this validator (WARNING).

A Trick-Mode Adaptation Set is an Adaptation Set with an EssentialProperty or
SupplementalProperty descriptor of the scheme http://dashif.org/guidelines/trickmode. A
Thumbnail Tile Adaptation Set is an Adaptation Set with an EssentialProperty descriptor of
the scheme http://dashif.org/guidelines/thumbnail_tile on one of its Representations or on
the Adaptation Set itself (the descriptor is required on each Representation, P11-R019). SegmentTemplate is inherited from Period to Adaptation Set to
Representation, the lower level winning; RepresentationBase attributes (@maxPlayoutRate,
@mimeType, @width, @height) are inherited from the Adaptation Set.
"""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Iterable

TRICKMODE = "http://dashif.org/guidelines/trickmode"
THUMBNAIL = "http://dashif.org/guidelines/thumbnail_tile"
THUMBNAIL_UNSPECIFIED = "http://dashif.org/thumbnail_tile"
IMAGE_MIME_TYPES = {"image/jpeg", "image/png"}
TILE_VALUE = re.compile(r"^([1-9][0-9]*)x([1-9][0-9]*)$")
JPEG_MAX = 65535

# Finding code -> Part 11 requirement identifiers it checks.
REQUIREMENTS = {
    "P11_TRICKMODE_VALUE_MISSING": ("P11-R004",),
    "P11_TRICKMODE_MAIN_UNKNOWN": ("P11-R004",),
    "P11_TRICKMODE_MAIN_IS_TRICKMODE": ("P11-R004",),
    "P11_TRICKMODE_MAX_PLAYOUT_RATE_MISSING": ("P11-R006",),
    "P11_TRICKMODE_LIVE_SEGMENT_DURATION": ("P11-R012",),
    "P11_THUMBNAIL_DESCRIPTOR_MISSING": ("P11-R019",),
    "P11_THUMBNAIL_TILE_VALUE_INVALID": ("P11-R020",),
    "P11_THUMBNAIL_MIME_TYPE": ("P11-R021",),
    "P11_THUMBNAIL_ADDRESSING": ("P11-R022",),
    "P11_THUMBNAIL_INITIALIZATION_PRESENT": ("P11-R023",),
    "P11_THUMBNAIL_SIZE_MISSING": ("P11-R024",),
}

# Finding code -> basis, for findings that do not check a Part 11 requirement.
DEFINITION = "Part 11 definition of a Thumbnail Tile Adaptation Set (terms)"
PLAUSIBILITY = "validator check, not a Part 11 requirement"
OTHER_BASIS = {
    "P11_MPD_NOT_PARSED": "MPD schema (well-formed XML)",
    "P11_THUMBNAIL_CONTENT_TYPE": DEFINITION,
    "P11_IMAGE_WITHOUT_THUMBNAIL_DESCRIPTOR": PLAUSIBILITY,
    "P11_THUMBNAIL_GRID_NOT_DIVISIBLE": PLAUSIBILITY,
    "P11_THUMBNAIL_JPEG_TOO_LARGE": PLAUSIBILITY,
    "P11_THUMBNAIL_SCHEME_UNSPECIFIED": PLAUSIBILITY,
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


def descriptors(element: ET.Element, scheme: str, names=("EssentialProperty", "SupplementalProperty")) -> list[ET.Element]:
    return [d for name in names for d in children(element, name) if (d.get("schemeIdUri") or "").strip() == scheme]


def inherited(levels: list[ET.Element], name: str) -> str | None:
    """A RepresentationBase attribute: the lowest level that has it wins."""
    for element in reversed(levels):
        if element.get(name) is not None:
            return element.get(name)
    return None


def segment_template(levels: list[ET.Element]) -> ET.Element | None:
    for element in reversed(levels):
        found = children(element, "SegmentTemplate")
        if found:
            return found[0]
    return None


def template_attr(levels: list[ET.Element], name: str) -> str | None:
    """SegmentTemplate attributes are merged over the levels, the lowest level winning."""
    for element in reversed(levels):
        for st in children(element, "SegmentTemplate"):
            if st.get(name) is not None:
                return st.get(name)
    return None


def nominal_segment_duration(levels: list[ET.Element]) -> Fraction | None:
    """Nominal Segment duration in seconds: SegmentTemplate@duration, or the first S@d of a SegmentTimeline."""
    timescale = Fraction(template_attr(levels, "timescale") or "1")
    duration = template_attr(levels, "duration")
    if duration is not None:
        try:
            return Fraction(duration) / timescale
        except (ValueError, ZeroDivisionError):
            return None
    for element in reversed(levels):
        for st in children(element, "SegmentTemplate"):
            for timeline in children(st, "SegmentTimeline"):
                s = children(timeline, "S")
                if s and s[0].get("d"):
                    try:
                        return Fraction(s[0].get("d")) / timescale
                    except (ValueError, ZeroDivisionError):
                        return None
    return None


def is_thumbnail(adaptation_set: ET.Element) -> bool:
    if descriptors(adaptation_set, THUMBNAIL, ("EssentialProperty",)):
        return True
    return any(descriptors(rep, THUMBNAIL, ("EssentialProperty",)) for rep in children(adaptation_set, "Representation"))


def validate_mpd(path: Path) -> list[Finding]:
    findings: list[Finding] = []

    def add(severity: str, code: str, message: str) -> None:
        findings.append(Finding(severity, code, message))

    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as error:
        return [Finding("ERROR", "P11_MPD_NOT_PARSED", f"The MPD is not well-formed XML: {error}.")]
    dynamic = (root.get("type") or "static") == "dynamic"

    for p_index, period in enumerate(children(root, "Period"), 1):
        sets = children(period, "AdaptationSet")
        trick = {id(a) for a in sets if descriptors(a, TRICKMODE)}
        by_id = {a.get("id"): a for a in sets if a.get("id") is not None}
        for a_index, adaptation_set in enumerate(sets, 1):
            label = f"Period[{p_index}]/AdaptationSet[{a_index}]"
            reps = children(adaptation_set, "Representation")

            # Trick-Mode Adaptation Sets.
            for descriptor in descriptors(adaptation_set, TRICKMODE):
                ids = (descriptor.get("value") or "").split()
                if not ids:
                    add("ERROR", "P11_TRICKMODE_VALUE_MISSING",
                        f"{label}: the {TRICKMODE} descriptor has no @value; it shall be the @id of the Main "
                        "Adaptation Set or a list of such @id values (P11-R004).")
                for main_id in ids:
                    main = by_id.get(main_id)
                    if main is None:
                        add("ERROR", "P11_TRICKMODE_MAIN_UNKNOWN",
                            f"{label}: the {TRICKMODE} descriptor names @id {main_id!r}, which is not the @id of an "
                            f"Adaptation Set of Period[{p_index}] (P11-R004).")
                    elif id(main) in trick:
                        add("ERROR", "P11_TRICKMODE_MAIN_IS_TRICKMODE",
                            f"{label}: the {TRICKMODE} descriptor names @id {main_id!r}, a Trick-Mode Adaptation Set; "
                            "the value names Main Adaptation Sets (P11-R004).")
                    elif dynamic:
                        main_reps = children(main, "Representation") or [None]
                        main_d = {nominal_segment_duration([period, main] + ([r] if r is not None else []))
                                  for r in main_reps} - {None}
                        for rep in reps or [None]:
                            d = nominal_segment_duration([period, adaptation_set] + ([rep] if rep is not None else []))
                            if d is None:
                                continue
                            for md in main_d:
                                if md <= 0 or (d / md).denominator != 1:
                                    add("WARNING", "P11_TRICKMODE_LIVE_SEGMENT_DURATION",
                                        f"{label}: trick-mode Segment duration {float(d):g} s is not the Segment "
                                        f"duration {float(md):g} s of Main Adaptation Set {main_id!r} or an integer "
                                        "multiple of it (P11-R012).")
            if id(adaptation_set) in trick:
                for r_index, rep in enumerate(reps, 1):
                    if inherited([adaptation_set, rep], "maxPlayoutRate") is None:
                        add("WARNING", "P11_TRICKMODE_MAX_PLAYOUT_RATE_MISSING",
                            f"{label}/Representation[{r_index}]: a trick-mode Representation should signal "
                            "@maxPlayoutRate (P11-R006).")

            # Thumbnail Tile Adaptation Sets.
            if descriptors(adaptation_set, THUMBNAIL_UNSPECIFIED, ("EssentialProperty",)) or any(
                    descriptors(rep, THUMBNAIL_UNSPECIFIED, ("EssentialProperty",)) for rep in reps):
                add("WARNING", "P11_THUMBNAIL_SCHEME_UNSPECIFIED",
                    f"{label}: uses the scheme {THUMBNAIL_UNSPECIFIED}, which DASH-IF does not specify; use {THUMBNAIL}.")
            content_type = (adaptation_set.get("contentType") or "").strip()
            if not is_thumbnail(adaptation_set):
                if content_type == "image":
                    add("WARNING", "P11_IMAGE_WITHOUT_THUMBNAIL_DESCRIPTOR",
                        f"{label}: image Adaptation Set without the {THUMBNAIL} descriptor; Part 11 defines no other "
                        "image Adaptation Set.")
                continue
            if content_type != "image":
                add("ERROR", "P11_THUMBNAIL_CONTENT_TYPE",
                    f"{label}: a Thumbnail Tile Adaptation Set has @contentType 'image' (found {content_type or 'none'!r}).")
            on_set = descriptors(adaptation_set, THUMBNAIL, ("EssentialProperty",))
            missing = [i for i, rep in enumerate(reps, 1) if not descriptors(rep, THUMBNAIL, ("EssentialProperty",))]
            if missing:
                add("ERROR", "P11_THUMBNAIL_DESCRIPTOR_MISSING",
                    f"{label}: Representation(s) {', '.join(map(str, missing))} carry no {THUMBNAIL} EssentialProperty; "
                    "each Representation of a Thumbnail Tile Adaptation Set shall carry it (P11-R019)"
                    + (" (a descriptor on the Adaptation Set does not replace it)." if on_set else "."))
            for r_index, rep in enumerate(reps, 1):
                rlabel = f"{label}/Representation[{r_index}]"
                levels = [period, adaptation_set, rep]
                tiles = None
                for descriptor in (descriptors(rep, THUMBNAIL, ("EssentialProperty",)) or on_set):
                    m = TILE_VALUE.match((descriptor.get("value") or "").strip())
                    if not m:
                        add("ERROR", "P11_THUMBNAIL_TILE_VALUE_INVALID",
                            f"{rlabel}: {THUMBNAIL} @value {descriptor.get('value')!r} is not 'htilesxvtiles' with two "
                            "positive integers (P11-R020).")
                    else:
                        tiles = (int(m.group(1)), int(m.group(2)))
                mime = (inherited([adaptation_set, rep], "mimeType") or "").strip()
                if mime not in IMAGE_MIME_TYPES:
                    add("ERROR", "P11_THUMBNAIL_MIME_TYPE",
                        f"{rlabel}: @mimeType {mime or 'none'!r}; it shall be image/jpeg or image/png (P11-R021).")
                st = segment_template(levels)
                media = template_attr(levels, "media") or ""
                timeline = st is not None and any(children(s, "SegmentTimeline")
                                                    for lvl in levels for s in children(lvl, "SegmentTemplate"))
                if (st is None or "$Number" not in media or "$Time" in media
                        or template_attr(levels, "duration") is None or timeline
                        or any(children(lvl, "SegmentBase") or children(lvl, "SegmentList") for lvl in levels)):
                    add("ERROR", "P11_THUMBNAIL_ADDRESSING",
                        f"{rlabel}: tiles shall be addressed with a SegmentTemplate with $Number$ and @duration, "
                        "without SegmentTimeline and $Time$ (P11-R022).")
                if template_attr(levels, "initialization") is not None or any(
                        children(s, "Initialization") for lvl in levels for s in children(lvl, "SegmentTemplate")):
                    add("ERROR", "P11_THUMBNAIL_INITIALIZATION_PRESENT",
                        f"{rlabel}: a Thumbnail Tile Adaptation Set has no Initialization Segment; "
                        "SegmentTemplate@initialization and Initialization shall not be present (P11-R023).")
                width, height = inherited([adaptation_set, rep], "width"), inherited([adaptation_set, rep], "height")
                if width is None or height is None:
                    add("ERROR", "P11_THUMBNAIL_SIZE_MISSING",
                        f"{rlabel}: @width and @height shall be present (P11-R024).")
                elif width.isdigit() and height.isdigit():
                    w, h = int(width), int(height)
                    if tiles and (w % tiles[0] or h % tiles[1]):
                        add("WARNING", "P11_THUMBNAIL_GRID_NOT_DIVISIBLE",
                            f"{rlabel}: {w}x{h} is not divisible into {tiles[0]}x{tiles[1]} thumbnails of whole pixels.")
                    if mime == "image/jpeg" and (w > JPEG_MAX or h > JPEG_MAX):
                        add("WARNING", "P11_THUMBNAIL_JPEG_TOO_LARGE",
                            f"{rlabel}: {w}x{h} exceeds the largest JPEG image dimension of {JPEG_MAX} pixels.")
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
