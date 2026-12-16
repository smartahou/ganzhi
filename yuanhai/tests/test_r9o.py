# -*- coding: utf-8 -*-
import unittest
from pathlib import Path
from yuanhai.engine import paipan, shishen_profile, effect_paths, use_arbitration as u, tuiyan
from yuanhai.engine.effect_counterfactual import key


def graph(p):
    c=paipan.build_chart_from_pillars(p)
    return effect_paths.analyze_paths(shishen_profile.build_profile(c)["positions"],day_stem=c["day_master"]["stem"])

def node(g, pos, stem, where):
    return next(n["id"] for n in g["载体"] if (n["position"],n["stem"],n["where"])==(pos,stem,where))

def assume(a,b,relation,state="有效"):
    return {"边":[a,b,relation],"状态":state,"理由":"原典重构的条件假设"}

class TestUseArbitration(unittest.TestCase):
    def test_c018_specific_print_and_wealth(self):
        g=graph(["庚子","戊寅","戊子","丁巳"])
        i=node(g,"时","丁","stem")
        w=node(g,"年","癸","hidden")
        k=node(g,"月","甲","hidden")
        b=node(g,"日","戊","stem")
        a=[assume(w,i,"财克印"),assume(w,k,"财生杀"),assume(k,b,"杀攻身")]
        r=u.inspect(g,strength="身弱",selected_use=i,assumptions=a)
        hits=[x for x in r["护用局部裁决"] if x["状态"]=="有效"]
        self.assertEqual(len(hits),1)
        self.assertEqual(hits[0]["作用边"],[w,i,"财克印"])
        self.assertIn("处理此财克印",hits[0]["裁决"])
        self.assertTrue(any(x["状态"]=="欠定" for x in r["护用局部裁决"]))
        r=u.inspect(g,selected_use=w,assumptions=a)
        self.assertTrue(any("党杀攻身" in x["裁决"] for x in r["护用局部裁决"]))
        self.assertEqual(r["实际用神"],"欠定")

    def test_print_route_not_exclusive(self):
        g=graph(["庚子","戊寅","戊子","丁巳"])
        i=node(g,"时","丁","stem")
        w=node(g,"年","癸","hidden")
        k=node(g,"月","甲","hidden")
        b=node(g,"日","戊","stem")
        a=[assume(k,i,"杀生印"),assume(i,b,"印生身"),assume(k,b,"杀攻身"),assume(w,i,"财克印")]
        r=u.inspect(g,strength="身弱",selected_use=i,assumptions=a)
        row=next(x for x in r["逐杀选路"] if x["七杀"]["id"]==k)
        self.assertEqual(row["攻身状态"],"有效")
        self.assertTrue(any(x.get("局部取用","").startswith("所选印") for x in row["路线"]))
        self.assertTrue(any("处理此财克印" in x["裁决"] for x in r["护用局部裁决"]))
        a[1]=assume(i,b,"印生身","失效")
        r=u.inspect(g,strength="身弱",selected_use=i,assumptions=a)
        row=next(x for x in r["逐杀选路"] if x["七杀"]["id"]==k)
        self.assertTrue(any(x["路线"]=="杀印生身" and x["印"]==i and x["局部取用"]=="不裁" for x in row["路线"]))

    def test_c009_he_not_force_attack_off(self):
        g=graph(["辛丑","乙未","乙卯","丙子"])
        k=node(g,"年","辛","stem")
        a=node(g,"时","丙","stem")
        r=u.inspect(g,strength="身旺",assumptions=[assume(a,k,"合杀")])
        row=next(x for x in r["逐杀选路"] if x["七杀"]["id"]==k)
        self.assertEqual(row["攻身状态"],"欠定")
        self.assertTrue(any(x["路线"]=="合杀" and x["条件状态"]=="有效" for x in row["路线"]))

    def test_c024_hidden_killer_not_blanket_control(self):
        p=["戊子","丁巳","甲辰","丙寅"]
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
        idx=raw.index("【"+"，".join(p)+"】")
        passage=raw[idx:].split("\n\n")[0]
        self.assertIn("取戊土为财",passage)
        g=graph(p)
        killers=[n for n in g["载体"] if n["十神"]=="偏官"]
        self.assertTrue(killers)
        self.assertTrue(all(n["where"]=="hidden" for n in killers))
        s=next(s for s in tuiyan.build_chain(p)["chain"] if s["step"]=="用神·去留")
        self.assertNotIn("先论制杀",s["finding"]["主导"])
        self.assertTrue(s["finding"]["局部取用裁决"]["逐杀选路"])
        self.assertEqual(s["finding"]["局部取用裁决"]["实际用神"],"欠定")

    def test_validation(self):
        g=graph(["庚子","戊寅","戊子","丁巳"])
        with self.assertRaises(ValueError):
            u.inspect(g,selected_use=999)
        with self.assertRaises(ValueError):
            u.inspect(g,strength="中和")
