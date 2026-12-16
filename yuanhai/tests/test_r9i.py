# -*- coding: utf-8 -*-
import unittest
from yuanhai.tools import r9_strength_coverage


class TestStrengthCoverage(unittest.TestCase):
    def test_inventory_no_new_bracketed_case(self):
        r = r9_strength_coverage.run()
        self.assertEqual(r["登记完整去重四柱"],19)
        self.assertEqual(r["旧R5四柱"],5)
        self.assertEqual(r["A本括号四柱出现数"],23)
        self.assertEqual(r["未登记且未用于R5"],[])

    def test_supplement_without_refitting(self):
        r = r9_strength_coverage.run()
        self.assertEqual(r["补漏十例"],{
            "计数基线":{"一致":2,"相反":3,"中间态":5,"总数":10},
            "月支基线":{"一致":5,"相反":5,"中间态":0,"总数":10},
            "全藏根基线":{"一致":8,"相反":2,"中间态":0,"总数":10},
            "本气根基线":{"一致":9,"相反":1,"中间态":0,"总数":10}})
        rows={x["id"]:x for x in r["命例"]}
        self.assertAlmostEqual(rows["C-YH-006"]["生扶比例"],5/11)
        self.assertAlmostEqual(rows["C-YH-024"]["生扶比例"],4/11)
        self.assertEqual(rows["C-YH-024"]["计数基线"],"弱")

    def test_scope_not_deleted(self):
        r=r9_strength_coverage.run()
        self.assertEqual(len(r["命例"]),10)
        self.assertEqual(set(r["限定范围"]),{"C-YH-012","C-YH-013","C-YH-018"})
        self.assertEqual(r["严格全局措辞七例（敏感性）"]["本气根基线"],
                         {"一致":7,"相反":0,"中间态":0,"总数":7})
        self.assertEqual(r["补漏十例"]["本气根基线"]["相反"],1)
