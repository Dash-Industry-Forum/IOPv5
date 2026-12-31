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

The effective @availabilityTimeComplete of a path is the value of the lowest-level element of the
path that gives it (at one level, a BaseURL after the segment information), as xs:boolean; true if no
element gives it (working reading, V-58).

The details of steps 1, 3 and 4 and of the completeness that rest on ISO/IEC 23009-1 text not yet read
are ISO-pending (Part 2 notes V-56 to V-58). For them the module also evaluates the alternative readings
in CANDIDATE_READINGS, every combination of the answers of V-56 (a), (b), (c), V-57 (a), (b) and V-58;
a check reports a finding as settled only if it holds under every candidate, and as dependent on the
unverified reading otherwise (Part 12 holds such checks experimental). V-55 (the BaseURL value is added
to the segment information value) is the editor's decision D5 and holds in every candidate. The
overwrite reading (one value, the lowest element wins), which decision D5 rejects, is computed for the
regression vectors and reports only; it is never used by a check.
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
INF_FINITE = "inf-finite"            # V-57 (a): INF does not absorb; the finite values given apply
ZERO_ABSENT = "zero-absent"          # V-57 (b): an explicit 0 is treated as absent (as dashcheck)
ATC_OFFSET_ELEMENT = "atc-offset-element"  # V-58: completeness of the lowest element that gives the offset
ATC_ANY_FALSE = "atc-any-false"      # V-58: segment information first, else false on any BaseURL wins (dashcheck PR #28)
OVERWRITE = "overwrite"              # rejected by D5: one value, the lowest element of the path wins
# The ISO-pending questions are independent; the candidate readings are all combinations of
# V-56 (a) segment information: inherit | add; (b) BaseURL levels: add | lowest only; (c) BaseURL above an
# absolute BaseURL: not counted | counted; V-57 (a) INF: absorbs | the finite values apply; (b) an explicit 0:
# replaces | is absent; V-58 completeness: lowest element that gives it | element that gives the offset |
# segment information first, else false on any BaseURL. The working reading is the first value of each.
# V-55 (addition of the BaseURL value to the segment information value) is the editor's decision D5 and holds
# in every candidate.
_SI = ("inherit", "add")
_BASE = ("add", "lowest")
_ABOVE = ("used", "all")
_INF = ("absorb", "finite")
_ZERO = ("replace", "absent")
_ATC = ("lowest", "offset-element", "any-false")
_DIMENSIONS = (_SI, _BASE, _ABOVE, _INF, _ZERO, _ATC)
_WORKING_KEY = tuple(d[0] for d in _DIMENSIONS)
_NAMED = {(0, "add"): SI_SUM, (1, "lowest"): BASE_LOWEST, (2, "all"): BASE_ALL_LEVELS, (3, "finite"): INF_FINITE,
          (4, "absent"): ZERO_ABSENT, (5, "offset-element"): ATC_OFFSET_ELEMENT, (5, "any-false"): ATC_ANY_FALSE}


def _name(key: tuple[str, ...]) -> str:
    """WORKING, a named single deviation from it, or the deviating answers joined by '+'."""
    deviations = [(i, v) for i, v in enumerate(key) if v != _WORKING_KEY[i]]
    if not deviations:
        return WORKING
    if len(deviations) == 1:
        return _NAMED[deviations[0]]
    return "+".join(_NAMED[d] for d in deviations)


_KEYS = tuple(itertools.product(*_DIMENSIONS))
CANDIDATE_READINGS = tuple(_name(k) for k in _KEYS)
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


def total(values, inf_absorbs: bool = True) -> float:
    """Sum of offsets; INF if any is INF (an absent value contributes 0). With inf_absorbs False (candidate
    reading of V-57 (a)), INF applies only if no finite value is given; otherwise the finite values are added."""
    given = [v for v in values if v is not None]
    if not inf_absorbs and any(v != math.inf for v in given):
        given = [v for v in given if v != math.inf]
    out = 0.0
    for v in given:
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
    readings: dict[str, float] = field(default_factory=dict)            # effective offset per reading
    completes: dict[str, bool | None] = field(default_factory=dict)     # effective completeness per reading
    contributions: list[tuple[ET.Element, float]] = field(default_factory=list)  # working reading, non-zero values
    key: tuple[ET.Element, ...] = ()     # the chosen BaseURL elements at and above the Adaptation Set level

    @property
    def offset(self) -> float:
        return self.readings[WORKING]

    @property
    def complete(self) -> bool | None:
        """Effective @availabilityTimeComplete, working reading (None: invalid value)."""
        return self.completes.get(WORKING, True)

    def candidates(self) -> set[float]:
        """The effective offsets of the candidate readings."""
        return {self.readings[r] for r in CANDIDATE_READINGS}

    def candidate_values(self) -> set[tuple[float, bool | None]]:
        """The (effective offset, effective completeness) pairs of the candidate readings."""
        return {(self.readings[r], self.completes[r]) for r in CANDIDATE_READINGS}

    @property
    def settled(self) -> bool:
        """True if every candidate reading gives the same effective offset and completeness."""
        return len(self.candidate_values()) == 1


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
    rep_bases = children(representation, "BaseURL")
    info = segment_information(period, adaptation_set, representation)
    info_values = [(e, parse_offset(e.get("availabilityTimeOffset"))) for e in info
                   if e.get("availabilityTimeOffset") is not None]
    si_working = info_values[-1][1] if info_values else None
    out = []
    for chosen in itertools.product(*[bases for bases in per_level if bases]) or [()]:
        bases = tuple(chosen)
        key = tuple(b for b in bases if not any(b is r for r in rep_bases))
        used: list[ET.Element] = []
        for base in reversed(bases):
            used.insert(0, base)
            if is_absolute(base):
                break
        used_values = [(b, parse_offset(b.get("availabilityTimeOffset"))) for b in used
                       if b.get("availabilityTimeOffset") is not None]
        all_values = [(b, parse_offset(b.get("availabilityTimeOffset"))) for b in bases
                      if b.get("availabilityTimeOffset") is not None]
        ordered = _ordered_elements(chain, info, used)
        completeness = _completeness(ordered, info, used)
        readings: dict[str, float] = {}
        completes: dict[str, bool | None] = {}
        for key_ in _KEYS:
            si_mode, base_mode, above, inf_mode, zero_mode, atc_mode = key_
            name = _name(key_)

            def given(pairs):
                return [v for _, v in pairs if not (zero_mode == "absent" and v == 0)]
            si_given = given(info_values)
            si = si_given if si_mode == "add" else si_given[-1:]
            values = given(used_values if above == "used" else all_values)
            if base_mode == "lowest":
                values = values[-1:]
            readings[name] = total(si + values, inf_absorbs=inf_mode == "absorb")
            completes[name] = completeness[atc_mode]
        # Overwrite (rejected by D5): the lowest element of the path that gives a value; at one level a
        # BaseURL after the segment information.
        giving = [e for e in ordered if e.get("availabilityTimeOffset") is not None]
        readings[OVERWRITE] = total([parse_offset(giving[-1].get("availabilityTimeOffset"))]) if giving else 0.0
        completes[OVERWRITE] = completeness["lowest"]
        contributions = [(e, v) for e, v in ([info_values[-1]] if info_values else []) + used_values
                         if v is not None and v != 0]
        out.append(DeliveryPath(bases, tuple(used), info, readings, completes, contributions, key))
    return out


def _boolean(text: str | None) -> bool | None:
    return True if text is None else parse_boolean(text)


def _completeness(ordered: list[ET.Element], info: list[ET.Element], used: list[ET.Element]) -> dict[str, bool | None]:
    """Effective @availabilityTimeComplete of a path under the candidate readings of V-58."""
    lowest = None
    for element in ordered:
        lowest = element.get("availabilityTimeComplete", lowest)
    giving = [e for e in ordered if e.get("availabilityTimeOffset") is not None]
    offset_element = giving[-1].get("availabilityTimeComplete") if giving else lowest
    si_text = None
    for element in info:
        si_text = element.get("availabilityTimeComplete", si_text)
    if si_text is not None:
        any_false = _boolean(si_text)
    else:
        base_values = [parse_boolean(b.get("availabilityTimeComplete")) for b in used
                       if b.get("availabilityTimeComplete") is not None]
        any_false = False if False in base_values else None if None in base_values else True
    return {"lowest": _boolean(lowest), "offset-element": _boolean(offset_element), "any-false": any_false}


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
    return {(p.readings[reading], p.completes[reading]) for p in paths}


def keyed_values(paths: list[DeliveryPath], reading: str = WORKING) -> frozenset:
    """Per delivery path key (the chosen BaseURL elements at and above the Adaptation Set level, shared by the
    Representations), the set of (effective offset, effective completeness) of the paths with that key."""
    by_key: dict[tuple, set] = {}
    for p in paths:
        by_key.setdefault(tuple(id(b) for b in p.key), set()).add((p.readings[reading], p.completes[reading]))
    return frozenset((k, frozenset(v)) for k, v in by_key.items())


def differs(groups: list[list[DeliveryPath]]) -> tuple[bool, bool]:
    """(differs under the working reading, differs under every candidate reading) for the paths of the
    Representations of one Adaptation Set (Part 2 P2-R169), compared for each delivery path."""
    by_reading = {r: len({keyed_values(g, r) for g in groups}) > 1 for r in CANDIDATE_READINGS}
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
