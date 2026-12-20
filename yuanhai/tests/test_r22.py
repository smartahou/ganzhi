# -*- coding: utf-8 -*-
"""R22: 大运立柱世界 audit checks."""
import unittest
from yuanhai.engine import dayun


class TestDayun(unittest.TestCase):
    def test_ring_and_sequence(self):
        self.assertEqual(dayun.JIAZI[0], "甲子")
        self.assertEqual(len(dayun.JIAZI), 60)
        seq = dayun.dayun_sequence("丁巳", True, n=6)
        self.assertEqual(seq, ["戊午", "己未", "庚申", "辛酉", "壬戌", "癸亥"])

    def test_worlds(self):
        w = dayun.worlds("戊子")
        self.assertEqual(w["顺"]["gender"], "男")
        self.assertEqual(w["逆"]["gender"], "女")


class TestR22(unittest.TestCase):
    def test_implied_worlds_unique(self):
        from yuanhai.tools import r22_audit as m
        d = m.run()
        said = {r["id"]: r["隐含世界"] for r in d["端点世界"]}
        self.assertEqual(said["A460"], ["顺"])
        self.assertEqual(said["P068"], ["逆"])
        self.assertEqual(said["P069"], ["顺"])
        self.assertEqual(said["岳飞"], ["逆"])
        self.assertEqual(said["L319"], ["两世界皆可"])

    def test_l319_both_worlds_ji(self):
        from yuanhai.tools import r22_audit as m
        d = m.run()
        for w in ("顺", "逆"):
            for row in d["L319两世界"][w]["逐柱"]:
                self.assertEqual(row["方向"], "吉候选")
                self.assertFalse(row["P-J"])

    def test_a460_sequence_order(self):
        from yuanhai.tools import r22_audit as m
        d = m.run()
        dirs = {r["运"]: r["方向"] for r in d["A460真序列"][:6]}
        self.assertEqual(dirs["戊午"], "中性")
        self.assertEqual(dirs["己未"], "中性")
        self.assertEqual(dirs["庚申"], "凶候选")
        self.assertEqual(dirs["辛酉"], "凶候选")
        self.assertEqual(dirs["壬戌"], "凶候选")
        self.assertEqual(dirs["癸亥"], "中性")

    def test_shenyou_adjacent_pairs(self):
        from yuanhai.tools import r22_audit as m
        d = m.run()
        self.assertEqual(sorted(d["申酉邻接对全集"]),
                         sorted(["丙申→丁酉", "壬申→癸酉", "庚申→辛酉", "戊申→己酉", "甲申→乙酉"]))


if __name__ == "__main__":
    unittest.main()
