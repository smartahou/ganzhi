# -*- coding: utf-8 -*-
"""R8d: synthetic structural contrasts, not real natal cases or holdout."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import heju, paipan, tege, zhaqi


class TestR8dIntegration(unittest.TestCase):
    def candidate(self, pillars, name):
        chart = paipan.build_chart_from_pillars(pillars)
        candidates = tege.tege_profile(chart)["候选"]
        return chart, next(x for x in candidates if x["格"] == name)

    def test_all_three_exposed(self):
        _, c = self.candidate(["辛酉", "己丑", "甲寅", "癸酉"], "杂气财官格")
        self.assertEqual(c["状态"], "欠定")
        self.assertEqual({x["干"]: x["透出柱位"] for x in c["月库证据"]["月藏候选"]},
                         {"辛": ["年"], "己": ["月"], "癸": ["时"]})

    def test_print_only(self):
        chart, c = self.candidate(["庚申", "乙未", "丙午", "辛卯"], "杂气印绶线索")
        self.assertEqual(c["月库证据"]["范围"], "仅印")
        self.assertNotIn("杂气财官格", [x["格"] for x in tege.tege_profile(chart)["候选"]])

    def test_without_exposure(self):
        _, c = self.candidate(["甲子", "丁丑", "甲寅", "丙寅"], "杂气财官格")
        self.assertFalse(c["成立"])
        self.assertFalse(any(x["透出柱位"] for x in c["月库证据"]["月藏候选"]))

    def test_other_clash(self):
        _, c = self.candidate(["甲午", "丁丑", "甲子", "丙寅"], "杂气财官格")
        store = c["月库证据"]
        self.assertTrue(store["原局冲对"])
        self.assertFalse(store["月库原局冲对"])

    def test_natal_and_luck_clash(self):
        chart, c = self.candidate(["辛未", "己丑", "甲子", "癸酉"], "杂气财官格")
        self.assertFalse(c["成立"])
        r = zhaqi.inspect_storehouse(chart["pillars"], heju.LIUCHONG, luck_branch="未")
        self.assertTrue(r["月库重复冲线索"])
        self.assertIn("实际开库", r["未核"])


if __name__ == "__main__":
    unittest.main()
