# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import effect_paths,alternative_use as alt,use_candidates,paipan,shishen_profile,phase_effects
from yuanhai.tools import r11r_alternative_audit as audit

def a(e,state="有效"):
    return {"边":[e["源"],e["目标"],e["关系"]],"状态":state,"理由":"明确反事实"}

class TestR11r(unittest.TestCase):
    def test_wealth_without_food(self):
        g=effect_paths.analyze_paths({"正财":[{"stem":"己","position":"年","where":"stem","qi":None}]},day_stem="甲")
        old=use_candidates.compare(g)
        self.assertEqual(old["逐载体比较"][0]["所检路线"],[])
        x=alt.inspect(g)["直接任财路线"][0]
        self.assertEqual(x["状态"],"待证")
        i=x["载体"]["id"]
        self.assertEqual(x["可选生财边"],[])
        r=alt.inspect(g,timely_wealth={i:True},wealth_capacity="能任财")
        self.assertEqual(r["直接任财路线"][0]["状态"],"所检条件满足")
        self.assertEqual(r["实际用神"],"欠定")
        self.assertEqual(alt.inspect(g,timely_wealth={i:True})["直接任财路线"][0]["状态"],"待证")
        self.assertEqual(alt.inspect(g,timely_wealth={i:True},wealth_capacity="不能任财")["直接任财路线"][0]["状态"],"局部受阻")

    def test_wealth_guard_not_relaxed(self):
        g=effect_paths.analyze_paths({"正财":[{"stem":"己","position":"年","where":"stem","qi":None}],
          "劫财":[{"stem":"乙","position":"时","where":"stem","qi":None}]},day_stem="甲")
        w=alt.inspect(g)["直接任财路线"][0]["载体"]["id"]
        e=next(x for x in g["潜在关系"] if x["关系"]=="比劫分财")
        for state,expected in ((None,"待证"),("有效","局部受阻"),("失效","所检条件满足")):
            r=alt.inspect(g,timely_wealth={w:True},wealth_capacity="能任财",assumptions=[a(e,state)] if state else [])
            self.assertEqual(r["直接任财路线"][0]["状态"],expected)

    def test_print_guard_independent_of_body_generation(self):
        g=audit.graph(["戊申","辛酉","甲寅","丁卯"])
        r=alt.inspect(g)["印护官路线"][0]
        o=r["官载体"]["id"]
        p=r["印载体"]["id"]
        keys=[c["边"][0] for c in r["条件"] if "边" in c]
        edges=[next(e for e in g["潜在关系"] if [e["源"],e["目标"],e["关系"]]==k) for k in keys]
        pb=next(e for e in g["潜在关系"] if e["源"]==p and e["关系"]=="印生身")
        v=alt.inspect(g,selected_officer=o,assumptions=[a(edges[0]),a(edges[1],"失效"),a(pb,"失效")])
        self.assertTrue(any(x["状态"]=="所检条件满足" and x["印载体"]["id"]==p and x["官载体"]["id"]==o for x in v["印护官路线"]))
        self.assertEqual(v["实际用神"],"欠定")

    def test_text_and_population(self):
        r=audit.run()
        self.assertEqual(r["生产全局覆盖"]["样本"],39)
        self.assertEqual(r["统计"]["无假设新增路线通过"],0)
        self.assertEqual(r["统计"]["无旧财路线载体"],r["统计"]["无结构食伤生财边的财载体"])
        ws=r["C024财载体"]
        self.assertEqual(len(ws),4)
        self.assertTrue(all(w["干"]=="戊" and w["透丙丁均可生此财"] for w in ws))
        print("R11R_ALT "+json.dumps(r,ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
