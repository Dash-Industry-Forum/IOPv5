#!/usr/bin/env python3
"""Unit tests of the shared effective @availabilityTimeOffset computation (tools/validation/availability_offset.py).

Part 2 #availability-time-offset (revision 0.7), editor decision ED-12 supplement D5 (2026-12-26):
availability time offsets are additive, not overwritten. The tests follow cases 1 to 7 of the decision:
one offset; several additive offsets; alternative BaseURL paths; segment information inheritance; zero and
boundary values; addition against overwrite; availability window and client request times.

Usage:
    python tests/test_availability_offset.py
"""
from __future__ import annotations

import math
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools" / "validation"))
import availability_offset as ao  # noqa: E402

NS = "urn:mpeg:dash:schema:mpd:2011"


def mpd(period_body: str, mpd_body: str = "") -> tuple[ET.Element, ET.Element, ET.Element, list[ET.Element]]:
    text = (f'<MPD xmlns="{NS}" type="dynamic">{mpd_body}<Period id="p0">{period_body}</Period></MPD>')
    root = ET.fromstring(text)
    period = root.find(f"{{{NS}}}Period")
    adaptation_set = period.find(f"{{{NS}}}AdaptationSet")
    reps = adaptation_set.findall(f"{{{NS}}}Representation")
    return root, period, adaptation_set, reps


def paths(xml_period: str, xml_mpd: str = "", rep: int = 0) -> list[ao.DeliveryPath]:
    root, period, adaptation_set, reps = mpd(xml_period, xml_mpd)
    return ao.delivery_paths(root, period, adaptation_set, reps[rep] if reps else None)


def st(attributes: str = "") -> str:
    return f'<SegmentTemplate media="$Number$.m4s" duration="2" {attributes}/>'


class Parsing(unittest.TestCase):
    def test_values(self):
        self.assertEqual(ao.parse_offset("1.5"), 1.5)
        self.assertEqual(ao.parse_offset(" INF "), math.inf)
        self.assertEqual(ao.parse_offset("0"), 0.0)
        self.assertIsNone(ao.parse_offset(None))
        self.assertIsNone(ao.parse_offset("soon"))
        self.assertIsNone(ao.parse_offset("inf"))  # xs:double spells it INF
        self.assertEqual(ao.parse_boolean(" false "), False)
        self.assertEqual(ao.parse_boolean("1"), True)
        self.assertIsNone(ao.parse_boolean("FALSE"))

    def test_total(self):
        self.assertEqual(ao.total([1.0, None, 0.5]), 1.5)
        self.assertEqual(ao.total([1.0, math.inf]), math.inf)
        self.assertEqual(ao.total([]), 0.0)
        self.assertEqual(ao.total([0.1, 0.2]), 0.3)  # rounded to microseconds


class Case1OneOffset(unittest.TestCase):
    def test_segment_template(self):
        (p,) = paths(f'<AdaptationSet>{st("availabilityTimeOffset='2'")}'
                     '<Representation id="v1"/></AdaptationSet>')
        self.assertEqual(p.offset, 2.0)
        self.assertTrue(p.settled)
        self.assertEqual(p.readings[ao.OVERWRITE], 2.0)

    def test_baseurl(self):
        (p,) = paths(f'<AdaptationSet><BaseURL availabilityTimeOffset="1.5">https://ll.example.com/</BaseURL>'
                     f'{st("")}<Representation id="v1"/></AdaptationSet>')
        self.assertEqual(p.offset, 1.5)
        self.assertTrue(p.settled)

    def test_none(self):
        (p,) = paths(f'<AdaptationSet>{st("")}<Representation id="v1"/></AdaptationSet>')
        self.assertEqual(p.offset, 0.0)
        self.assertEqual(p.contributions, [])
        self.assertIs(p.complete, True)


class Case2Additive(unittest.TestCase):
    def test_segment_information_and_baseurl(self):
        (p,) = paths(f'<BaseURL availabilityTimeOffset="0.5">https://cdn.example.com/</BaseURL>'
                     f'<AdaptationSet>{st("availabilityTimeOffset='1.0'")}<Representation id="v1"/>'
                     '</AdaptationSet>')
        self.assertEqual(p.offset, 1.5)
        self.assertEqual(len(p.contributions), 2)
        self.assertTrue(p.settled)  # one segment information value and one BaseURL value: all readings add them
        self.assertEqual(p.readings[ao.OVERWRITE], 1.0)

    def test_relative_baseurls_on_two_levels(self):
        (p,) = paths(f'<BaseURL availabilityTimeOffset="0.25">ll/</BaseURL>'
                     f'<AdaptationSet>{st("")}<Representation id="v1"/></AdaptationSet>',
                     '<BaseURL availabilityTimeOffset="0.5">https://cdn.example.com/</BaseURL>')
        self.assertEqual(p.offset, 0.75)  # both BaseURL elements resolve the URL
        self.assertEqual(p.readings[ao.BASE_LOWEST], 0.25)
        self.assertFalse(p.settled)  # V-56: whether BaseURL levels add

    def test_absolute_baseurl_stops_resolution(self):
        (p,) = paths(f'<BaseURL availabilityTimeOffset="0.25">https://ll.example.com/</BaseURL>'
                     f'<AdaptationSet>{st("")}<Representation id="v1"/></AdaptationSet>',
                     '<BaseURL availabilityTimeOffset="0.5">https://cdn.example.com/</BaseURL>')
        self.assertEqual(p.offset, 0.25)  # the MPD-level BaseURL is not used for this URL
        self.assertEqual(p.readings[ao.BASE_ALL_LEVELS], 0.75)
        self.assertEqual(len(p.used), 1)


class Case2RepeatedBaseURL(unittest.TestCase):
    def test_equal_baseurl_values_on_two_levels_add(self):
        # BaseURL elements are not inherited: the same value on two levels of one path is added (1 + 1 = 2 s).
        (p,) = paths('<AdaptationSet><BaseURL availabilityTimeOffset="1">https://ll.example.com/</BaseURL>'
                     f'{st("")}<Representation id="v1"><BaseURL availabilityTimeOffset="1">v1/</BaseURL>'
                     '</Representation></AdaptationSet>')
        self.assertEqual(p.offset, 2.0)
        self.assertEqual(p.readings[ao.BASE_LOWEST], 1.0)


class CandidateReadings(unittest.TestCase):
    def test_all_combinations(self):
        # V-56 (a), (b), (c), V-57 (a), (b): two answers each; V-58: three answers.
        self.assertEqual(len(ao.CANDIDATE_READINGS), 96)
        self.assertEqual(len(set(ao.CANDIDATE_READINGS)), 96)
        self.assertEqual(ao.CANDIDATE_READINGS[0], ao.WORKING)
        for name in (ao.SI_SUM, ao.BASE_LOWEST, ao.BASE_ALL_LEVELS, ao.INF_FINITE, ao.ZERO_ABSENT,
                     ao.ATC_OFFSET_ELEMENT, ao.ATC_ANY_FALSE):
            self.assertIn(name, ao.CANDIDATE_READINGS)
        # MPD: absolute BaseURL 2; Adaptation Set: relative BaseURL 0, SegmentTemplate 1; Representation:
        # SegmentTemplate 0. Segment information added and lowest BaseURL only: 1 + 0 + 0 = 1.
        (p,) = paths(f'<AdaptationSet><BaseURL availabilityTimeOffset="0">ll/</BaseURL>{st("availabilityTimeOffset='1'")}'
                     f'<Representation id="v1">{st("availabilityTimeOffset='0'")}</Representation></AdaptationSet>',
                     '<BaseURL availabilityTimeOffset="2">https://cdn.example.com/</BaseURL>')
        self.assertEqual(p.offset, 2.0)
        self.assertEqual(p.readings[f"{ao.SI_SUM}+{ao.BASE_LOWEST}"], 1.0)
        self.assertIn(1.0, p.candidates())
        self.assertFalse(p.settled)


class Case3AlternativePaths(unittest.TestCase):
    def test_alternatives_are_not_combined(self):
        ps = paths('<AdaptationSet><BaseURL>https://cdn.example.com/</BaseURL>'
                   '<BaseURL availabilityTimeOffset="1.5">https://ll.example.com/</BaseURL>'
                   f'{st("")}<Representation id="v1"/></AdaptationSet>')
        self.assertEqual(sorted(p.offset for p in ps), [0.0, 1.5])
        self.assertTrue(all(p.settled for p in ps))

    def test_paths_multiply_over_levels(self):
        ps = paths('<BaseURL>a/</BaseURL><BaseURL availabilityTimeOffset="1">b/</BaseURL>'
                   '<AdaptationSet><BaseURL>x/</BaseURL><BaseURL availabilityTimeOffset="0.5">y/</BaseURL>'
                   f'{st("")}<Representation id="v1"/></AdaptationSet>')
        self.assertEqual(sorted(p.offset for p in ps), [0.0, 0.5, 1.0, 1.5])


class Case4Inheritance(unittest.TestCase):
    def test_lower_level_replaces(self):
        (p,) = paths(f'{st("availabilityTimeOffset='2'")}<AdaptationSet>'
                     f'{st("availabilityTimeOffset='1'")}<Representation id="v1"/></AdaptationSet>')
        self.assertEqual(p.offset, 1.0)
        self.assertEqual(p.readings[ao.SI_SUM], 3.0)
        self.assertFalse(p.settled)  # V-56: inheritance or addition within the segment information

    def test_repeated_inherited_value_not_double_counted(self):
        root, period, adaptation_set, reps = mpd(
            f'<AdaptationSet>{st("availabilityTimeOffset='2'")}'
            f'<Representation id="v1">{st("availabilityTimeOffset='2'")}</Representation>'
            '<Representation id="v2"/></AdaptationSet>')
        groups = [ao.delivery_paths(root, period, adaptation_set, r) for r in reps]
        self.assertEqual([g[0].offset for g in groups], [2.0, 2.0])
        self.assertEqual(groups[0][0].readings[ao.SI_SUM], 4.0)
        self.assertEqual(ao.differs(groups), (False, False))

    def test_inherited_completeness(self):
        (p,) = paths(f'<AdaptationSet>{st("availabilityTimeOffset='1' availabilityTimeComplete='false'")}'
                     '<Representation id="v1"/></AdaptationSet>')
        self.assertIs(p.complete, False)


class Case5Boundaries(unittest.TestCase):
    def test_explicit_zero_replaces_inherited_value(self):
        (p,) = paths(f'<AdaptationSet>{st("availabilityTimeOffset='1.5'")}'
                     f'<Representation id="v1">{st("availabilityTimeOffset='0'")}</Representation>'
                     '</AdaptationSet>')
        self.assertEqual(p.offset, 0.0)
        self.assertEqual(p.readings[ao.SI_SUM], 1.5)

    def test_zero_baseurl_adds_nothing(self):
        (p,) = paths('<AdaptationSet><BaseURL availabilityTimeOffset="0">https://ll.example.com/</BaseURL>'
                     f'{st("availabilityTimeOffset='1' availabilityTimeComplete='false'")}'
                     '<Representation id="v1"/></AdaptationSet>')
        self.assertEqual(p.offset, 1.0)
        self.assertEqual(p.readings[ao.OVERWRITE], 0.0)
        self.assertEqual(p.candidates(), {1.0})  # the offset is the same under every reading
        # V-58: the BaseURL gives the offset (0) without @availabilityTimeComplete, so the completeness of the
        # element that gives the offset is true, not the false of the SegmentTemplate.
        self.assertIs(p.complete, False)
        self.assertIs(p.completes[ao.ATC_OFFSET_ELEMENT], True)
        self.assertFalse(p.settled)

    def test_inf(self):
        (p,) = paths(f'<BaseURL availabilityTimeOffset="INF">https://ads.example.com/</BaseURL>'
                     f'<AdaptationSet>{st("availabilityTimeOffset='1'")}<Representation id="v1"/>'
                     '</AdaptationSet>')
        self.assertEqual(p.offset, math.inf)
        self.assertEqual(ao.adjusted_availability_start(100.0, p.offset), -math.inf)
        self.assertEqual(ao.availability_window(100.0, p.offset, 30.0), (70.0, math.inf))

    def test_invalid_value_contributes_nothing(self):
        (p,) = paths(f'<AdaptationSet>{st("availabilityTimeOffset='soon'")}<Representation id="v1"/>'
                     '</AdaptationSet>')
        self.assertEqual(p.offset, 0.0)

    def test_adaptation_set_without_representation(self):
        (p,) = paths(f'<AdaptationSet>{st("availabilityTimeOffset='1'")}</AdaptationSet>')
        self.assertEqual(p.offset, 1.0)


class Case6AdditionAgainstOverwrite(unittest.TestCase):
    def test_low_latency_bound(self):
        # P4-R260: 0 < ATO < maximum Segment duration (2 s). Addition: 2.25 s (outside); overwrite: 0.75 s.
        (p,) = paths('<AdaptationSet><BaseURL availabilityTimeOffset="0.75">https://ll.example.com/</BaseURL>'
                     f'{st("availabilityTimeOffset='1.5'")}<Representation id="v1"/></AdaptationSet>')
        self.assertEqual(p.offset, 2.25)
        self.assertEqual(p.readings[ao.OVERWRITE], 0.75)
        self.assertTrue(p.settled)

    def test_same_window_only_under_addition(self):
        root, period, adaptation_set, reps = mpd(
            '<BaseURL availabilityTimeOffset="0.5">https://cdn.example.com/</BaseURL>'
            f'<AdaptationSet>{st("availabilityTimeOffset='1.5'")}'
            '<Representation id="v1"/>'
            '<Representation id="v2"><BaseURL availabilityTimeOffset="0.5">https://ll.example.com/</BaseURL>'
            '</Representation></AdaptationSet>')
        groups = [ao.delivery_paths(root, period, adaptation_set, r) for r in reps]
        self.assertEqual([g[0].offset for g in groups], [2.0, 2.0])
        self.assertEqual([g[0].readings[ao.OVERWRITE] for g in groups], [1.5, 0.5])
        self.assertEqual(ao.differs(groups), (False, False))


class Case7Timing(unittest.TestCase):
    def test_window_and_request_times(self):
        # A 2 s Segment ends at 100 s; effective offset 1.5 s (1.0 + 0.5).
        self.assertEqual(ao.adjusted_availability_start(100.0, 1.5), 98.5)
        self.assertEqual(ao.availability_window(100.0, 1.5, 30.0), (70.0, 101.5))
        self.assertEqual(ao.availability_window(100.0, 0.0, None, availability_start=10.0), (10.0, 100.0))
        self.assertEqual(ao.earliest_request_time(100.0, 2.0, 1.5), 98.5)

    def test_short_segment(self):
        # P4-R278: a 1 s Segment with a 1.5 s offset is not requested before its start (99 s).
        self.assertEqual(ao.earliest_request_time(100.0, 1.0, 1.5), 99.0)
        self.assertEqual(ao.earliest_request_time(100.0, 1.0, math.inf), 99.0)



class IsoPendingAlternatives(unittest.TestCase):
    """V-57 and V-58 alternatives in the candidate readings (review of the merged D5 work)."""

    def test_inf_does_not_absorb(self):
        (p,) = paths(f'<BaseURL availabilityTimeOffset="INF">https://ads.example.com/</BaseURL>'
                     f'<AdaptationSet>{st("availabilityTimeOffset='1'")}<Representation id="v1"/>'
                     '</AdaptationSet>')
        self.assertEqual(p.offset, math.inf)
        self.assertEqual(p.readings[ao.INF_FINITE], 1.0)
        self.assertFalse(p.settled)

    def test_inf_alone_is_inf_in_every_reading(self):
        (p,) = paths(f'<AdaptationSet>{st("availabilityTimeOffset='INF' availabilityTimeComplete='false'")}'
                     '<Representation id="v1"/></AdaptationSet>')
        self.assertEqual(p.candidate_values(), {(math.inf, False)})

    def test_zero_absent(self):
        (p,) = paths(f'<AdaptationSet>{st("availabilityTimeOffset='1.5'")}'
                     f'<Representation id="v1">{st("availabilityTimeOffset='0'")}</Representation>'
                     '</AdaptationSet>')
        self.assertEqual(p.offset, 0.0)
        self.assertEqual(p.readings[ao.ZERO_ABSENT], 1.5)

    def test_completeness_readings(self):
        # Vector ato-c3-path-inf-complete-false: the SegmentTemplate of the Adaptation Set gives 1.5 s and false,
        # the Representation SegmentTemplate gives 0; on the INF path the BaseURL gives INF.
        ps = paths('<AdaptationSet><BaseURL>https://cdn.example.com/</BaseURL>'
                   '<BaseURL availabilityTimeOffset="INF">https://prepared.example.com/</BaseURL>'
                   f'{st("availabilityTimeOffset='1.5' availabilityTimeComplete='false'")}'
                   f'<Representation id="v1">{st("availabilityTimeOffset='0'")}</Representation></AdaptationSet>')
        regular, prepared = sorted(ps, key=lambda p: p.offset)
        for p in (regular, prepared):
            self.assertIs(p.complete, False)
            self.assertIs(p.completes[ao.ATC_OFFSET_ELEMENT], True)
            self.assertIs(p.completes[ao.ATC_ANY_FALSE], False)
        self.assertEqual(prepared.offset, math.inf)
        self.assertIn((math.inf, True), prepared.candidate_values())

    def test_any_false_on_a_baseurl(self):
        # dashcheck PR #28: without completeness on the segment information, false on any BaseURL of the path wins.
        (p,) = paths('<BaseURL availabilityTimeOffset="1" availabilityTimeComplete="false">https://ll.example.com/</BaseURL>'
                     '<AdaptationSet><BaseURL availabilityTimeOffset="0.5" availabilityTimeComplete="true">v/</BaseURL>'
                     f'{st("")}<Representation id="v1"/></AdaptationSet>')
        self.assertIs(p.complete, True)
        self.assertIs(p.completes[ao.ATC_ANY_FALSE], False)


class PerPathComparison(unittest.TestCase):
    """differs() compares the values of each delivery path, not the unordered set of a Representation."""

    @staticmethod
    def path(key, offset):
        return ao.DeliveryPath((key,), (key,), [], {r: offset for r in ao.CANDIDATE_READINGS},
                               {r: True for r in ao.CANDIDATE_READINGS}, [], (key,))

    def test_swapped_values_differ(self):
        x, y = ET.Element("BaseURL"), ET.Element("BaseURL")
        first = [self.path(x, 1.0), self.path(y, 2.0)]
        second = [self.path(x, 2.0), self.path(y, 1.0)]
        self.assertEqual(ao.path_values(first), ao.path_values(second))  # the same values taken together
        self.assertEqual(ao.differs([first, second]), (True, True))
        self.assertEqual(ao.differs([first, [self.path(x, 1.0), self.path(y, 2.0)]]), (False, False))

    def test_vector_per_path_differs(self):
        # Vector ato-c3-per-path-differs: the same set {1, 2} for both Representations, but on the path through
        # b.example.com v2 can also have 1 s through its absolute Representation BaseURL.
        root, period, adaptation_set, reps = mpd(
            '<AdaptationSet><BaseURL availabilityTimeOffset="1">https://a.example.com/</BaseURL>'
            f'<BaseURL availabilityTimeOffset="2">https://b.example.com/</BaseURL>{st("")}'
            '<Representation id="v1"/><Representation id="v2"><BaseURL>v2/</BaseURL>'
            '<BaseURL availabilityTimeOffset="1">https://c.example.com/</BaseURL></Representation></AdaptationSet>')
        groups = [ao.delivery_paths(root, period, adaptation_set, r) for r in reps]
        self.assertEqual(ao.path_values(groups[0]), ao.path_values(groups[1]))
        self.assertEqual(ao.differs(groups), (True, True))


if __name__ == "__main__":
    unittest.main(verbosity=1)
