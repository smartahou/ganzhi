# -*- coding: utf-8 -*-
"""R10o: explicit local rescue conditions and stable phase identities."""
import unittest
from yuanhai.engine import effect_paths, print_rescue, phase_effects, paipan, shishen_profile, use_candidates, tuiyan

def fixture():
    def p(stem,pos):
        return {"stem":stem,"position":pos,"where":"stem","qi":None}
    return effect_paths.analyze_paths({
        "比肩":[p("甲","年")],"劫财":[p("乙","时")],
        "偏财":[p("戊","月"),p("戊","时")],
        "偏印":[p("壬","年")]}, day_stem="甲")
def a(k,state):
    return {"边":list(k),"状态":state,"理由":"显式反事实"}

class TestR10o(unittest.TestCase):
    def test_narrow_and_broad_text_scope(self):
        rows=print_rescue.inspect(fixture())["路径"]
        self.assertEqual(len(rows),4)
        for r in rows:
            self.assertEqual(len(r["依据"]),2 if r["比劫"]["十神"]=="比肩" else 1)
            self.assertEqual(r["制财边"][1],r["克印边"][0])
            self.assertEqual(r["克印边"][1],r["生身边"][0])

    def test_rescue_does_not_imply_recovery(self):
        g=fixture()
        r=print_rescue.inspect(g,[a((0,2,"比劫分财"),"有效")])["路径"][0]
        self.assertEqual(r["局部条件"],"欠定")
        r=print_rescue.inspect(g,[a((0,2,"比劫分财"),"有效"),a((2,4,"财克印"),"失效")])["路径"][0]
        self.assertEqual(r["局部条件"],"欠定")

    def test_other_wealth_not_cancelled(self):
        g=fixture()
        assumptions=[a((0,2,"比劫分财"),"有效"),a((2,4,"财克印"),"失效"),a((4,5,"印生身"),"有效")]
        r=use_candidates.compare(g,assumptions=assumptions)["比劫护印"]["路径"][0]
        self.assertEqual(r["局部条件"],"局部护印条件满足（假设）")
        self.assertFalse(r["全部所检克印已失效"])
        self.assertEqual(r["其他克印边"],[[3,4,"财克印"]])
        r=print_rescue.inspect(g,assumptions+[a((3,4,"财克印"),"失效")])["路径"][0]
        self.assertTrue(r["全部所检克印已失效"])

    def test_phase_restoration_requires_both_stages(self):
        c=paipan.build_chart_from_pillars(["戊子","丁巳","甲辰","丙寅"])
        p=shishen_profile.build_profile(c)
        before=phase_effects.phase_graph(c,p)
        after=phase_effects.phase_graph(c,p,"乙酉")
        r=next(x for x in print_rescue.inspect(after)["路径"] if x["比劫"]["position"]=="大运" and
               x["财"]["position"]=="年" and x["印"]["position"]=="年")
        self.assertEqual(len(r["依据"]),1)
        prior=phase_effects.stable_edges(before)
        inverse={v:k for k,v in phase_effects.stable_edges(after).items()}
        h,o=[prior[inverse[tuple(r[k])]] for k in ("克印边","生身边")]
        now=[a(r[k],v) for k,v in zip(("制财边","克印边","生身边"),("有效","失效","有效"))]
        def row(result):
            return next(x for x in result["路径"] if x["制财边"]==r["制财边"] and x["克印边"]==r["克印边"])
        self.assertEqual(row(print_rescue.compare_phases(before,after,[],now))["阶段条件"],"未证恢复")
        q=row(print_rescue.compare_phases(before,after,[a(h,"有效"),a(o,"失效")],now))
        self.assertTrue(q["救边新入结构"])
        self.assertIn("由失效转有效",q["阶段条件"])
        self.assertEqual(q["实际救应"],"欠定")

    def test_chain_integration(self):
        r=tuiyan.build_chain(["戊子","丁巳","甲辰","丙寅"],dayun_ganzhi="乙酉")
        s=next(x["finding"] for x in r["chain"] if x["step"]=="岁运引动")
        self.assertTrue(s["比劫护印阶段对照"]["路径"])

if __name__=="__main__":
    unittest.main()
