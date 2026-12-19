# -*- coding: utf-8 -*-
import unittest
from yuanhai.tools import r15a_audit


class TestR15a(unittest.TestCase):
    def test_switch_endpoint(self):
        v = r15a_audit.predict(["丁亥", "戊申", "壬申", "丙午"])
        for m in v:
            self.assertEqual(v[m]["S1"]["S1"], "实验提名财竞争")
            self.assertIn("财", v[m]["S1"]["候选目标"])
            self.assertEqual(v[m]["S1"]["月令本气十神"], "偏印")
        # 印旺无财 (A663) is a contrast, not a trigger: no anchored wealth.
        v = r15a_audit.predict(["癸亥", "癸亥", "甲寅", "甲子"])
        for m in v:
            self.assertEqual(v[m]["S1"]["S1"], "不适用")
        # Monthly wealth charts (A452) are outside the print-scope skeleton.
        v = r15a_audit.predict(["辛丑", "丁酉", "丁巳", "丁未"])
        for m in v:
            self.assertEqual(v[m]["S1"]["S1"], "不适用")

    def test_audit(self):
        r = r15a_audit.run()
        self.assertEqual(r["去重"], 119)
        for m in ("H11", "H13"):
            self.assertEqual(r["统计"][m]["实验提名财竞争"], 4)
            for row in r["提名"][m]:
                p3 = set(row["模型"][m]["P3"])
                cand = set(row["模型"][m]["S1"]["候选目标"])
                self.assertTrue(p3 <= cand)          # original purpose retained
                self.assertIn("财", cand)
                self.assertEqual(row["模型"][m]["G8"], "旺")
            self.assertEqual(r["死绝否决"][m], [])


if __name__ == "__main__":
    unittest.main()
