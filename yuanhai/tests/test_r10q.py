# -*- coding: utf-8 -*-
"""R10q: day-blade scope and disputed food/spirit transformation."""
import unittest
from yuanhai.engine import paipan, shishen_profile, phase_effects, blade_control, heju, tuiyan

def inspect(p, dayun=None):
    c=paipan.build_chart_from_pillars(p.split())
    g=phase_effects.phase_graph(c,shishen_profile.build_profile(c),dayun)
    return blade_control.inspect(c,g)

class TestR10q(unittest.TestCase):
    def test_c014_exact_branch_target(self):
        r=inspect("壬申 壬子 戊午 乙卯")
        self.assertEqual(r["日刃"]["干支"],"戊午")
        self.assertEqual(r["日刃"]["载体类型"],"地支角色（非藏干十神）")
        rows=[x for x in r["官制刃"] if x["源"]["where"]=="stem"]
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["源"]["stem"],"乙")
        self.assertTrue(rows[0]["C014局部结构匹配"])
        self.assertEqual(rows[0]["实际制伏"],"欠定")

    def test_only_named_day_blades(self):
        r=inspect("壬申 壬子 戊辰 乙卯")
        self.assertIsNone(r["日刃"])
        self.assertFalse(r["官制刃"])
        r=inspect("戊午 戊午 戊午 甲寅")
        self.assertTrue(r["戊午月印刃另辨"])
        self.assertEqual(r["实际制伏"],"欠定")

    def test_phase_officer_not_natal_exact_case(self):
        r=inspect("戊午 戊午 戊午 甲寅","乙卯")
        hits=[x for x in r["官制刃"] if x["源"]["position"]=="大运"]
        self.assertTrue(hits)
        self.assertTrue(all(not x["C014局部结构匹配"] for x in hits))

    def test_chain(self):
        r=tuiyan.build_chain(["壬申","壬子","戊午","乙卯"],dayun_ganzhi="乙卯")
        s={x["step"]:x["finding"] for x in r["chain"]}
        self.assertTrue(s["病药·救应"]["官制日刃"]["官制刃"])
        self.assertTrue(any(x["源"]["position"]=="大运" for x in s["岁运引动"]["官制日刃"]["官制刃"]))

    def test_c005_no_unlicensed_transformation(self):
        c=paipan.build_chart_from_pillars(["乙巳","乙酉","癸酉","乙卯"])
        p=shishen_profile.build_profile(c)
        self.assertEqual(p["counts"]["食神"]["stem"],3)
        self.assertEqual(p["counts"].get("伤官",{}).get("total",0),0)
        self.assertNotIn("丑",[x["branch"] for x in c["pillars"]])
        self.assertFalse(any("巳酉丑" in x["局"] for x in heju.heju_profile(c)["三合"]))

if __name__=="__main__":
    unittest.main()
