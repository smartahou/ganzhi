# -*- coding: utf-8 -*-
"""R10v: annotated hour-blade witness; no inferred efficacy."""
import unittest
from yuanhai.engine import paipan, shishen_profile, phase_effects, action_scope, effect_counterfactual

def inspect(p):
    c=paipan.build_chart_from_pillars(p.split())
    g=phase_effects.phase_graph(c,shishen_profile.build_profile(c))
    return g, action_scope.inspect(c,g)

class TestR10v(unittest.TestCase):
    def test_hour_blade_selects_killer_not_officer(self):
        g,s=inspect("庚申 辛巳 甲子 丁卯")
        ns={n["id"]:n for n in g["载体"]}
        m=[m for m in s["合的权限候选"] if m["范围"]=="甲日卯时藏乙合庚释例"]
        self.assertEqual(len(m),1)
        q=m[0]
        self.assertEqual({(ns[i]["position"],ns[i]["stem"],ns[i]["where"]) for i in q["两载体"]},
                         {("年","庚","stem"),("时","乙","hidden")})
        self.assertEqual(q["类型"],"合杀候选")
        self.assertEqual(q["效力"],"欠定")
        self.assertTrue(all(e["关系"]=="杀攻身" and ns[e["源"]]["stem"]=="庚"
                            for e in q["可能受影响的边"]))
        self.assertTrue(any(n["stem"]=="辛" and n["十神"]=="正官" for n in ns.values()))
        self.assertTrue(all(e["作用"]=="待辨" for e in g["潜在关系"]))

    def test_not_generalized_to_arbitrary_hidden_pairs(self):
        _,s=inspect("庚申 辛巳 甲子 甲戌")
        self.assertFalse(any(m["范围"]=="甲日卯时藏乙合庚释例" for m in s["合的权限候选"]))

    def test_two_hidden_blades_preserve_competition(self):
        g,s=inspect("庚申 己卯 甲子 丁卯")
        ns={n["id"]:n for n in g["载体"]}
        m=[m for m in s["合的权限候选"] if m["范围"] in ("阳刃藏乙合庚特例","甲日卯时藏乙合庚释例")]
        self.assertEqual(len(m),2)
        shared=set(m[0]["两载体"])&set(m[1]["两载体"])
        self.assertEqual(len(shared),1)
        self.assertEqual(ns[next(iter(shared))]["stem"],"庚")
        self.assertTrue(any(set(r["共享载体"])==shared and r["排他性"]=="欠定" for r in s["共享合对"]))
        self.assertEqual(effect_counterfactual.inspect(g,s)["基线"]["实际用神"],"欠定")

if __name__=="__main__":
    unittest.main()
