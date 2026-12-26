#!/usr/bin/env python3
"""Effective @availabilityTimeOffset per delivery path, shared by the Part 2 and Part 4 validators.

Part 2 #availability-time-offset (revision 0.7), editor decision ED-12 supplement D5 (2026-12-26):
availability time offsets are additive, not overwritten. The working reading of Part 2 is computed
here once, and every check of the Part 2 and Part 4 validators that uses an effective offset takes
it from this module.

Working reading (Part 2 #availability-time-offset):

1. Segment information contribution: the @availabilityTimeOffset of the segment information in
   effect for the Representation (SegmentBase, SegmentTemplate, SegmentList on the Period,
   Adaptation Set and Representation levels), that is, the value on the lowest level that gives it.
   This is ordinary inheritance: a value given again on a lower level, equal or different, also 0,
   replaces the inherited value and is not added to it. 0 if no level gives it.
2. Delivery path: one BaseURL chosen out of the alternatives on each level (MPD, Period, Adaptation
   Set, Representation) that has BaseURL elements. Choosing one alternative is a choice of path, not
   a combination: the BaseURL elements not chosen do not contribute.
3. BaseURL contribution: the sum of the @availabilityTimeOffset values of the BaseURL elements of the
   path that are processed in determining the Segment URL: from the lowest level up to and including
   the first absolute BaseURL (a BaseURL above an absolute one is not used to resolve the URL).
4. Effective offset = segment information contribution + BaseURL contribution; INF if a contribution
   is INF. An absent value contributes 0.

The details of steps 1, 3 and 4 that rest on ISO/IEC 23009-1 text not yet read are ISO-pending
(Part 2 notes V-55 to V-58). For them the module also evaluates the alternative readings in
CANDIDATE_READINGS; a check reports a finding as settled only if it holds under every candidate, and
as dependent on the unverified reading otherwise (Part 12 holds such checks experimental). The
overwrite reading (one value, the lowest element wins), which decision D5 rejects, is computed for the
regression vectors and reports only; it is never used by a check.

The effective @availabilityTimeComplete of a path is the value of the lowest-level element of the
path that gives it (at one level, a BaseURL after the segment information), as xs:boolean; true if no
element gives it (working reading, V-58).
"""
from __future__ import annotations

import itertools
import math
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

SEGMENT_INFO = ("SegmentBase", "SegmentTemplate", "SegmentList")
WORKING = "working"
SI_SUM = "si-sum"                    # V-56: segment information values of all levels added (IOP v4.3 wording)
BASE_LOWEST = "base-lowest"          # V-56: only the lowest BaseURL of the path that gives a value counts
BASE_ALL_LEVELS = "base-all-levels"  # V-56: BaseURL values above an absolute BaseURL also count
OVERWRITE = "overwrite"              # rejected by D5: one value, the lowest element of the path wins
# The three V-56 questions are independent; the candidate readings are all eight combinations of
# (segment information: inherit | add) x (BaseURL levels: add | lowest only) x (BaseURL above an absolute
# BaseURL: not counted | counted). The working reading is (inherit, add, not counted). V-55 (addition of the
# BaseURL value to the segment information value) is the editor's decision and holds in every candidate;
# V-57 (INF absorbing) and V-58 (completeness) follow the working reading only.
_SI = ("inherit", "add")
_BASE = ("add", "lowest")
_ABOVE = ("used", "all")
_NAMES = {("inherit", "add", "used"): WORKING, ("add", "add", "used"): SI_SUM,
          ("inherit", "lowest", "used"): BASE_LOWEST, ("inherit", "add", "all"): BASE_ALL_LEVELS}
CANDIDATE_READINGS = tuple(_NAMES.get(c, "+".join(c)) for c in itertools.product(_SI, _BASE, _ABOVE))
ABSOLUTE_URL = re.compile(r"^(?:[A-Za-z][A-Za-z0-9+.\-]*:|//)")


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1] if "}" in tag else tag


def children(element: ET.Element | None, name: str) -> list[ET.Element]:
    if element is None:
        return []
    return [child for child in list(element) if local_name(child.tag) == name]


def parse_offset(value: str | None) -> float | None:
    """@availabilityTimeOffset in seconds: INF as infinity; None if absent or not a number."""
    if value is None:
        return None
    text = value.strip()
    if text == "INF":
        return math.inf
    try:
        number = float(text)
    except ValueError:
        return None
    return number if math.isfinite(number) else None


def parse_boolean(value: str | None) -> bool | None:
    """xs:boolean: true/1, false/0 (surrounding white space ignored); None if absent or invalid."""
    if value is None:
        return None
    text = value.strip()
    return True if text in ("true", "1") else False if text in ("false", "0") else None


def total(values) -> float:
    """Sum of offsets; INF if any is INF (an absent value contributes 0)."""
    out = 0.0
    for v in values:
        if v is None:
            continue
        if v == math.inf:
            return math.inf
        out += v
    return round(out, 6)


def fmt(value: float) -> str:
    """An offset for messages: INF or the number in seconds."""
    return "INF" if value == math.inf else f"{value:g}"


def is_absolute(base: ET.Element) -> bool:
    return bool(ABSOLUTE_URL.match((base.text or "").strip()))


@dataclass
class DeliveryPath:
    """One delivery path of a Representation and its availability values."""
    bases: tuple[ET.Element, ...]        # the chosen BaseURL of every level that has any, outermost first
    used: tuple[ET.Element, ...]         # the BaseURL elements processed in resolving the URL
    segment_info: list[ET.Element]       # the segment information elements that apply, outermost first
    readings: dict[str, float] = field(default_factory=dict)
    complete: bool | None = True         # effective @availabilityTimeComplete (None: invalid value)
    contributions: list[tuple[ET.Element, float]] = field(default_factory=list)  # working reading

    @property
    def offset(self) -> float:
        return self.readings[WORKING]

    def candidates(self) -> set[float]:
        return {self.readings[r] for r in CANDIDATE_READINGS}

    @property
    def settled(self) -> bool:
        """True if every candidate reading gives the same effective offset."""
        return len(self.candidates()) == 1


def _levels(period, adaptation_set, representation) -> list[ET.Element]:
    return [e for e in (period, adaptation_set, representation) if e is not None]


def segment_information(period, adaptation_set, representation) -> list[ET.Element]:
    """The segment information elements that apply, from the Period to the Representation level."""
    return [e for level in _levels(period, adaptation_set, representation) for name in SEGMENT_INFO
            for e in children(level, name)]


def delivery_paths(root: ET.Element, period: ET.Element, adaptation_set: ET.Element,
                   representation: ET.Element | None) -> list[DeliveryPath]:
    """Every delivery path of a Representation (or of an Adaptation Set without Representation)."""
    chain = [root, *_levels(period, adaptation_set, representation)]
    per_level = [children(level, "BaseURL") for level in chain]
    info = segment_information(period, adaptation_set, representation)
    info_values = [(e, parse_offset(e.get("availabilityTimeOffset"))) for e in info
                   if e.get("availabilityTimeOffset") is not None]
    si_working = info_values[-1][1] if info_values else None
    out = []
    for chosen in itertools.product(*[bases for bases in per_level if bases]) or [()]:
        bases = tuple(chosen)
        used: list[ET.Element] = []
        for base in reversed(bases):
            used.insert(0, base)
            if is_absolute(base):
                break
        used_values = [(b, parse_offset(b.get("availabilityTimeOffset"))) for b in used
                       if b.get("availabilityTimeOffset") is not None]
        all_values = [(b, parse_offset(b.get("availabilityTimeOffset"))) for b in bases
                      if b.get("availabilityTimeOffset") is not None]
        readings = {}
        for si_mode, base_mode, above in itertools.product(_SI, _BASE, _ABOVE):
            si = [v for _, v in info_values] if si_mode == "add" else [si_working]
            values = [v for _, v in (used_values if above == "used" else all_values)]
            if base_mode == "lowest":
                values = values[-1:]
            readings[_NAMES.get((si_mode, base_mode, above), "+".join((si_mode, base_mode, above)))] = total(si + values)
        # Overwrite (rejected by D5): the lowest element of the path that gives a value; at one level a
        # BaseURL after the segment information.
        ordered = _ordered_elements(chain, info, used)
        giving = [e for e in ordered if e.get("availabilityTimeOffset") is not None]
        readings[OVERWRITE] = total([parse_offset(giving[-1].get("availabilityTimeOffset"))]) if giving else 0.0
        complete_text = None
        for element in ordered:
            complete_text = element.get("availabilityTimeComplete", complete_text)
        complete = True if complete_text is None else parse_boolean(complete_text)
        contributions = ([(info_values[-1][0], si_working)] if info_values and si_working is not None else []) + \
            [(b, v) for b, v in used_values if v is not None]
        out.append(DeliveryPath(bases, tuple(used), info, readings, complete, contributions))
    return out


def _ordered_elements(chain: list[ET.Element], info: list[ET.Element], used: list[ET.Element]) -> list[ET.Element]:
    """Segment information and used BaseURL elements of a path, outermost level first; at one level the
    segment information first, then the BaseURL."""
    out = []
    for level in chain:
        out += [e for e in list(level) if any(e is i for i in info)]
        out += [e for e in list(level) if any(e is b for b in used)]
    return out


def path_values(paths: list[DeliveryPath], reading: str = WORKING) -> set[tuple[float, bool | None]]:
    """The set of (effective offset, effective completeness) of the paths under one reading."""
    return {(p.readings[reading], p.complete) for p in paths}


def differs(groups: list[list[DeliveryPath]]) -> tuple[bool, bool]:
    """(differs under the working reading, differs under every candidate reading) for the paths of the
    Representations of one Adaptation Set (Part 2 P2-R169)."""
    by_reading = {r: len({frozenset(path_values(g, r)) for g in groups}) > 1 for r in CANDIDATE_READINGS}
    return by_reading[WORKING], all(by_reading.values())


def adjusted_availability_start(unadjusted: float, offset: float) -> float:
    """Adjusted Segment availability start time: the unadjusted time minus the effective offset
    (Part 2 #segment-availability-general); -inf for INF."""
    return -math.inf if offset == math.inf else unadjusted - offset


def availability_window(now: float, offset: float, time_shift_buffer_depth: float | None,
                        availability_start: float = 0.0) -> tuple[float, float]:
    """Availability window at wall-clock time `now` on the same time axis (Part 2
    #segment-availability-general): from now - MPD@timeShiftBufferDepth (or the effective
    availability start time without it) to now + effective offset."""
    start = availability_start if time_shift_buffer_depth is None else now - time_shift_buffer_depth
    return start, (math.inf if offset == math.inf else now + offset)


def earliest_request_time(unadjusted: float, duration: float, offset: float) -> float:
    """Earliest time at which a client requests a Media Segment (Part 4 P4-R278): its adjusted Segment
    availability start time, but not before the start of the Segment on the wall-clock timeline
    (unadjusted time minus its duration), so the offset is applied only up to the Segment duration."""
    return max(adjusted_availability_start(unadjusted, offset), unadjusted - duration)
