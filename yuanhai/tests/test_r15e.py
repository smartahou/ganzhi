# -*- coding: utf-8 -*-
"""R15e: month-root x clash/attacking-group readings. Pre-registered G16 family
and post-hoc G17 (乙寅 caveat) must reproduce the boxed two-sided text without
changing any frozen model (G8/S1-S3/K6 untouched)."""
import json
import unittest
from yuanhai.engine import experimental_r14 as r14, experimental_r15 as r15
from yuanhai.tools import r13f_audit as f, r15e_audit

def run_one(p):
    c,g,pr,w=f.predict(p)
    out={}
    for m in ("H11","H13"):
        match=r14.strength(c,g,w[m])
        out[m]=r15.strength_clash(c,g,w[m],match)
    return out

class TestR15e(unittest.TestCase):
    def test_panel(self):
        from yuanhai.tools.r13b_audit import ROOT
        from yuanhai.tools.r9_external_strength import calendar_consistent
        panel=json.loads((ROOT/r15e_audit.PANEL).read_text(encoding="utf8"))
        for case in panel["cases"]:
            self.assertTrue(calendar_consistent(case["pillars"]),case["id"])
            self.assertTrue(case["anchor"])
        for x in panel["collation"]:
            self.assertFalse(calendar_consistent(x["pillars"]),x["id"])

    def test_month_roote_clash_survives(self):
        # YH-009-P069 甲木旺 with 寅禄 clashed by 申: R1 -> 旺.
        res=run_one("甲戌 丙寅 甲戌 壬申".split())
        for m,v in res.items():
            self.assertTrue(v["R1"])
            self.assertEqual(v["模型"]["G16"],"旺")
            self.assertEqual(v["模型"]["G17"],"旺")
            self.assertEqual(v["模型"]["G8"],"欠定")  # frozen G8 abstains

    def test_attacking_group_consumes_root(self):
        # YH-009-P068 亥卯未木局剋己: the month 未 principal root is inside the
        # attacking triad; every root is consumed -> R2 -> 弱.
        res=run_one("丁未 丁未 己亥 丁卯".split())
        for m,v in res.items():
            self.assertTrue(v["R2"])
            self.assertEqual(v["模型"]["G16"],"弱")
            self.assertEqual(v["模型"]["G17"],"弱")
            self.assertEqual(v["模型"]["G8"],"欠定")

    def test_wealth_group_keeps_root(self):
        # YH-007-P034 巳酉丑金局 is wealth (fire controls metal): R2 must not fire,
        # and YH-007-P007 half-combination must not fire either.
        for p in ("辛丑 丁酉 丁巳 丁未".split(),"己未 己巳 丁未 辛丑".split()):
            res=run_one(p)
            for m,v in res.items():
                self.assertFalse(v["R2"],p)
                self.assertEqual(v["模型"]["G16"],"旺",p)

    def test_dead_stage_no_qi(self):
        # YH-007-P036 火病申死酉无气 and YH-009-P016 金死于子 are both R3a.
        for p in ("庚申 乙酉 丙申 丙申".split(),"甲午 丙寅 庚子 丙子".split()):
            res=run_one(p)
            for m,v in res.items():
                self.assertTrue(v["R3a"],p)
                self.assertEqual(v["模型"]["G16"],"弱",p)

    def test_polarity_conflict_kept(self):
        # R12D-07 乙寅: preregistered G16 over-fires 旺 (recorded conflict);
        # post-hoc G17 applying the frozen R14c caveat withdraws to 欠定.
        res=run_one("癸丑 甲寅 乙卯 己卯".split())
        for m,v in res.items():
            self.assertTrue(v["R1"])
            self.assertTrue(v["乙寅司势竞争"])
            self.assertEqual(v["模型"]["G16"],"旺")
            self.assertEqual(v["模型"]["G17"],"欠定")

    def test_foetus_variant(self):
        # X-YH-002 壬午/壬午: 胎 on both month and day; R3b only.
        res=run_one("乙酉 壬午 壬午 癸卯".split())
        for m,v in res.items():
            self.assertFalse(v["R3a"])
            self.assertTrue(v["R3b"])
            self.assertEqual(v["模型"]["G16"],"欠定")
            self.assertEqual(v["模型"]["G17e"],"弱")

if __name__=="__main__":
    unittest.main()
