# -*- coding: utf-8 -*-
"""R17: 岁运层统一推演器 integration checks."""
import unittest


class TestR17(unittest.TestCase):
    def test_endpoints_all_pass(self):
        from yuanhai.engine import experimental_r17 as r17
        ep = r17.validate_endpoints()
        self.assertEqual(ep["通过"], ep["总数"])
        self.assertEqual(ep["总数"], 20)

    def test_l319_ji_no_conflict(self):
        from yuanhai.engine import experimental_r17 as r17
        v = r17.luck_verdict(["乙亥", "己丑", "丁亥", "庚戌"], dayun="乙酉")
        self.assertEqual(v["方向"], "吉候选")
        self.assertFalse(v.get("冲突标记"))

    def test_a460_renxu_bai_cai(self):
        from yuanhai.engine import experimental_r17 as r17
        v = r17.luck_verdict(["戊子", "丁巳", "甲辰", "丙寅"], dayun="壬戌")
        self.assertEqual(v["方向"], "凶候选")
        self.assertTrue(any("P-G'" in t for _, t in v["凶候选"]))

    def test_yuefei_one_he_one_chong(self):
        from yuanhai.engine import experimental_r17 as r17
        v = r17.luck_verdict(["癸未", "乙卯", "甲子", "己巳"], dayun="辛亥", year="辛酉")
        self.assertEqual(v["方向"], "凶候选")
        self.assertTrue(any("H-RC1" in t for _, t in v["凶候选"]))
        self.assertTrue(any("一合一冲" in t for t in v["备注"]))

    def test_neutral_not_auspicious(self):
        from yuanhai.engine import experimental_r17 as r17
        v = r17.luck_verdict(["戊子", "丁巳", "甲辰", "丙寅"], dayun="己未")
        self.assertEqual(v["方向"], "中性")
        self.assertEqual(v["吉候选"], [])
        self.assertEqual(v["凶候选"], [])

    def test_p068_p069_p032_ominous(self):
        from yuanhai.engine import experimental_r17 as r17
        v = r17.luck_verdict(["丁未", "丁未", "己亥", "丁卯"], dayun="乙巳", year="癸亥")
        self.assertEqual(v["方向"], "凶候选")
        self.assertTrue(any("P-J" in t for _, t in v["凶候选"]))
        v = r17.luck_verdict(["甲戌", "丙寅", "甲戌", "壬申"], dayun="己巳", year="庚子")
        self.assertEqual(v["方向"], "凶候选")
        self.assertTrue(any("P-J" in t for _, t in v["凶候选"]))
        self.assertTrue(any("P-X" in t for _, t in v["凶候选"]))
        v = r17.luck_verdict(["乙丑", "乙亥", "壬申", "乙巳"], dayun="辛未", year="丙寅")
        self.assertEqual(v["方向"], "凶候选")
        self.assertTrue(any("P-X" in t for _, t in v["凶候选"]))

    def test_l319_guiyou_guard(self):
        from yuanhai.engine import experimental_r17 as r17
        v = r17.luck_verdict(["乙亥", "己丑", "丁亥", "庚戌"], dayun="癸酉")
        self.assertEqual(v["方向"], "吉候选")
        self.assertFalse(any("P-J" in t for _, t in v["凶候选"]))


if __name__ == "__main__":
    unittest.main()
