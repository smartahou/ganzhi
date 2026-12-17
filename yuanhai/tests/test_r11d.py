# -*- coding: utf-8 -*-
"""R11d: fixed intact-route guard audit, not autonomous case prediction."""
import unittest
from yuanhai.engine import effect_paths, use_candidates, use_arbitration, paipan, shishen_profile, phase_effects
from yuanhai.tests.test_r9p import a, row, node

def graph(p,dayun=None,year=None):
    c=paipan.build_chart_from_pillars(p.split())
    return phase_effects.phase_graph(c,shishen_profile.build_profile(c),dayun,year)

def simple():
    def n(stem,pos):
        return {"stem":stem,"position":pos,"where":"stem","qi":None}
    return effect_paths.analyze_paths({"偏财":[n("戊","年"),n("戊","月")],
        "食神":[n("丙","时")],"比肩":[n("甲","年")]},day_stem="甲")

class TestR11d(unittest.TestCase):
    def test_wealth_protection_three_states(self):
        g=simple()
        for state,expected in ((None,"待证"),("有效","全部所检路线受阻"),("失效","至少一条所检条件满足")):
            aa=[a(2,0,"食神生财"),a(2,1,"食神生财")]
            if state:
                aa.append(a(3,0,"比劫分财",state))
            r=use_candidates.compare(g,assumptions=aa,wealth_capacity="能任财")
            self.assertEqual(row(r,0)["局部汇总"],expected)
            self.assertEqual(row(r,1)["局部汇总"],"待证")
            self.assertEqual(r["实际用神"],"欠定")
            g0=use_arbitration.inspect(g,selected_use=0,assumptions=aa)
            self.assertEqual(len(g0["护用局部裁决"]),1)
            self.assertEqual(g0["护用局部裁决"][0]["作用边"],[3,0,"比劫分财"])
            self.assertEqual(g0["护用局部裁决"][0]["状态"],state or "欠定")
    
    def test_c013_food_damage_guard(self):
        g=graph("甲戌 丙寅 甲戌 壬申")
        food=node(g,"月","丙","stem")
        press=node(g,"时","壬","stem")
        r=use_candidates.compare(g,strength="身旺",assumptions=[a(press,food,"偏印夺食")])
        f=row(r,food)
        self.assertTrue(f["所检路线"])
        self.assertEqual(f["局部汇总"],"全部所检路线受阻")
        self.assertTrue(all(any(c["边"]==[[press,food,"偏印夺食"]] for c in x["冲突条件"]) for x in f["所检路线"]))
    
    def test_c018_print_damage_guard(self):
        g=graph("庚子 戊寅 戊子 丁巳")
        w=node(g,"年","癸","hidden")
        p=node(g,"时","丁","stem")
        r=use_candidates.compare(g,assumptions=[a(w,p,"财克印")])
        self.assertEqual(row(r,p)["局部汇总"],"全部所检路线受阻")
        self.assertEqual(r["实际用神"],"欠定")
    
    def test_c024_food_loss_does_not_rule_out_other_wealth_routes(self):
        g=graph("戊子 丁巳 甲辰 丙寅","壬戌")
        p=node(g,"大运","壬","stem")
        f=node(g,"时","丙","stem")
        sh=node(g,"月","丁","stem")
        w=node(g,"年","戊","stem")
        # A L460 names loss of 丙's ability to generate wealth. The exact
        # year 戊 endpoint is a selected projection, not all 土财.
        r=use_candidates.compare(g,assumptions=[a(p,f,"偏印夺食"),a(f,w,"食神生财","失效")])
        self.assertEqual(row(r,f)["局部汇总"],"全部所检路线受阻")
        wr=row(r,w)
        def uses_source(route,src):
            return any(c["边"] and c["边"][0][0]==src and c["要求"]=="全部有效"
                       for k in ("已满足条件","冲突条件","未决条件") for c in route[k])
        self.assertEqual(next(x["状态"] for x in wr["所检路线"] if uses_source(x,f)),"局部受阻")
        self.assertEqual(next(x["状态"] for x in wr["所检路线"] if uses_source(x,sh)),"待证")
        self.assertEqual(r["实际用神"],"欠定")

if __name__=="__main__":
    unittest.main()
