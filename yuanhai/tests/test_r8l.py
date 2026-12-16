# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import paipan, shishen_profile, luck_change, tuiyan


class TestLuckChange(unittest.TestCase):
    def inspect(self, gzs, dayun=None, year=None):
        c = paipan.build_chart_from_pillars(gzs)
        p = shishen_profile.build_profile(c)
        return luck_change.inspect(c, p, dayun, year)

    def test_officer_mixed_phase(self):
        r = self.inspect(["戊子", "辛酉", "甲寅", "庚午"], "丁卯", "壬子")
        paths = {p["路径"]: p for p in r["变化路径"]}
        self.assertIn("伤官临官用", paths)
        self.assertIn("印护官", paths)
        self.assertEqual(paths["伤官临官用"]["新增来源"][0]["阶段"], "大运")
        self.assertTrue(any(p["阶段"] == "流年" for p in paths["印护官"]["新增来源"]))
        self.assertIn("欠定", paths["伤官临官用"]["效力"])

    def test_pure_killer_remedy(self):
        r = self.inspect(["庚申", "庚申", "甲寅", "壬申"], "丙午", "戊辰")
        paths = {p["路径"]: p for p in r["变化路径"]}
        self.assertTrue(paths["纯杀待制"]["原局同类条件"]["全藏口径纯杀"])
        self.assertTrue(paths["纯杀待制"]["原局同类条件"]["原局食伤"])
        self.assertIn("原局无有效制伏", paths["纯杀待制"]["仍须核实"])
        self.assertIn("财党杀", paths)
        self.assertIn("不判", r["时序限制"])

    def test_mixed_officer_not_pure(self):
        r = self.inspect(["戊子", "辛酉", "甲寅", "庚午"], "丙午", "戊辰")
        self.assertNotIn("纯杀待制", {p["路径"] for p in r["变化路径"]})

    def test_wealth_officer_arrival(self):
        r = self.inspect(["戊辰", "己未", "甲寅", "丙寅"], "辛酉")
        p = next(p for p in r["变化路径"] if p["路径"] == "财用逢官")
        self.assertTrue(p["原局同类条件"]["全藏口径无官杀"])
        self.assertTrue(all(not x["原局同神"] for s in p["新增来源"] for x in s["载体"]))

    def test_same_god_distinct_source(self):
        r = self.inspect(["壬子", "辛酉", "甲寅", "庚午"], "壬子", "癸亥")
        s = r["阶段"][0]
        self.assertTrue(s["载体"][0]["原局同干"])
        self.assertTrue(s["载体"][0]["原局同神"])
        self.assertEqual([x["阶段"] for x in r["阶段"]], ["大运", "流年"])

    def test_no_time_no_paths(self):
        r = self.inspect(["戊子", "辛酉", "甲寅", "庚午"])
        self.assertEqual(r["阶段"], [])
        self.assertEqual(r["变化路径"], [])

    def test_chain(self):
        r = tuiyan.build_chain(["戊子", "辛酉", "甲寅", "庚午"], dayun_ganzhi="丁卯", liunian_ganzhi="壬子")
        s = next(x for x in r["chain"] if x["step"] == "岁运引动")
        self.assertTrue(s["finding"]["兴亡条件"]["变化路径"])


if __name__ == "__main__":
    unittest.main()
