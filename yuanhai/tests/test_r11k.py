# -*- coding: utf-8 -*-
"""R11k: body effect completeness, same-node competing effects."""
import unittest
from pathlib import Path
from yuanhai.engine import effect_paths, effect_counterfactual as cf, action_scope, paipan, shishen_profile, phase_effects
from yuanhai.tools import r11e_autonomy_audit as autonomy

def graph(p,dayun=None,year=None):
    c=paipan.build_chart_from_pillars(p.split())
    return c,phase_effects.phase_graph(c,shishen_profile.build_profile(c),dayun,year)

def a(e,state="有效"):
    return {"边":list(cf.key(e)),"状态":state,"理由":"指定作用反事实"}

class TestR11k(unittest.TestCase):
    def test_each_carrier_has_one_direct_body_effect(self):
        c,g=graph("戊申 辛酉 甲寅 癸酉","丁卯","己巳")
        mapping={"正印":"印生身","偏印":"印生身","比肩":"比劫助身","劫财":"比劫助身",
                 "偏官":"杀攻身","正官":"官克身","正财":"财耗身","偏财":"财耗身",
                 "食神":"食伤泄身","伤官":"食伤泄身"}
        b=next(n["id"] for n in g["载体"] if n["十神"]=="日主")
        edges=cf.evaluate(g)["日主直接关系"]
        for n in g["载体"]:
            if n["id"]==b:
                continue
            es=[e for e in edges if e["源"]==n["id"]]
            self.assertEqual(len(es),1)
            self.assertEqual(es[0]["关系"],mapping[n["十神"]])
            self.assertEqual(es[0]["条件状态"],"欠定")
        self.assertEqual({e["关系"] for e in edges},set(mapping.values()))

    def test_officer_both_pressure_and_support(self):
        c,g=graph("戊申 辛酉 甲寅 癸酉")
        ns=g["载体"]
        officer=next(n["id"] for n in ns if n["position"]=="月" and n["where"]=="stem")
        e=[e for e in g["潜在关系"] if e["源"]==officer and e["关系"] in ("官克身","官生印")]
        self.assertTrue({x["关系"] for x in e}=={"官克身","官生印"})
        r=cf.evaluate(g,[a(x) for x in e])
        self.assertTrue(all(x["条件状态"]=="有效" for x in r["改变的边"]))
        self.assertEqual(r["实际旺衰"],"欠定")
        self.assertTrue(any(x["关系"]==["财生官","官克身"] for x in r["传递路径"]))
        self.assertTrue(any(x["关系"]==["财生官","官生印","印生身"] for x in r["传递路径"]))

    def test_same_officer_harm_two_endpoints(self):
        c,g=graph("戊申 辛酉 甲寅 丁卯")
        n=g["载体"]
        sh=next(x["id"] for x in n if x["position"]=="时" and x["where"]=="stem")
        o=next(x["id"] for x in n if x["position"]=="月" and x["where"]=="stem")
        h=next(e for e in g["潜在关系"] if cf.key(e)==(sh,o,"伤官伤官星"))
        rows=[r for r in action_scope.inspect(c,g)["上游制约"] if cf.key(r["上游关系"])==cf.key(h)]
        self.assertEqual({r["下游关系"]["关系"] for r in rows},{"官克身","官生印"})
        r=cf.evaluate(g,[a(h)])
        self.assertTrue(all(x["条件状态"]=="欠定" for x in r["日主直接关系"]))
        target=next(e for e in g["潜在关系"] if e["源"]==o and e["关系"]=="官克身")
        r=cf.evaluate(g,[a(h),a(target,"失效")])
        self.assertEqual(len([x for x in r["日主直接关系"] if x["条件状态"]=="失效"]),1)

    def test_indirect_print_food_two_functions(self):
        c,g=graph("甲戌 丙寅 甲戌 壬申")
        n=g["载体"]
        food=next(x["id"] for x in n if x["position"]=="月" and x["where"]=="stem")
        print_=next(x["id"] for x in n if x["position"]=="时" and x["where"]=="stem")
        rows=[r for r in action_scope.inspect(c,g)["上游制约"] if cf.key(r["上游关系"])==(print_,food,"偏印夺食")]
        self.assertTrue({"食伤泄身","食神生财","食伤制杀"}<={r["下游关系"]["关系"] for r in rows})
        self.assertTrue(all(r["优先级"]=="欠定" for r in rows))

    def test_text_anchors_and_autonomy(self):
        raw=(Path(__file__).resolve().parents[2]/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
        for q in ("财多盗气","复被官之剋身","丙属火，名盗气","亦名盗气"):
            self.assertIn(q,raw)
        r=autonomy.run(autonomy.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
        self.assertEqual(r["总体"]["样本"],39)
        print("R11K_AUTONOMY "+str(r["总体"]))

if __name__=="__main__":
    unittest.main()
