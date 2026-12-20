# -*- coding: utf-8 -*-
"""R15h: 印/财 endpoint direction checks (frozen counts, seen material)."""
import unittest
from yuanhai.engine import paipan
from yuanhai.tools import r15h_audit as h

class TestR15h(unittest.TestCase):
    def test_p044_print_flourishing_no_visible_wealth(self):
        c=paipan.build_chart_from_pillars(["癸亥","癸亥","甲寅","甲子"])
        cc=h.counts(c)
        from yuanhai.engine import relations
        dm=relations.ELEM_OF_GAN[c["day_master"]["stem"]]
        self.assertGreater(cc["印"],0)
        self.assertEqual(h.strong_carriers(c,relations.KE[dm]),0)  # 财仅寅中戊余气

    def test_p037_wealth_and_print_coexist(self):
        c=paipan.build_chart_from_pillars(["乙卯","癸未","辛酉","戊子"])
        cc=h.counts(c)
        self.assertGreaterEqual(cc["财"],3)
        self.assertGreaterEqual(cc["印"],2)

    def test_p045_natal_wealth_controls_print(self):
        c=paipan.build_chart_from_pillars(["甲寅","庚午","戊戌","壬子"])
        self.assertEqual(h.graph_edges(c).get("财克印",0),6)

    def test_p046_gengshen_year_enters(self):
        c=paipan.build_chart_from_pillars(["己卯","丁卯","丙辰","壬辰"])
        e=h.graph_edges(c,year="庚申")
        self.assertEqual(e.get("财克印(岁运)",0),8)

    def test_p012_renchen_year_dual_damage(self):
        c=paipan.build_chart_from_pillars(["辛酉","甲午","戊午","甲寅"])
        e=h.graph_edges(c,year="壬辰")
        self.assertEqual(e.get("财克印(岁运)",0),6)
        self.assertEqual(e.get("财生杀(岁运)",0),6)

if __name__=="__main__":
    unittest.main()
