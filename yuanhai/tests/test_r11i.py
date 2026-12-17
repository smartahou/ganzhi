# -*- coding: utf-8 -*-
"""R11i: make the two scope ambiguities in P064 testable."""
import json
import unittest
from pathlib import Path
from yuanhai.tools import r11i_rootless_experiment as exp

class TestR11i(unittest.TestCase):
    def test_month_reachability(self):
        r=exp.month_rows()
        self.assertEqual(r["月支同类"]["且月全藏无根"],0)
        self.assertEqual(r["粗四时同类"]["且月全藏无根"],0)
        self.assertGreater(r["粗四时同类"]["且月无本气根"],0)
        self.assertGreater(r["月支印"]["且月全藏无根"],0)
        self.assertGreater(r["月长生临官帝旺"]["且月全藏无根"],0)

    def test_weak_branch_proxies_not_verdicts(self):
        # A synthetic calendar-form-consistent 丁 day in 卯 month,
        # no hidden fire and visible 丙 (劫财). Not a historical example.
        r=exp.inspect(["癸酉","乙卯","丁酉","丙午"])
        # 午 is a fire root, so the new weak gates cannot activate.
        self.assertFalse(r["无本气根"])
        self.assertEqual(len(set(r["预测"].values())),1)
        r=exp.inspect(["癸酉","乙卯","丁酉","庚子"])
        self.assertTrue(r["全藏无根"])
        self.assertTrue(r["月印"])
        self.assertEqual(r["预测"][exp.MODELS[0]],"弱")
        self.assertEqual(r["预测"][exp.MODELS[1]],"弃权")
        self.assertEqual(r["实际旺衰"],"欠定")

    def test_frozen_experiment(self):
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
        self.assertIn("四柱无根，得时为旺",raw)
        self.assertIn("日干无气，遇劫为强",raw)
        r=exp.run()
        self.assertEqual(r["生产自主覆盖"]["样本"],39)
        self.assertEqual(r["主比较"][exp.MODELS[0]]["总数"],12)
        for g in ("主比较","语境敏感性","待校眉批"):
            for s in r[g].values():
                self.assertEqual(s["吻合"]+s["相反"]+s["弃权"],s["总数"])
        print("R11I_ROOTLESS "+json.dumps(r,ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
