# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import paipan, shishen_profile, phase_effects, tuiyan

# Constructed structural fixture, not a historical case or an actual birth record.
P = ["乙酉", "辛巳", "癸丑", "乙卯"]

def inspect(dayun=None, year=None):
    c = paipan.build_chart_from_pillars(P)
    p = shishen_profile.build_profile(c)
    return phase_effects.combination_changes(
        phase_effects.phase_graph(c, p), phase_effects.phase_graph(c, p, dayun, year))

class TestR10c(unittest.TestCase):
    def test_new_pairs(self):
        r = inspect("戊寅", "丙午")
        self.assertEqual(len(r["合对变化"]), 2)
        self.assertEqual({x["类型"] for x in r["合对变化"]}, {"日主自合", "一般五合"})
        self.assertTrue(all(x["变化"] == "岁运新入" and x["实际效力"] == x["合化"] == "欠定"
                            for x in r["合对变化"]))
        self.assertFalse(r["共享竞争"])

    def test_shared_new_pair(self):
        r = inspect("庚辰")
        self.assertEqual(len(r["合对变化"]), 2)
        self.assertEqual(len(r["共享竞争"]), 1)
        self.assertEqual(r["共享竞争"][0]["排他性"], "欠定")
        self.assertTrue(r["共享竞争"][0]["涉及新增合对"])

    def test_existing_pair_stable(self):
        c = paipan.build_chart_from_pillars(["辛丑", "乙未", "乙卯", "丙子"])
        p = shishen_profile.build_profile(c)
        r = phase_effects.combination_changes(phase_effects.phase_graph(c,p),
                                              phase_effects.phase_graph(c,p,"庚辰"))
        self.assertTrue(any(x["变化"] == "原局已见" and x["类型"] == "合杀候选" for x in r["合对变化"]))
        self.assertTrue(all(x["实际效力"] == "欠定" for x in r["合对变化"]))

    def test_s11(self):
        r = tuiyan.build_chain(P, dayun_ganzhi="戊寅", liunian_ganzhi="丙午")
        f = next(s["finding"] for s in r["chain"] if s["step"] == "岁运引动")
        self.assertEqual(len(f["天干合对变化"]["合对变化"]), 2)

if __name__ == "__main__":
    unittest.main()
