# -*- coding: utf-8 -*-
"""R16e: shadow-class trigger map frozen check (small fixed sample)."""
import unittest
from yuanhai.engine import paipan, experimental_r16 as r16
from yuanhai.tools import r16e_audit as e

class TestR16e(unittest.TestCase):
    def test_60_jiazi_unique(self):
        self.assertEqual(len(e.STATS), 60)
        self.assertEqual(len(set(e.STATS)), 60)
        self.assertIn("甲子", e.STATS)
        self.assertIn("癸亥", e.STATS)

    def test_known_stage_hits_on_a460(self):
        c=paipan.build_chart_from_pillars(["戊子","丁巳","甲辰","丙寅"])
        self.assertGreater(sum(1 for x in r16.luck_shadow_scan(c,dayun="辛酉")["剋官对"] if x["新入"]),0)
        self.assertEqual(sum(1 for x in r16.luck_shadow_scan(c,dayun="戊午")["剋官对"] if x["新入"]),0)

if __name__=="__main__":
    unittest.main()
