# -*- coding: utf-8 -*-
import unittest
from yuanhai.tools import r9_external_strength as r


class TestExternalStrength(unittest.TestCase):
    def test_candidates_and_frozen_baselines(self):
        out=r.run()
        self.assertEqual(len(out["命例"]),3)
        self.assertEqual(out["相符统计"],{
            "计数基线":{"一致":2,"相反":1,"中间态":0,"总数":3},
            "月支基线":{"一致":2,"相反":1,"中间态":0,"总数":3},
            "全藏根基线":{"一致":3,"相反":0,"中间态":0,"总数":3},
            "本气根基线":{"一致":3,"相反":0,"中间态":0,"总数":3}})

    def test_calendar_constraint(self):
        self.assertTrue(r.calendar_consistent(["己未","戊辰","甲寅","癸酉"]))
        self.assertTrue(r.calendar_consistent(["乙酉","壬午","壬午","癸卯"]))
        self.assertTrue(r.calendar_consistent(["甲申","壬申","丙申","辛卯"]))
        self.assertFalse(r.calendar_consistent(["巳未","戊辰","甲寅","癸酉"]))
        self.assertFalse(r.calendar_consistent(["丁酉","壬午","壬午","癸卯"]))
