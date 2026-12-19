# -*- coding: utf-8 -*-
import unittest
from yuanhai.tools import r15c_audit


class TestR15c(unittest.TestCase):
    def test_s2_scope(self):
        for p in (["丁亥", "戊申", "壬申", "丙午"], ["丁巳", "戊申", "壬子", "戊申"],
                  ["乙卯", "癸未", "辛酉", "戊子"]):
            v = r15c_audit.predict(p)
            for m in ("H11", "H13"):
                self.assertEqual(v[m]["RS"]["S2"], "实验提名财竞争")
                self.assertIn("财", v[m]["RS"]["候选目标"])
        # 印轻 (only one principal print carrier, no exposed print) must not
        # get the S2 nomination even though S1 nominated it.
        v = r15c_audit.predict(["甲寅", "乙亥", "甲戌", "丙寅"])
        for m in ("H11", "H13"):
            self.assertEqual(v[m]["S1"]["S1"], "实验提名财竞争")
            self.assertNotEqual(v[m]["RS"]["S2"], "实验提名财竞争")
            self.assertFalse(v[m]["RS"]["印重"])
        # 官印两全 / 印旺无财 stay outside S2.
        for p in (["戊戌", "庚申", "癸酉", "庚申"], ["己卯", "丁卯", "丙辰", "壬辰"],
                  ["癸亥", "癸亥", "甲寅", "甲子"]):
            v = r15c_audit.predict(p)
            for m in ("H11", "H13"):
                self.assertNotEqual(v[m]["RS"]["S2"], "实验提名财竞争")

    def test_negative_and_drift_bands(self):
        v = r15c_audit.predict(["甲寅", "庚午", "戊戌", "壬子"])
        for m in ("H11", "H13"):
            self.assertEqual(v[m]["RS"]["S2负"], "实验忌财候选（身非旺月印有财）")
            self.assertNotEqual(v[m]["RS"]["S3"], "财返吉试验（水多木漂）")
        # L693 drift probe: wood, rootless, heavy water print, anchored wealth.
        v = r15c_audit.predict(["甲子", "丙子", "甲申", "戊辰"])
        for m in ("H11", "H13"):
            self.assertEqual(v[m]["RS"]["S3"], "财返吉试验（水多木漂）")
            self.assertEqual(v[m]["RS"]["S2负"], "实验忌财候选（身非旺月印有财）")

    def test_audit(self):
        r = r15c_audit.run()
        self.assertEqual(r["去重"], 119)
        for m in ("H11", "H13"):
            self.assertEqual(r["统计"][m]["S2:实验提名财竞争"], 3)
            self.assertEqual(r["统计"][m]["S2负:实验忌财候选（身非旺月印有财）"], 11)
            self.assertEqual(r["统计"][m]["S3:财返吉试验（水多木漂）"], 3)
            self.assertEqual(r["统计"][m]["S1有S2无"], 1)
            self.assertEqual(r["统计"][m]["S2有S1无"], 0)
            # S2 nominations keep the original P3 purpose in the candidate set.
            for row in r["逐例"]:
                rs = row["模型"][m]["RS"]
                if rs["S2"] == "实验提名财竞争":
                    self.assertTrue(set(rs["P3原目标"]) <= set(rs["候选目标"]))


if __name__ == "__main__":
    unittest.main()
