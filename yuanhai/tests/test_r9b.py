# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import paipan, strength_evidence, tuiyan


class TestStrengthEvidence(unittest.TestCase):
    def inspect(self, gzs):
        return strength_evidence.inspect(paipan.build_chart_from_pillars(gzs))

    def test_c012_two_roots_and_wood_group(self):
        r = self.inspect(["丁未","丁未","己亥","丁卯"])
        roots = r["得地"]["根载体"]
        self.assertEqual([(x["柱"],x["干"],x["位"]) for x in roots],
                         [("年","己","本气"),("月","己","本气")])
        self.assertTrue(all(any(g["五行"] == "木" and g["对日主"] == "克"
                                for g in x["所属全字会局"]) for x in roots))
        self.assertEqual(r["综合旺衰"], "欠定")

    def test_c013_month_root_clash_not_erased(self):
        r = self.inspect(["甲戌","丙寅","甲戌","壬申"])
        root, = r["得地"]["根载体"]
        self.assertEqual(root["柱"], "月")
        self.assertEqual(root["冲对象"], [{"柱":"时","支":"申","距离":2}])
        self.assertTrue(root["同干"])
        self.assertEqual(root["依托效力"], "欠定")
        self.assertEqual(r["得时"]["月支五行对身"], "同")

    def test_root_polarity(self):
        r = self.inspect(["辛丑","乙未","乙卯","丙子"])
        self.assertTrue(any(x["同干"] and x["位"] == "本气" for x in r["得地"]["根载体"]))
        self.assertEqual(r["得时"]["月支五行对身"], "被克")
        q = self.inspect(["乙卯","甲寅","甲子","乙亥"])
        self.assertTrue(any(not x["同干"] for x in q["得地"]["根载体"]))

    def test_same_support_carrier_competition(self):
        r = self.inspect(["庚子","戊寅","戊子","丁巳"])
        ding = next(x for x in r["得助"]["生扶载体"] if x["载体"]["id"] == "时干")
        self.assertEqual(ding["对日主"], "生")
        self.assertTrue(any(x["干"] == "癸" and "克" in x["关系"] for x in ding["竞争线索"]))
        self.assertEqual(ding["效力"], "欠定")

    def test_no_root_does_not_assign_weak(self):
        r = self.inspect(["庚申","乙酉","丙申","丙申"])
        self.assertTrue(r["得地"]["全藏无根"])
        self.assertEqual(r["综合旺衰"], "欠定")
        self.assertEqual(r["得时"]["月内时间"]["状态"], "欠定")

    def test_chain(self):
        r = tuiyan.build_chain(["丁未","丁未","己亥","丁卯"])
        step = next(x for x in r["chain"] if x["step"] == "旺衰·强弱分层")
        self.assertEqual(step["finding"]["旺衰证据"]["综合旺衰"], "欠定")


if __name__ == "__main__":
    unittest.main()
