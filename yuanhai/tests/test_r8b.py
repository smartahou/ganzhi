# -*- coding: utf-8 -*-
"""R8b: known classical example and synthetic controls (not holdout)."""
import itertools
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import congrong, paipan, rules, zhuanwang


def presence(stems=0, hidden=0):
    return {"透干": stems, "合计": stems + hidden}


class TestJiaseChecks(unittest.TestCase):
    def test_hidden_wood_and_visible_water(self):
        obs, pending = zhuanwang.jiase_checks(presence(0, 2), presence(1, 2))
        self.assertIn("原文允许", obs[0]["判"])
        self.assertIn("仅见藏木", pending[0]["判"])
        self.assertIn("欠定", pending[0]["判"])

    def test_visible_wood(self):
        _, pending = zhuanwang.jiase_checks(presence(1, 2), presence(0, 2))
        self.assertIn("见木透干", pending[0]["判"])
        self.assertIn("救应", pending[0]["判"])

    def test_no_presence(self):
        obs, pending = zhuanwang.jiase_checks(presence(), presence())
        self.assertFalse(pending)
        self.assertIn("未见水财", obs[0]["判"])
        self.assertIn("未输入岁运", obs[1]["判"])

    def test_exhaustive_four_storage_branch_stems(self):
        for stems in itertools.product("甲乙丙丁戊己庚辛壬癸", repeat=3):
            wood = sum(s in "甲乙" for s in stems)
            water = sum(s in "壬癸" for s in stems)
            obs, pending = zhuanwang.jiase_checks(presence(wood, 2), presence(water, 2))
            self.assertIn("原文允许", obs[0]["判"])
            self.assertEqual(len(pending), 1)
            self.assertIn("见木透干" if wood else "仅见藏木", pending[0]["判"])


class TestJiaseIntegration(unittest.TestCase):
    def test_classical_case(self):
        chart = paipan.build_chart_from_pillars(["戊戌", "己未", "戊辰", "癸丑"])
        result = congrong.cong_ge(chart)
        self.assertTrue(any(z["格"] == "稼穑格" and z["成立"] for z in result["专旺候选"]))
        self.assertFalse(any(z["格"] == "稼穑格" for z in result["专旺破格项"]))
        self.assertIn("原文允许", result["专旺观察项"][0]["判"])
        self.assertIn("仅见藏木", result["专旺待辨项"][0]["判"])
        trace = rules.rule_cong_ge(chart)
        self.assertTrue(any(c["desc"].startswith("专旺待辨：稼穑格") for c in trace["checks"]))
        self.assertFalse(any(c["desc"].startswith("专旺破格：稼穑格") for c in trace["checks"]))

    def test_visible_wood_control(self):
        chart = paipan.build_chart_from_pillars(["甲戌", "辛未", "戊辰", "癸丑"])
        result = congrong.cong_ge(chart)
        self.assertIn("见木透干", result["专旺待辨项"][0]["判"])
        self.assertFalse(any(z["格"] == "稼穑格" for z in result["专旺破格项"]))

    def test_other_pattern_independent_path(self):
        chart = paipan.build_chart_from_pillars(["丙寅", "甲午", "丙戌", "庚寅"])
        result = congrong.cong_ge(chart)
        self.assertTrue(any(z["格"] == "炎上格" for z in result["专旺候选"]))
        self.assertFalse(result["专旺破格项"])
        self.assertTrue(any(z["项"] == "原局金" for z in result["专旺观察项"]))
        self.assertTrue(any(z["项"] == "身旺成势" for z in result["专旺待辨项"]))


if __name__ == "__main__":
    unittest.main()
