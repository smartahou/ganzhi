# -*- coding: utf-8 -*-
"""R15g: 刚柔 readings. J1 (yin/yang) is falsified by explicit verses; J2
(group-force + root veto) must reproduce the panel without changing congrong."""
import unittest
from yuanhai.engine import paipan, experimental_r16 as r16, congrong
from yuanhai.tools.r9_external_strength import calendar_consistent

def one(p):
    return r16.double_follow(paipan.build_chart_from_pillars(p.split()))

class TestR15g(unittest.TestCase):
    def test_j1_falsified_reference(self):
        ids=[x[0] for x in r16.YIN_FLEX_CONTRA]
        self.assertIn("YH-042-P005",ids)   # 丙火申提无根从杀: yang stem follows
        self.assertIn("YH-041-P016",ids)   # 癸巳无根…露根则贱

    def test_formed_group_absorbs_wealth_carriers(self):
        # 己巳癸酉乙丑甲申: 巳酉丑金局成 -> 丑/巳 wealth carriers absorbed,
        # raw count 4 falls to 2 -> 弃财就杀提名 under J2_A.
        v=one("己巳 癸酉 乙丑 甲申")
        self.assertEqual(v["财刚柔"]["原计数"],4)
        self.assertEqual(v["财刚柔"]["计数"],2)
        self.assertEqual(v["杀刚柔"]["标签"],"刚")
        self.assertEqual(v["J2"],"弃财就杀提名")

    def test_count_only_needs_dual_readings(self):
        # 乙酉乙酉乙酉甲申: no full group; A(会局必要) abstains, M(成势) nominates.
        v=one("乙酉 乙酉 乙酉 甲申")
        self.assertTrue(v["J2"].startswith("欠定"))
        self.assertEqual(v["J2_M"],"弃财就杀提名")

    def test_root_veto(self):
        # 甲寅癸酉乙酉乙酉: 寅本气根 -> inapplicable under YH-042-P015.
        v=one("甲寅 癸酉 乙酉 乙酉")
        self.assertTrue(v["J2"].startswith("不适用"))
        v=one("辛丑 丁酉 丁巳 丁未")  # 任财 chart with 巳 root
        self.assertTrue(v["J2"].startswith("不适用"))

    def test_transcription_variant(self):
        # R13S01 庚申己酉丙申己丑 is calendar-impossible (庚年酉月 = 乙酉).
        self.assertFalse(calendar_consistent(["庚申","己酉","丙申","己丑"]))
        self.assertTrue(calendar_consistent(["庚申","乙酉","丙申","己丑"]))

    def test_frozen_congrong_untouched(self):
        c=paipan.build_chart_from_pillars("己巳 癸酉 乙丑 甲申".split())
        st=congrong.cong_ge(c)["从格三态"]
        self.assertEqual(st["从杀"]["实际成从"],"欠定")
        self.assertEqual(st["从财"]["实际成从"],"欠定")

if __name__=="__main__":
    unittest.main()
