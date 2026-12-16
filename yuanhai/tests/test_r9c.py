# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import paipan, shishen_profile, effect_paths, action_scope, tuiyan


class TestActionScope(unittest.TestCase):
    def inspect(self, gzs):
        c = paipan.build_chart_from_pillars(gzs)
        p = shishen_profile.build_profile(c)
        g = effect_paths.analyze_paths(p["positions"], day_stem=c["day_master"]["stem"])
        return action_scope.inspect(c, g)

    def test_explicit_c009_pair(self):
        r = self.inspect(["辛丑", "乙未", "乙卯", "丙子"])
        m = next(x for x in r["合的权限候选"] if x["类型"] == "合杀候选")
        self.assertEqual({r["载体"][i]["stem"] for i in m["两载体"]}, {"丙","辛"})
        self.assertTrue(m["可能受影响的边"])
        self.assertIn("身旺条件另证", m["待证条件"])
        self.assertEqual(m["效力"], "欠定")

    def test_hidden_blade_scope(self):
        r = self.inspect(["庚申", "己卯", "甲寅", "丙寅"])
        self.assertTrue(any(x["范围"] == "阳刃藏乙合庚特例" for x in r["合的权限候选"]))
        # Same concealed stem in 辰 is not the named 卯月 blade example.
        q = self.inspect(["庚申", "戊辰", "甲寅", "丙寅"])
        self.assertFalse(any(x["范围"] == "阳刃藏乙合庚特例" for x in q["合的权限候选"]))

    def test_day_self_combination_not_rescue(self):
        r = self.inspect(["庚申", "甲寅", "乙卯", "庚辰"])
        self.assertTrue(any(x["类型"] == "日主自合" for x in r["合的权限候选"]))
        self.assertFalse(any(x["类型"] == "合杀候选" for x in r["合的权限候选"]))

    def test_multiple_pairs_same_carrier(self):
        r = self.inspect(["丙寅", "辛卯", "乙卯", "丙子"])
        self.assertTrue(r["共享合对"])
        self.assertTrue(all(x["排他性"] == "欠定" for x in r["共享合对"]))

    def test_upstream_object(self):
        r = self.inspect(["甲戌", "丙寅", "甲戌", "壬申"])
        self.assertTrue(any(x["上游关系"]["关系"] == "偏印夺食"
                            and x["下游关系"]["关系"] == "食伤制杀"
                            and x["上游关系"]["目标"] == x["下游关系"]["源"]
                            for x in r["上游制约"]))
        self.assertEqual(r["全局作用优先级"], "欠定")

    def test_two_killers_not_one_target(self):
        r = self.inspect(["甲午", "丙寅", "庚子", "丙子"])
        visible = [x for x in r["逐杀审查"] if r["载体"][x["七杀载体"]]["where"] == "stem"]
        self.assertEqual(len(visible), 2)
        self.assertNotEqual(visible[0]["七杀载体"], visible[1]["七杀载体"])
        for x in visible:
            self.assertTrue(all(e["目标"] == x["七杀载体"] for e in x["制杀候选"]))

    def test_chain(self):
        r = tuiyan.build_chain(["辛丑", "乙未", "乙卯", "丙子"])
        s = next(s for s in r["chain"] if s["step"] == "病药·救应")
        self.assertTrue(s["finding"]["作用权限"]["合的权限候选"])


if __name__ == "__main__":
    unittest.main()
