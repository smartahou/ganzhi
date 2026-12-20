# -*- coding: utf-8 -*-
"""R16d: A460 luck-layer comparison for the 食伤克官 shadow class (frozen counts)."""
import unittest
from yuanhai.engine import paipan, experimental_r16 as r16
from yuanhai.tools import r16d_audit as d

class TestR16d(unittest.TestCase):
    def test_natal_zero(self):
        c=paipan.build_chart_from_pillars(d.CHART)
        self.assertEqual(sum(1 for e in r16.shadow_edges(c)["影子边"]
                             if e["边"]=="食伤克官候选(影子)"),0)

    def test_xin_you_enters_officer_pairs(self):
        c=paipan.build_chart_from_pillars(d.CHART)
        s=r16.luck_shadow_scan(c,dayun="辛酉")
        self.assertEqual(len(s["剋官对"]),6)
        self.assertTrue(all(e["新入"] for e in s["剋官对"]))

    def test_ren_xu_has_hidden_officer(self):
        c=paipan.build_chart_from_pillars(d.CHART)
        s=r16.luck_shadow_scan(c,dayun="壬戌")
        self.assertEqual(len(s["剋官对"]),3)

    def test_wealth_stages_empty(self):
        c=paipan.build_chart_from_pillars(d.CHART)
        for gz in ("戊午","己未","庚申","癸亥"):
            self.assertEqual(len(r16.luck_shadow_scan(c,dayun=gz)["剋官对"]),0,gz)

if __name__=="__main__":
    unittest.main()
