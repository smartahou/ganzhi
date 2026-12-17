# -*- coding: utf-8 -*-
import json
import unittest
from yuanhai.engine import paipan, polarity_strength, tuiyan
from yuanhai.tools import r12e_strength_audit as a

class TestPolarityStrength(unittest.TestCase):
    def test_polarity_specific_month(self):
        r=polarity_strength.inspect(paipan.build_chart_from_pillars("癸丑 甲寅 乙卯 己卯".split()))
        self.assertTrue(r["月令持势结构"])
        self.assertEqual(r["粗五行月令"],"同")
        self.assertEqual(r["实际旺衰"],"欠定")
        self.assertEqual(r["阴阳月令读法"],"乙正月阳木司势（评注）")

    def test_not_all_wood_or_all_months(self):
        for p in ("庚申 戊寅 甲寅 丁卯","癸丑 辛酉 乙卯 癸未",
                  "丁卯 壬寅 乙卯 丁亥"):
            self.assertFalse(polarity_strength.inspect(paipan.build_chart_from_pillars(p.split()))["月令持势结构"])

    def test_no_root_monotone_model_can_separate_pair(self):
        weak=a.features("癸丑 甲寅 乙卯 己卯".split())
        strong=a.features("癸丑 辛酉 乙卯 癸未".split())
        self.assertTrue(a.dominates(weak,strong))
        self.assertFalse(a.dominates(strong,weak))

    def test_integrated(self):
        r=next(s["finding"] for s in tuiyan.build_chain("癸丑 甲寅 乙卯 己卯".split())["chain"] if s["step"]=="旺衰·强弱分层")
        self.assertTrue(r["阴阳分月持势"]["月令持势结构"])
        self.assertEqual(r["旺衰证据"]["综合旺衰"],"欠定")

    def test_frozen_challenge(self):
        r=a.run()
        print("R12E_STRENGTH",json.dumps({k:v for k,v in r.items() if k!="逐例"},ensure_ascii=False))
        self.assertEqual(r["旧开发库"],86)
        self.assertEqual(r["新增明确"]["同类本气"]["总数"],2)
        self.assertTrue(any(x["弱"]=="R12D-07" and x["旺"]=="R12E-01"
                            for x in r["含相对语境单调反例"]))
        self.assertEqual(r["新增明确"]["同类本气"]["吻合"],0)
        self.assertEqual(r["新增明确"]["乙寅限定读法修订"]["吻合"],1)

if __name__=="__main__":
    unittest.main()
