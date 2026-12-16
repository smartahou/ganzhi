# -*- coding: utf-8 -*-
import unittest
from yuanhai.engine import huagi, rules


class TestHuaStates(unittest.TestCase):
    def candidate(self, stems, branches):
        chart = {"pillars": [{"stem": s, "branch": b} for s, b in zip(stems, branches)],
                 "day_master": {"stem": stems[2]}}
        return huagi.huagi_profile(chart)["化气候选"][0], chart

    def test_exclusion_not_false_hua(self):
        for stems in ("甲己甲丙", "乙己甲丙"):
            r, c = self.candidate(stems, "子辰寅午")
            self.assertEqual(r["化合状态"], "原文排除线索")
            self.assertFalse(r["真化候选"])
            self.assertFalse(r["假化候选"])
            self.assertIn("原文排除线索", rules.rule_huagi(c)["checks"][0]["result"])

    def test_shared_partner_competition(self):
        r, _ = self.candidate("丙己甲己", "子巳寅午")
        self.assertTrue(r["近似真化基线"])
        self.assertEqual(r["化合状态"], "竞争待辨")
        self.assertFalse(r["真化候选"])
        self.assertFalse(r["假化候选"])

    def test_baseline_not_confirmation(self):
        r, _ = self.candidate("丙己甲丙", "子辰寅午")
        self.assertEqual(r["化合状态"], "近似真化候选")
        self.assertTrue(r["真化候选"])
        self.assertEqual(r["实际合化"], "欠定")
        self.assertFalse(r["假化候选"])

    def test_missing_conditions_not_false_hua(self):
        r, _ = self.candidate("丙己甲丙", "子寅寅午")
        self.assertFalse(r["近似真化基线"])
        self.assertEqual(r["化合状态"], "近似条件不足")
        self.assertFalse(r["真化候选"])
        self.assertFalse(r["假化候选"])
        self.assertIn("原日干", r["原日干读法"])
