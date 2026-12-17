# -*- coding: utf-8 -*-
"""R11a: P054 distinguishes recovery of body capacity and of original use."""
import unittest
from yuanhai.engine import paipan, shishen_profile, luck_change, tuiyan

def paths(p, dayun=None, year=None):
    c=paipan.build_chart_from_pillars(p.split())
    return luck_change.inspect(c,shishen_profile.build_profile(c),dayun,year)["变化路径"]

class TestR11a(unittest.TestCase):
    def test_body_support_not_original_wealth_revival(self):
        r=paths("戊辰 己未 甲寅 丙寅","壬子")
        a=[x for x in r if x["路径"]=="扶身任用" and x["原局对象"][0]["六格类别"]=="财"]
        self.assertTrue(a)
        self.assertTrue(all("原局不能胜任原用" in x["仍须核实"] and
                            "后运身健且能任同一原用" in x["仍须核实"] for x in a))
        self.assertFalse(any(x["路径"]=="原财官无气逢运" for x in r))

    def test_wealth_revival_not_body_support(self):
        r=paths("戊辰 己未 甲寅 丙寅","戊戌")
        a=[x for x in r if x["路径"]=="原财官无气逢运"]
        self.assertTrue(a)
        self.assertFalse(any(x["路径"]=="扶身任用" for x in r))
        for x in a:
            self.assertIn("原用无气",x["仍须核实"])
            self.assertIn("岁运确实补益原用",x["仍须核实"])
            self.assertEqual(x["效力"],"欠定")
            self.assertEqual(x["原局同类条件"]["原局能否任用"],"欠定")

    def test_officer_revival_and_support_separate_phases(self):
        r=paths("戊子 辛酉 甲寅 庚午","辛酉","壬子")
        a=[x for x in r if x["路径"]=="原财官无气逢运"]
        b=[x for x in r if x["路径"]=="扶身任用"]
        self.assertTrue(a and b)
        self.assertTrue(all(s["阶段"]=="大运" for x in a for s in x["新增来源"]))
        self.assertTrue(all(s["阶段"]=="流年" for x in b for s in x["新增来源"]))
        self.assertTrue(all(x["效力"]=="欠定" for x in a+b))

    def test_no_phase_no_recovery(self):
        self.assertFalse(paths("戊辰 己未 甲寅 丙寅"))

if __name__=="__main__":
    unittest.main()
