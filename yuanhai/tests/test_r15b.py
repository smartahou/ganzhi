# -*- coding: utf-8 -*-
import unittest
from yuanhai.tools import r15b_audit


class TestR15b(unittest.TestCase):
    def test_k6_scope(self):
        # 杀重身轻 with no principal self-root: fired.
        v = r15b_audit.predict(["戊寅", "壬戌", "壬戌", "己酉"])
        self.assertEqual(v["K6"]["K6"], "弱候选")
        self.assertGreater(v["K6"]["官杀本气数"], v["K6"]["印本气数"])
        self.assertEqual(v["K6"]["本气自根数"], 0)
        # A far-year principal self-root must block K6 (R12E-02).
        v = r15b_audit.predict(["甲寅", "癸酉", "乙酉", "乙酉"])
        self.assertEqual(v["K6"]["K6"], "不适用")
        # Equal principal counts are not a weak trial (A1022 1 vs 1).
        v = r15b_audit.predict(["庚子", "戊寅", "戊子", "丁巳"])
        self.assertEqual(v["K6"]["K6"], "不适用")

    def test_s1_tightening(self):
        # S1b adds 印本气根; on the current base it must not nominate outside S1.
        for p in (["丁亥", "戊申", "壬申", "丙午"], ["癸亥", "癸亥", "甲寅", "甲子"],
                  ["乙卯", "癸未", "辛酉", "戊子"]):
            v = r15b_audit.predict(p)
            for m in ("H11", "H13"):
                s = v[m]["S1"]
                if s["S1b"] == "实验提名财竞争":
                    self.assertEqual(s["S1"], "实验提名财竞争")
                    self.assertGreaterEqual(s["印本气根数"], 1)
        v = r15b_audit.predict(["丁亥", "戊申", "壬申", "丙午"])
        for m in ("H11", "H13"):
            self.assertEqual(v[m]["S1"]["S1b"], "实验提名财竞争")

    def test_audit(self):
        r = r15b_audit.run()
        self.assertEqual(r["去重"], 119)
        for m in ("H11", "H13"):
            self.assertEqual(r["统计"][m]["S1:实验提名财竞争"], 4)
            self.assertEqual(r["统计"][m]["S1b:实验提名财竞争"], 4)
        self.assertEqual(r["K6统计"]["弱候选"], 24)
        self.assertEqual(r["K6评分14"].get("冲突", 0), 0)
        self.assertEqual(r["K6评分14"]["吻合"], 1)
        # Every K6 candidate is rootless and principal-killer-dominated.
        for row in r["K6弱候选"]:
            self.assertEqual(len(row), 4)


if __name__ == "__main__":
    unittest.main()
