# -*- coding: utf-8 -*-
"""R15f: polarity tags, competing print-wealth hypotheses, drift-wood variants.
All frozen models (S1/S2/S2负/S3/K6) must keep their outputs; polarity readings
are registrations, not promoted rules."""
import unittest
from yuanhai.engine import experimental_r14 as r14, experimental_r15 as r15, experimental_r13 as r13
from yuanhai.tools import r13f_audit as f, r15f_audit

def one(p):
    c,g,pr,w=f.predict(p)
    out={}
    for m in ("H11","H13"):
        match=r14.strength(c,g,w[m])
        gr=r14.grounded_strength(c,g,w[m],match)
        purpose=r13.purpose_experiment(c,g,pr,w[m])
        out[m]=r15.switch_polarity(c,g,w[m],purpose,gr)
    return out

class TestR15f(unittest.TestCase):
    def test_polarity_tags(self):
        v=one("丁亥 戊申 壬申 丙午".split())
        for m,x in v.items():
            self.assertEqual(x["月支本气印偏正"],"偏印")
            self.assertIn("偏财",x["财锚偏正"])
        v=one("丙子 辛卯 丙子 辛卯".split())  # S2 negative-band chart
        for m,x in v.items():
            self.assertEqual(x["月支本气印偏正"],"正印")
            self.assertIn("正财",x["财锚偏正"])

    def test_s2_positive_vectors_nondiscriminating(self):
        r=r15f_audit.run()
        self.assertTrue(r["识别力"]["正盘皆偏印偏财"])
        for m in ("H11",):
            self.assertEqual(r["分布"][m]["H-P1"],r["分布"][m]["H-P4"])
            self.assertEqual(r["分布"][m]["H-P2"],r["分布"][m]["H-P4"])
            self.assertEqual(r["分布"][m]["H-P3"],r["分布"][m]["H-P4"])

    def test_probe_conflict(self):
        # Constructed probe: 正印 month + 偏财 anchor, S2负 and S3 overlap.
        v=one("甲子 丙子 甲申 戊辰".split())
        for m,x in v.items():
            self.assertTrue(x["冲突"]["S2负∧S3"])
            self.assertFalse(x["S3p枭重"])
            self.assertEqual(x["冲突"]["C1裁决"],"C1:S2负保留(正印)")

    def test_drift_variants(self):
        # 乙 day drift chart: month 癸 is 偏印 -> C1 follows S3.
        v=one("辛亥 庚子 乙未 甲申".split())
        for m,x in v.items():
            self.assertEqual(x["冲突"]["C1裁决"],"C1:S3财返吉(偏印枭重漂木)")
        # 甲 day with two 亥: S3p (枭重) only here, not general.
        v=one("辛亥 庚子 甲辰 乙亥".split())
        for m,x in v.items():
            self.assertTrue(x["S3p枭重"])
        v=one("辛亥 庚子 甲申 乙丑".split())
        for m,x in v.items():
            self.assertFalse(x["S3p枭重"])

    def test_frozen_switch_outputs(self):
        # Frozen S2/S2负/S3 strings must remain exactly as in R15c.
        v=one("乙卯 癸未 辛酉 戊子".split())
        for m,x in v.items():
            self.assertEqual(x["S2"],"实验提名财竞争")
        v=one("丙子 辛卯 丙子 辛卯".split())
        for m,x in v.items():
            self.assertEqual(x["S2负"],"实验忌财候选（身非旺月印有财）")

if __name__=="__main__":
    unittest.main()
