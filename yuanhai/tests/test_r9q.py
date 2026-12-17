# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from yuanhai.engine import paipan, shishen_profile, effect_paths, use_candidates as u, tuiyan

def graph(p):
    c=paipan.build_chart_from_pillars(p)
    return effect_paths.analyze_paths(shishen_profile.build_profile(c)["positions"],day_stem=c["day_master"]["stem"])

def node(g,pos,stem,where):
    return next(n["id"] for n in g["载体"] if (n["position"],n["stem"],n["where"])==(pos,stem,where))

def a(src,dst,rel,state="有效"):
    return {"边":[src,dst,rel],"状态":state,"理由":"显式研究假设"}

def row(r,i):
    return next(x for x in r["逐载体比较"] if x["载体"]["id"]==i)

class TestSixRoutes(unittest.TestCase):
    def test_officer_distinct_targets(self):
        g=graph(["戊子","辛酉","甲寅","丁卯"])
        w=node(g,"年","戊","stem")
        o=node(g,"月","辛","stem")
        oh=node(g,"月","辛","hidden")
        sh=node(g,"时","丁","stem")
        r=u.compare(g,assumptions=[a(w,o,"财生官"),a(sh,o,"伤官伤官星")])
        self.assertEqual(row(r,o)["所检路线"][0]["状态"],"局部受阻")
        self.assertEqual(row(r,oh)["所检路线"][0]["状态"],"待证")
        self.assertIn(oh,r["六格路线汇总"]["官"]["月令锚点ID"])
        self.assertNotIn(o,r["六格路线汇总"]["官"]["月令锚点ID"])

    def test_killer_adequacy_required(self):
        g=graph(["丙寅","庚申","甲子","丙寅"])
        k=node(g,"月","庚","stem")
        f=node(g,"年","丙","stem")
        for adequacy,expected in ((None,"待证"),("得宜","所检条件满足"),("太过","局部受阻"),("有制但不足","局部受阻")):
            r=u.compare(g,assumptions=[a(f,k,"食伤制杀")],adequacy={} if adequacy is None else {k:adequacy})
            p=next(p for p in row(r,k)["所检路线"] if any(c["边"]==[[f,k,"食伤制杀"]] for field in ("冲突条件","未决条件","已满足条件") for c in p[field]))
            self.assertEqual(p["状态"],expected)

    def test_food_damage(self):
        g=graph(["甲戌","丙寅","甲戌","壬申"])
        f=node(g,"月","丙","stem")
        p=node(g,"时","壬","stem")
        r=u.compare(g,strength="身旺",assumptions=[a(p,f,"偏印夺食")])
        self.assertTrue(row(r,f)["所检路线"])
        self.assertEqual(row(r,f)["局部汇总"],"全部所检路线受阻")

    def test_shangguan_route_not_blanket(self):
        g=graph(["戊子","丁巳","甲辰","丙寅"])
        sh=node(g,"月","丁","stem")
        w=node(g,"年","戊","stem")
        r=u.compare(g,strength="身旺",assumptions=[a(sh,w,"伤官生财")])
        self.assertEqual(row(r,sh)["局部汇总"],"至少一条所检条件满足")
        self.assertEqual(r["实际用神"],"欠定")
        self.assertEqual(row(u.compare(g,strength="身弱",assumptions=[a(sh,w,"伤官生财")]),sh)["局部汇总"],"全部所检路线受阻")

    def test_six_families_integration(self):
        s=next(s for s in tuiyan.build_chain(["戊子","辛酉","甲寅","丁卯"])["chain"] if s["step"]=="用神·去留")
        r=s["finding"]["取用方案比较"]
        self.assertEqual(set(r["六格路线汇总"]),set(("官","杀","财","印","食神","伤官")))
        self.assertEqual(r["实际用神"],"欠定")
        self.assertTrue(all(x["满足路线数"]==0 for x in r["六格路线汇总"].values()))
        with self.assertRaises(ValueError):
            u.compare(graph(["戊子","辛酉","甲寅","丁卯"]),adequacy={999:"得宜"})
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
        for q in ("用之为官，不可伤","食神有气胜财官","七杀却宜制伏","月令通官，柱中遇财"):
            self.assertIn(q,raw)
