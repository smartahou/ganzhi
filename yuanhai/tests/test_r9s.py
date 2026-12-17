# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from yuanhai.engine import paipan, shishen_profile, phase_effects as p, tuiyan
from yuanhai.engine.effect_counterfactual import key


def graph(dayun=None,year=None):
    c=paipan.build_chart_from_pillars(["戊子","丁巳","甲辰","丙寅"])
    return p.phase_graph(c,shishen_profile.build_profile(c),dayun,year)

def node(g,pos,stem,where):
    return next(n["id"] for n in g["载体"] if (n["position"],n["stem"],n["where"])==(pos,stem,where))

def assume(e,s):
    return {"边":list(e),"状态":s,"理由":"指定原文读法的研究假设"}

class TestPhaseEffects(unittest.TestCase):
    def test_stable_natal_edges(self):
        b,a=graph("戊午"),graph("壬戌")
        be,ae=p.stable_edges(b),p.stable_edges(a)
        nat=lambda k: k[0][4] is None and k[1][4] is None
        self.assertEqual({k for k in be if nat(k)},{k for k in ae if nat(k)})
        rows=p.compare(b,a)["逐边变化"]
        self.assertTrue(any(r["变化"]=="新入结构" for r in rows))
        self.assertTrue(any(r["变化"]=="离开结构" for r in rows))
        self.assertFalse(any(r["变化"] in ("恢复（假设）","阻断（假设）") for r in rows))

    def test_exact_obstruction(self):
        g=graph("壬戌")
        u=(node(g,"大运","壬","stem"),node(g,"时","丙","stem"),"偏印夺食")
        d=(u[1],node(g,"月","戊","hidden"),"食神生财")
        a=[assume(u,"有效")]
        self.assertEqual(p.obstruction(g,u,d,a)["结论"],"欠定")
        r=p.obstruction(g,u,d,a,strong_read=True)
        self.assertEqual(r["结论"],"条件推得失效")
        self.assertEqual([x["边"] for x in r["新增条件假设"]],[list(d)])
        self.assertEqual(p.obstruction(g,u,d,[*a,assume(d,"有效")],strong_read=True)["结论"],"假设冲突")
        self.assertEqual(p.obstruction(g,u,d,[assume(u,"失效")],strong_read=True)["结论"],"欠定")
        other=(node(g,"月","丁","stem"),d[1],"伤官生财")
        with self.assertRaises(ValueError):
            p.obstruction(g,u,other,a,strong_read=True)

    def test_phase_comparison_not_auto_recovery(self):
        b,a=graph("戊午"),graph("壬戌")
        def edge(g):
            return (node(g,"时","丙","stem"),node(g,"月","戊","hidden"),"食神生财")
        e1,e2=edge(b),edge(a)
        def change(x,y,xa,ya):
            return next(r["变化"] for r in p.compare(x,y,xa,ya)["逐边变化"]
                        if r["稳定边"][0][:3]==["时","丙","stem"] and r["稳定边"][1][:3]==["月","戊","hidden"] and r["稳定边"][2]=="食神生财")
        self.assertEqual(change(b,a,[assume(e1,"有效")],[assume(e2,"失效")]),"阻断（假设）")
        self.assertEqual(change(a,b,[assume(e2,"失效")],[]),"欠定")
        self.assertEqual(change(a,b,[assume(e2,"失效")],[assume(e1,"有效")]),"恢复（假设）")

    def test_c024_anchors_and_phase_layers(self):
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
        i=raw.index("【戊子，丁巳，甲辰，丙寅】")
        para=raw[i:].split("\n\n")[0]
        for q in ("并透出丙丁火，生其月中之戊土","壬戌运有壬剋丙","大忌壬水剋火，则火不能生甲木之土财也"):
            self.assertIn(q,para)
        self.assertIn("然壬剋丙火，丙火不能生甲木之土财",raw)
        g=graph("壬戌","壬辰")
        self.assertNotEqual(node(g,"大运","壬","stem"),node(g,"流年","壬","stem"))
        self.assertNotEqual(next(n["稳定标识"] for n in g["载体"] if n["position"]=="大运" and n["where"]=="stem"),next(n["稳定标识"] for n in g["载体"] if n["position"]=="流年" and n["where"]=="stem"))
