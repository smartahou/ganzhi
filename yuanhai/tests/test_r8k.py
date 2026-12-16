# -*- coding: utf-8 -*-
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import paipan, shishen_profile, bao_selection, tuiyan


class TestBaoSelection(unittest.TestCase):
    def inspect(self, gzs):
        chart = paipan.build_chart_from_pillars(gzs)
        return bao_selection.inspect(chart["pillars"][1], shishen_profile.build_profile(chart)["positions"])

    def test_month_officer(self):
        r = self.inspect(["戊子", "辛酉", "甲寅", "庚午"])
        a, = r["月令六格候选"]
        self.assertEqual((a["干"], a["六格类别"], a["透出柱位"]), ("辛", "官", ["月"]))
        self.assertEqual(a["后查"]["类别"], "财")
        self.assertTrue(any(p["stem"] == "戊" and p["position"] == "年" for p in a["后查"]["具体载体"]))
        self.assertEqual(a["后查"]["作用"], "待辨")
        self.assertIn("财的竞争对象", a)
        self.assertTrue(any(p["stem"] == "庚" for p in a["财的竞争对象"]["杀载体"]))

    def test_month_wealth(self):
        r = self.inspect(["庚申", "己未", "甲寅", "丙寅"])
        a = next(x for x in r["月令六格候选"] if x["干"] == "己")
        self.assertEqual(a["后查"]["类别"], "杀")
        self.assertTrue(any(p["stem"] == "庚" for p in a["后查"]["具体载体"]))
        self.assertTrue(any(x["十神"] == "劫财" for x in r["月藏非六格"]))

    def test_killer_and_print(self):
        r = self.inspect(["壬子", "庚申", "甲寅", "辛未"])
        by = {a["干"]: a for a in r["月令六格候选"]}
        self.assertEqual(by["庚"]["后查"]["类别"], "印")
        self.assertEqual(by["壬"]["后查"]["类别"], "官")
        self.assertEqual(by["戊"]["后查"]["类别"], "杀")
        self.assertTrue(all(a["后查"]["作用"] == "待辨" for a in by.values()))

    def test_not_global_anchor(self):
        r = self.inspect(["辛酉", "乙卯", "甲午", "戊辰"])
        self.assertFalse(r["月令六格候选"])
        self.assertEqual(r["月藏非六格"][0]["十神"], "劫财")

    def test_no_fabricated_follow_up(self):
        r = self.inspect(["壬子", "丙午", "甲寅", "丙寅"])
        a = next(a for a in r["月令六格候选"] if a["干"] == "丁")
        self.assertIsNone(a["后查"]["类别"])

    def test_scope_and_missing_carrier(self):
        r = self.inspect(["辛酉", "辛酉", "甲子", "乙亥"])
        a, = r["月令六格候选"]
        self.assertEqual(a["后查"]["具体载体"], [])
        self.assertEqual(a["后查"]["作用"], "待辨")
        self.assertNotIn("财的竞争对象", a)

    def test_chain(self):
        r = tuiyan.build_chain(["戊子", "辛酉", "甲寅", "庚午"])
        step = next(x for x in r["chain"] if x["step"] == "取格候选")
        self.assertEqual(step["finding"]["宝法后查"]["月令六格候选"][0]["后查"]["类别"], "财")
        self.assertTrue(any(b["passage_id"] == "YH-P-057" for b in step["basis"]))


if __name__ == "__main__":
    unittest.main()
