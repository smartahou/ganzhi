# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import effect_paths, use_candidates, paipan, shishen_profile, luck_change

def graph():
    p={"劫财":[{"stem":"乙","where":"stem","position":"年","qi":None},
                 {"stem":"乙","where":"hidden","position":"时","qi":"本气"}],
       "偏财":[{"stem":"戊","where":"stem","position":"月","qi":None}],
       "食神":[{"stem":"丙","where":"hidden","position":"月","qi":"本气"}]}
    return effect_paths.analyze_paths(p,day_stem="甲")

class TestR10h(unittest.TestCase):
    def test_exact_peer_identity(self):
        g=graph()
        ts=g["比劫扶身分财竞争"]
        self.assertEqual(len(ts),2)
        self.assertEqual({t["比劫载体"] for t in ts},{0,1})
        for t in ts:
            self.assertEqual(t["扶身边"]["源"],t["分财边"]["源"])
            self.assertEqual(t["分财边"]["目标"],2)
            self.assertEqual(t["扶身边"]["目标"],4)
            self.assertEqual(t["作用"],"欠定")

    def test_independent_assumptions(self):
        g=graph()
        for a,b,expected in (("有效","有效","扶身与分财同时有效（假设）"),
                              ("有效","失效","仅扶身有效（假设）"),
                              ("失效","有效","仅分财有效（假设）"),
                              ("失效","失效","两边均失效（假设）")):
            assumptions=[{"边":[0,4,"比劫助身"],"状态":a,"理由":"反事实"},
                         {"边":[0,2,"比劫分财"],"状态":b,"理由":"反事实"}]
            r=use_candidates.compare(g,assumptions=assumptions)
            rows=r["比劫双重作用审查"]
            self.assertEqual(rows[0]["条件结论"],expected)
            self.assertEqual(rows[1]["条件结论"],"欠定")
            self.assertEqual(r["实际用神"],"欠定")

    def test_no_wealth_no_tradeoff(self):
        g=effect_paths.analyze_paths({"比肩":[{"stem":"甲","where":"stem","position":"年","qi":None}]},day_stem="甲")
        self.assertEqual(g["比劫扶身分财竞争"],[])
        self.assertEqual(g["潜在关系"][0]["关系"],"比劫助身")

    def test_food_use_rob_wealth_arrival(self):
        # C024, with hypothetical phase additions (not the original outcome).
        c=paipan.build_chart_from_pillars(["戊子","丁巳","甲辰","丙寅"])
        p=shishen_profile.build_profile(c)
        r=luck_change.inspect(c,p,"乙酉")
        rows=[x for x in r["变化路径"] if x["路径"]=="食神用逢劫财乡"]
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["新增来源"][0]["载体"][0]["十神"],"劫财")
        self.assertEqual(rows[0]["效力"],"欠定")
        q=luck_change.inspect(c,p,"甲子")
        self.assertFalse(any(x["路径"]=="食神用逢劫财乡" for x in q["变化路径"]))

if __name__=="__main__":
    unittest.main()
