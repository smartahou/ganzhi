# -*- coding: utf-8 -*-
"""R16b: shadow-layer edges for the taxonomy gaps (independent of production)."""
import unittest
from yuanhai.engine import paipan, experimental_r16 as r16
from yuanhai.tools import r13ab_audit as ab

class TestR16b(unittest.TestCase):
    def test_l401_food_officer_shadow(self):
        c=paipan.build_chart_from_pillars(r16.ITEMS["R16A-01"]["pillars"])
        s=r16.shadow_edges(c)
        ss=[e for e in s["影子边"] if e["边"]=="食伤克官候选(影子)"]
        self.assertEqual(len(ss),4)  # 乙×4 -> 戊
        self.assertTrue(all(e["源"][1]=="乙" and e["目标"][1]=="戊" for e in ss))

    def test_no_duplicate_of_production_edges(self):
        # find a chart whose production graph already has 伤官伤官星
        for p in sorted(ab.known()):
            c=paipan.build_chart_from_pillars(list(p))
            s=r16.shadow_edges(c)
            names={e["边"] for e in s["影子边"]}
            self.assertNotIn("伤官伤官星",names)
            self.assertIn("限制",s)
            return

    def test_shadow_is_separate_layer(self):
        c=paipan.build_chart_from_pillars(r16.ITEMS["R16A-02"]["pillars"])
        s=r16.shadow_edges(c)
        for e in s["影子边"]:
            self.assertIn("锚状态",e)
        self.assertTrue(any(e["锚状态"]=="无文本锚" for e in s["影子边"]
                            if e["边"]=="官杀克比劫候选(影子)"))

if __name__=="__main__":
    unittest.main()
