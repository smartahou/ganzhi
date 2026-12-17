# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import paipan, shishen_profile, effect_paths, action_scope

def inspect(pillars):
    c = paipan.build_chart_from_pillars(pillars)
    g = effect_paths.analyze_paths(shishen_profile.build_profile(c)["positions"],
                                  day_stem=c["day_master"]["stem"])
    return g, action_scope.inspect(c, g)

class TestR10b(unittest.TestCase):
    def test_c011_concealed_gui_candidates(self):
        g, r = inspect(["丁巳", "戊申", "壬子", "戊申"])
        pairs = [x for x in r["合的权限候选"] if x["范围"] == "壬日坐子藏癸合戊特例"]
        self.assertEqual(len(pairs), 2)
        self.assertTrue(all(x["类型"] == "合杀候选" and x["效力"] == "欠定" for x in pairs))
        self.assertEqual(len(set(pairs[0]["两载体"]) & set(pairs[1]["两载体"])), 1)
        self.assertTrue(all(x["可能受影响的边"] for x in pairs))
        self.assertTrue(all(e["作用"] == "待辨" for e in g["潜在关系"]))
        self.assertTrue(any(x["类型"] == "日主自合" for x in r["合的权限候选"]))

    def test_no_generalized_hidden_gui_combination(self):
        _, r = inspect(["丁巳", "戊申", "壬辰", "戊申"])
        self.assertFalse(any(x["范围"] == "壬日坐子藏癸合戊特例" for x in r["合的权限候选"]))

    def test_c015_m_variant_shared_yi(self):
        g, r = inspect(["庚申", "己卯", "甲寅", "庚午"])
        pairs = [x for x in r["合的权限候选"] if x["范围"] == "阳刃藏乙合庚特例"]
        self.assertEqual(len(pairs), 2)
        self.assertEqual(len(set(pairs[0]["两载体"]) & set(pairs[1]["两载体"])), 1)
        self.assertTrue(all(x["效力"] == "欠定" for x in pairs))
        self.assertTrue(all(e["作用"] == "待辨" for e in g["潜在关系"]))

    def test_c010_structure_not_proof_of_control(self):
        g, r = inspect(["甲午", "丙寅", "庚子", "丙子"])
        nodes = {x["id"]: x for x in g["载体"]}
        edges = [e for e in g["潜在关系"] if e["关系"] == "食伤制杀"
                 and nodes[e["源"]]["stem"] == "癸"
                 and nodes[e["目标"]]["stem"] == "丙" and nodes[e["目标"]]["where"] == "stem"]
        self.assertEqual(len(edges), 4)
        self.assertTrue(all(e["作用"] == "待辨" for e in edges))

if __name__ == "__main__":
    unittest.main()
