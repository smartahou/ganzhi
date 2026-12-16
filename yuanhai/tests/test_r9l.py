# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from yuanhai.engine import nonlinear_effects as n, paipan, relations, tuiyan

class TestNonlinearEffects(unittest.TestCase):
    def test_all_20_clauses_exact(self):
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
        self.assertEqual(len(n.ROWS),20)
        for t,a,b,p,affected,q in n.ROWS:
            self.assertIn(q,raw)
            self.assertEqual(relations.relation(a,b),"克" if t=="T1" else "生")
            self.assertEqual(affected,b if t in ("T1","T2") else a)

    def test_generation_asymmetry(self):
        r=n.evaluate("水","木",facts=["水多"],interaction=True)
        self.assertEqual([x["条件状态"] for x in r["规则"]],["条件匹配（假设）","欠定","欠定"])
        self.assertEqual(r["规则"][0]["影响对象"],"木")
        r=n.evaluate("水","木",facts=["木盛","水强"],interaction=True)
        self.assertEqual([x["条件状态"] for x in r["规则"]],["欠定","条件匹配（假设）","条件匹配（假设）"])
        self.assertEqual(r["规则"][1]["影响对象"],"水")
        self.assertEqual(r["实际效力"],"欠定")

    def test_control_can_be_useful(self):
        r=n.evaluate("金","木",facts=["木旺"],interaction=True)
        self.assertEqual(r["规则"][0]["条件状态"],"条件匹配（假设）")
        self.assertEqual(r["规则"][0]["影响对象"],"木")
        self.assertEqual(r["实际喜忌"],"欠定")
        self.assertEqual(n.evaluate("金","木",facts=["木旺"])["规则"][0]["条件状态"],"欠定")
        self.assertEqual(n.evaluate("金","木",facts=["木旺"],interaction=False)["规则"][0]["条件状态"],"前提不满足")
        with self.assertRaises(ValueError):
            n.evaluate("水","木",facts=["水多"],denied=["水多"])

    def test_legacy_absent_target_explicit(self):
        chart=paipan.build_chart_from_pillars(["戊午","戊午","戊午","戊午"])
        r=n.inspect(chart)
        self.assertTrue(any(not c["双方载体存在"] for c in r["旧计数触发"]))
        for p in r["结构共存条件"]:
            self.assertTrue(all(chart["wuxing"]["raw_counts"][x]>0 for x in p["结构方向"]))
            self.assertTrue(all(x["条件状态"]=="欠定" for x in p["规则"]))

    def test_chain_and_no_count_activation(self):
        gzs=["辛亥","庚子","甲申","乙丑"]
        s=next(s for s in tuiyan.build_chain(gzs)["chain"] if s["step"]=="旺衰·强弱分层")
        r=s["finding"]["生克条件"]
        wm=next(x for x in r["结构共存条件"] if x["结构方向"]==["水","木"])
        self.assertEqual(wm["规则"][0]["前提"],"水多")
        self.assertEqual(wm["规则"][0]["条件状态"],"欠定")
