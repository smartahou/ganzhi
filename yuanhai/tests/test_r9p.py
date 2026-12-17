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

class TestUseCandidates(unittest.TestCase):
    def test_c024_wealth_alternatives(self):
        p=["戊子","丁巳","甲辰","丙寅"]
        g=graph(p)
        w=node(g,"年","戊","stem")
        sh=node(g,"月","丁","stem")
        food=node(g,"时","丙","stem")
        guards=[a(e["源"],e["目标"],"财生杀","失效") for e in g["潜在关系"]
                if e["源"]==w and e["关系"]=="财生杀"]
        # This is an explicit intact-route scenario, not a claim that the
        # original case's peer edges were actually disabled.
        guards += [a(e["源"],e["目标"],"比劫分财","失效") for e in g["潜在关系"]
                   if e["目标"]==w and e["关系"]=="比劫分财"]
        r=u.compare(g,strength="身旺",assumptions=guards+[a(sh,w,"伤官生财"),a(food,w,"食神生财","失效")])
        wr=row(r,w)
        self.assertEqual(wr["局部汇总"],"至少一条所检条件满足")
        paths={x["方案"]:x["状态"] for x in wr["所检路线"] if any(
            c["边"][0][0] in (sh,food) and c["要求"]=="全部有效"
            for c in x["已满足条件"]+x["冲突条件"]+x["未决条件"])}
        self.assertEqual(paths["伤官生财且所检党杀路径不贯通及此财未受分夺"],"所检条件满足")
        self.assertEqual(paths["食神生财且所检党杀路径不贯通及此财未受分夺"],"局部受阻")
        self.assertEqual(r["实际用神"],"欠定")
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
        self.assertIn("如丁火旺，能生土财",raw)
        self.assertIn("取戊土为财",raw)

    def test_c018_same_assumptions_both_routes(self):
        g=graph(["庚子","戊寅","戊子","丁巳"])
        w=node(g,"年","癸","hidden")
        i=node(g,"时","丁","stem")
        k=node(g,"月","甲","hidden")
        b=node(g,"日","戊","stem")
        r=u.compare(g,strength="身弱",assumptions=[a(w,i,"财克印"),a(w,k,"财生杀"),a(k,b,"杀攻身"),a(i,b,"印生身")])
        ir=row(r,i)
        self.assertEqual(ir["局部汇总"],"全部所检路线受阻")
        self.assertEqual(ir["所检路线"][0]["冲突条件"][0]["边"],[[w,i,"财克印"]])
        wr=row(r,w)
        self.assertTrue(wr["所检路线"])
        self.assertEqual(wr["局部汇总"],"全部所检路线受阻")
        self.assertTrue(all(any(c["边"]==[[w,k,"财生杀"],[k,b,"杀攻身"]] for c in x["冲突条件"]) for x in wr["所检路线"]))
        self.assertEqual(r["实际用神"],"欠定")

    def test_unknown_never_passes(self):
        g=graph(["戊子","丁巳","甲辰","丙寅"])
        r=u.compare(g,strength="身旺")
        self.assertIsNone(r["玄机赋限定取舍"])
        self.assertTrue(all(x["局部汇总"] in ("待证","未涵盖其取用方式") for x in r["逐载体比较"]))
        self.assertTrue(all(x["玄机赋取舍"]=="未裁" for x in r["逐载体比较"]))
        for s,f in (("身旺","财"),("身弱","印")):
            x=u.compare(g,strength=s,manifested=True)
            self.assertEqual(x["玄机赋限定取舍"],f)
            self.assertTrue(all((r["玄机赋取舍"]=="符合该分支")== (r["族"]==f) for r in x["逐载体比较"]))
            self.assertEqual(x["实际用神"],"欠定")

    def test_negative_path_requires_both_edges(self):
        g=graph(["戊子","丁巳","甲辰","丙寅"])
        w=node(g,"年","戊","stem")
        k=node(g,"月","庚","hidden")
        b=node(g,"日","甲","stem")
        for attack,expected in ((None,"欠定"),("有效","受阻"),("失效","满足")):
            assumptions=[a(w,k,"财生杀")]
            if attack:
                assumptions.append(a(k,b,"杀攻身",attack))
            path=row(u.compare(g,assumptions=assumptions),w)["所检路线"][0]
            c=next(c for field in ("冲突条件","未决条件","已满足条件") for c in path[field]
                   if c["边"]==[[w,k,"财生杀"],[k,b,"杀攻身"]])
            self.assertEqual(c["状态"],expected)

    def test_integration_and_validation(self):
        s=next(s for s in tuiyan.build_chain(["戊子","丁巳","甲辰","丙寅"])["chain"] if s["step"]=="用神·去留")
        self.assertEqual(s["finding"]["取用方案比较"]["实际用神"],"欠定")
        g=graph(["甲寅","甲寅","甲寅","甲寅"])
        with self.assertRaises(ValueError):
            u.compare(g,manifested=True)
        with self.assertRaises(ValueError):
            u.compare(g,strength="中和")
