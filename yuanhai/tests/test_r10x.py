# -*- coding: utf-8 -*-
"""R10x: textual alternatives to the midterm gate, not a strength verdict."""
import unittest
from yuanhai.engine import paipan, temporal_layers, tuiyan
from yuanhai.tests.test_r9m import ctx

def get(p, c=None):
    chart=paipan.build_chart_from_pillars(p.split())
    if c is not None:
        chart["calendar_ctx"]["jie_ctx"]=c
    return temporal_layers.officer_midterm_routes(chart)

class TestR10x(unittest.TestCase):
    def test_strict_midterm_and_missing_time(self):
        p="庚申 乙酉 甲子 丙寅"
        for c,v,expected in [(ctx(14),False,"不匹配"),(ctx(15),None,"时刻欠定"),(ctx(16),True,"结构匹配"),(None,None,"时刻欠定")]:
            r=get(p,c)
            self.assertIs(r["秋分后"],v)
            self.assertEqual(r["路线"][0]["结构条件"],expected)
            self.assertEqual(r["实际成格"],"欠定")

    def test_full_group_is_alternative_not_actual_formation(self):
        r=get("己巳 癸酉 甲丑 甲子",ctx(8))
        self.assertTrue(r["巳酉丑全字"])
        self.assertFalse(r["辛透柱"])
        self.assertEqual(r["路线"][1]["结构条件"],"结构匹配")
        self.assertEqual(r["路线"][0]["结构条件"],"不匹配")
        self.assertIn("金局实际成局",r["路线"][1]["仍须核实"])
        self.assertEqual(r["实际成格"],"欠定")

    def test_exposed_officer_does_not_prove_branch_pattern(self):
        r=get("辛酉 庚寅 甲子 甲子")
        self.assertEqual(r["路线"][2]["结构条件"],"待证地支官格")
        self.assertEqual(r["路线"][0]["结构条件"],"不匹配")
        self.assertEqual(r["实际成格"],"欠定")
        self.assertFalse(get("辛酉 庚寅 乙丑 丙子")["路线"])

    def test_wrong_midterm_name_and_chain(self):
        r=get("庚申 乙酉 甲子 辛未",ctx(16,mid="春分"))
        self.assertIsNone(r["秋分后"])
        r=tuiyan.build_chain(["庚申","乙酉","甲子","辛未"],jie_ctx=ctx(8))
        s=next(x["finding"] for x in r["chain"] if x["step"]=="月令提纲")
        self.assertEqual(s["正官中气例外"]["路线"][2]["结构条件"],"待证地支官格")
        self.assertEqual(s["正官中气例外"]["实际成格"],"欠定")
if __name__=="__main__":
    unittest.main()
