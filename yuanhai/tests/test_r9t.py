# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from yuanhai.engine import paipan, shishen_profile, phase_effects, rescue_constraints as r, tuiyan

def graph(p=None,dayun=None):
    c=paipan.build_chart_from_pillars(p or ["戊子","丁巳","甲辰","丙寅"])
    return phase_effects.phase_graph(c,shishen_profile.build_profile(c),dayun)

def node(g,pos,stem,where="stem"):
    return next(n["id"] for n in g["载体"] if (n["position"],n["stem"],n["where"])==(pos,stem,where))

def path(g):
    w=node(g,"年","戊")
    k=node(g,"大运","壬")
    f=node(g,"时","丙")
    return (w,k,"财克印"),(k,f,"偏印夺食"),(f,w,"食神生财")

def a(e,v):
    return {"边":list(e),"状态":v,"理由":"研究性独立假设"}

class TestRescueConstraints(unittest.TestCase):
    def test_counterexample_to_presence_guarantee(self):
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
        self.assertIn("壬来剋丙，须要戊字当头",raw)
        self.assertIn("癸去伤丁，却喜己来相制",raw)
        i=raw.index("【戊子，丁巳，甲辰，丙寅】")
        self.assertIn("壬戌运有壬剋丙",raw[i:].split("\n\n")[0])
        g=graph(dayun="壬戌")
        w,h,o=path(g)
        self.assertTrue(any(x["同一财闭环"] and x["救边"]==list(w) for x in r.inspect(g)["路径"]))
        result=r.compare(g,w,h,o,[a(h,"有效")],strong_rescue=True)
        self.assertEqual(result["相容组合"],2)
        self.assertEqual(result["逐边结论"][0]["状态"],"约束下失效")
        self.assertEqual(result["实际救应"],"欠定")

    def test_rescue_not_recovery(self):
        g=graph(dayun="壬戌")
        w,h,o=path(g)
        base=r.compare(g,w,h,o,[a(w,"有效")])
        self.assertEqual(base["相容组合"],4)
        self.assertEqual(base["逐边结论"][1]["状态"],"欠定")
        result=r.compare(g,w,h,o,[a(w,"有效")],strong_rescue=True,strong_obstruction=True)
        self.assertEqual(result["相容组合"],2)
        self.assertEqual(result["逐边结论"][1]["状态"],"约束下失效")
        self.assertEqual(result["原作用结论"],"欠定")
        for v in ("有效","失效"):
            x=r.compare(g,w,h,o,[a(w,"有效"),a(o,v)],strong_rescue=True,strong_obstruction=True)
            self.assertEqual(x["相容组合"],1)
            self.assertEqual(x["实际恢复"],"欠定")

    def test_conflicting_and_harm(self):
        g=graph(dayun="壬戌")
        w,h,o=path(g)
        self.assertEqual(r.compare(g,w,h,o,[a(w,"有效"),a(h,"有效")],strong_rescue=True)["相容组合"],0)
        x=r.compare(g,w,h,o,[a(h,"有效")],strong_obstruction=True)
        self.assertEqual(x["原作用结论"],"约束下失效")
        self.assertEqual(x["逐边结论"][0]["状态"],"欠定")

    def test_yi_template_without_p024_extrapolation(self):
        g=graph(["己卯","癸酉","乙卯","丁亥"])
        p=next(x for x in r.inspect(g)["路径"] if x["同一财闭环"])
        self.assertFalse(p["P024完全阻断适用候选"])
        with self.assertRaises(ValueError):
            r.compare(g,p["救边"],p["害边"],p["原作用"],strong_obstruction=True)
        self.assertEqual(r.compare(g,p["救边"],p["害边"],p["原作用"])["相容组合"],8)

    def test_integration_no_automatic_rescue(self):
        result=tuiyan.build_chain(["戊子","丁巳","甲辰","丙寅"],dayun_ganzhi="壬戌")
        s=next(s for s in result["chain"] if s["step"]=="岁运引动")
        self.assertTrue(s["finding"]["救应作用路径"]["路径"])
        self.assertEqual(s["finding"]["救应作用路径"]["实际救应"],"欠定")
