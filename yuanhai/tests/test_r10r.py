# -*- coding: utf-8 -*-
"""R10r: competing structural filters are not efficacy rules."""
import unittest
from yuanhai.engine import paipan, shishen_profile, phase_effects, action_scope, heju

def graph(p):
    c=paipan.build_chart_from_pillars(p.split())
    return c,phase_effects.phase_graph(c,shishen_profile.build_profile(c))

def control_pairs(g):
    nodes={n["id"]:n for n in g["载体"]}
    return [(nodes[e["源"]],nodes[e["目标"]]) for e in g["潜在关系"] if e["关系"]=="食伤制杀"]

class TestR10r(unittest.TestCase):
    def test_c010_main_qi_is_not_sufficient(self):
        c,g=graph("甲午 丙寅 庚子 丙子")
        pairs=control_pairs(g)
        self.assertEqual(len(pairs),6)
        self.assertEqual(len([1 for a,b in pairs if b["where"]=="stem"]),4)
        self.assertTrue(all(a["stem"]=="癸" and a["where"]=="hidden" and a["qi"]=="本气" for a,b in pairs))
        self.assertEqual({a["position"] for a,b in pairs},{"日","时"})
        self.assertFalse(any(a["where"]=="stem" for a,b in pairs))
        self.assertTrue(all(e["作用"]=="待辨" for e in g["潜在关系"] if e["关系"]=="食伤制杀"))
        self.assertTrue(any("子午" in str(x) or "午子" in str(x) for x in heju.heju_profile(c)["六冲"]))

    def test_c011_same_hidden_stem_different_permission(self):
        c,g=graph("丁巳 戊申 壬子 戊申")
        s=action_scope.inspect(c,g)
        matches=[m for m in s["合的权限候选"] if m["范围"]=="壬日坐子藏癸合戊特例"]
        self.assertEqual(len(matches),2)
        ns={n["id"]:n for n in g["载体"]}
        self.assertTrue(all(any(ns[i]["stem"]=="癸" and ns[i]["position"]=="日" and ns[i]["qi"]=="本气"
                                for i in m["两载体"]) for m in matches))
        self.assertTrue(all(m["效力"]=="欠定" for m in matches))

    def test_c018_visible_control_is_not_proof_of_no_attack(self):
        c,g=graph("庚子 戊寅 戊子 丁巳")
        pairs=control_pairs(g)
        self.assertTrue(any(a["stem"]=="庚" and a["where"]=="stem" and b["stem"]=="甲" and
                            b["position"]=="月" and b["where"]=="hidden" for a,b in pairs))
        ns={n["id"]:n for n in g["载体"]}
        self.assertTrue(any(e["关系"]=="杀攻身" and ns[e["源"]]["stem"]=="甲" and
                            ns[e["源"]]["position"]=="月" for e in g["潜在关系"]))
        self.assertTrue(all(e["作用"]=="待辨" for e in g["潜在关系"]))

if __name__=="__main__":
    unittest.main()
