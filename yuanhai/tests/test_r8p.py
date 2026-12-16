# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import paipan, shishen_profile, luck_change, officer_retention, tuiyan


class TestOfficerRetention(unittest.TestCase):
    def setup_data(self, dayun="庚申", year="辛酉"):
        chart = paipan.build_chart_from_pillars(["戊子", "辛酉", "甲寅", "庚午"])
        prof = shishen_profile.build_profile(chart)
        r = luck_change.inspect(chart, prof, dayun, year)
        return prof["positions"], r

    def test_branches(self):
        _, r = self.setup_data()
        q = r["官杀去留后重见"]
        self.assertIsNone(q["条件选路"])
        a, b = q["条件分支"]
        self.assertEqual(a["阶段"][0]["透干重见"][0]["干"], "庚")
        self.assertFalse(a["阶段"][1]["透干重见"])
        self.assertEqual(b["阶段"][1]["透干重见"][0]["干"], "辛")
        self.assertEqual(q["实际裁决"], "欠定")

    def test_explicit_assumption(self):
        p, r = self.setup_data()
        for name, god in (("留官去杀", "偏官"), ("留杀去官", "正官")):
            q = officer_retention.inspect(p, r["阶段"], name)
            self.assertEqual(q["条件选路"]["去"], god)
            self.assertEqual(q["实际裁决"], "欠定")

    def test_hidden_and_absent_phase(self):
        _, r = self.setup_data("戊申", None)
        a = r["官杀去留后重见"]["条件分支"][0]
        self.assertEqual(len(a["阶段"]), 1)
        self.assertFalse(a["阶段"][0]["透干重见"])
        self.assertEqual(a["阶段"][0]["藏干重见"][0]["干"], "庚")

    def test_not_mixed(self):
        q = officer_retention.inspect({"正官": [{"stem": "辛"}]}, [], "留官去杀")
        self.assertFalse(q["条件分支"])
        self.assertIsNone(q["条件选路"])

    def test_chain(self):
        r = tuiyan.build_chain(["戊子", "辛酉", "甲寅", "庚午"],
                               dayun_ganzhi="庚申", liunian_ganzhi="辛酉")
        s = next(x for x in r["chain"] if x["step"] == "岁运引动")
        self.assertTrue(s["finding"]["兴亡条件"]["官杀去留后重见"]["条件分支"])
        self.assertTrue(any(x["passage_id"] == "YH-P-072" for x in s["basis"]))


if __name__ == "__main__":
    unittest.main()
