# -*- coding: utf-8 -*-
"""R10t: fixed witnesses against unlicensed control shortcuts."""
import json
import unittest
from yuanhai.tools.r10t_control_audit import report

class TestR10t(unittest.TestCase):
    def test_compare_control_witnesses(self):
        r=report()
        rows={x["id"]:x for x in r["样本"]}
        self.assertEqual(len(rows),6)
        self.assertEqual(len(rows["C-YH-010"]["制杀候选"]),6)
        remote=rows["R10S-07"]["制杀候选"][0]
        self.assertEqual(remote["原局柱距"],3)
        self.assertEqual(remote["制神"]["同五行根数"],0)
        self.assertFalse(remote["五合字对"])
        self.assertEqual(rows["R10S-01"]["制杀候选"][0]["杀"]["位"],"hidden")
        self.assertTrue(rows["R10S-06"]["制杀候选"][0]["五合字对"])
        t=r["单条件筛选"]
        self.assertEqual(t["制神透干"]["命中"],4)
        self.assertEqual(t["制神透干"]["不含合克混合例的命中"],3)
        self.assertIn("R10S-07",t["制神有同五行根"]["正例被排除"])
        self.assertIn("C-YH-010",t["制神有本气根"]["无制例被误纳"])
        self.assertIn("R10S-07",t["原局相邻或同柱"]["正例被排除"])
        print("R10T_AUDIT "+json.dumps(r,ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
