# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import paipan, shishen_profile, luck_change, tuiyan


class TestHiddenReveal(unittest.TestCase):
    def inspect(self, gzs, dayun=None, year=None):
        c = paipan.build_chart_from_pillars(gzs)
        p = shishen_profile.build_profile(c)
        return luck_change.inspect(c, p, dayun, year)["藏干运透"]["记录"]

    def test_hidden_wealth_reveals_against_print_candidate(self):
        rows = self.inspect(["甲辰", "丁卯", "丙寅", "甲午"], "庚申")
        # Replace with an actual hidden wealth stem: 辛 is absent in this chart;
        # no matching hidden carrier means no invented record.
        self.assertFalse(any(x["干"] == "庚" for x in rows))
        rows = self.inspect(["甲戌", "丁卯", "丙寅", "甲午"], "辛酉")
        r = next(x for x in rows if x["干"] == "辛")
        self.assertEqual(r["事实"], "原藏未透、现阶段透干")
        self.assertTrue(r["原文运透口径"])
        self.assertTrue(any(x["六格类别"] == "印" for x in r["忌物候选对象"]))
        self.assertIn("欠定", r["结论"])

    def test_already_visible(self):
        rows = self.inspect(["辛戌", "丁卯", "丙寅", "甲午"], "辛酉")
        r = next(x for x in rows if x["干"] == "辛")
        self.assertEqual(r["事实"], "原已透干而重见")
        self.assertFalse(r["原文运透口径"])

    def test_hidden_only_and_year_separate(self):
        rows = self.inspect(["甲戌", "丁卯", "丙寅", "甲午"], "己酉", "辛酉")
        rr = [x for x in rows if x["干"] == "辛"]
        self.assertEqual([x["事实"] for x in rr], ["同干仍藏，未构成透干", "原藏未透、现阶段透干"])
        self.assertTrue(all(not x["原文运透口径"] for x in rr))

    def test_day_stem_already_visible(self):
        rows = self.inspect(["甲戌", "丁卯", "丙寅", "甲午"], "丙午")
        r = next(x for x in rows if x["干"] == "丙")
        self.assertEqual(r["事实"], "原已透干而重见")
        self.assertFalse(r["原文运透口径"])

    def test_other_polarity_not_same_stem(self):
        rows = self.inspect(["甲戌", "丁卯", "丙寅", "甲午"], "庚午")
        self.assertFalse(any(x["干"] == "辛" for x in rows))

    def test_chain_and_no_luck(self):
        gzs = ["甲戌", "丁卯", "丙寅", "甲午"]
        self.assertEqual(self.inspect(gzs), [])
        c = tuiyan.build_chain(gzs, dayun_ganzhi="辛酉")
        s = next(x for x in c["chain"] if x["step"] == "岁运引动")
        self.assertTrue(s["finding"]["兴亡条件"]["藏干运透"]["记录"])


if __name__ == "__main__":
    unittest.main()
