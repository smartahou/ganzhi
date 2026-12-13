# -*- coding: utf-8 -*-
"""十二长生（YH-A-032）自检：十干死地须与 YH-P-066 原文逐一吻合。"""
import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import changsheng


class TestChangsheng(unittest.TestCase):
    def test_verify_table(self):
        self.assertTrue(changsheng.verify())

    def test_si_matches_yuanwen(self):
        # YH-P-066 原文死地
        expect = {"甲": "午", "乙": "亥", "丙": "酉", "丁": "寅", "戊": "酉",
                  "己": "寅", "庚": "子", "辛": "巳", "壬": "卯", "癸": "申"}
        for stem, sid in expect.items():
            self.assertEqual(changsheng.stage(stem, sid)[0], "死", (stem, sid))

    def test_jue(self):
        # 甲绝申（甲长生亥，顺行：亥0…申9绝）
        self.assertTrue(changsheng.is_jue("甲", "申"))
        self.assertTrue(changsheng.is_si("丙", "酉"))
        self.assertFalse(changsheng.is_si("甲", "酉"))


if __name__ == "__main__":
    unittest.main()
