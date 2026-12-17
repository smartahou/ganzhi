# -*- coding: utf-8 -*-
"""R11l: grouped assertions must not be silently expanded to individual facts."""
import unittest
import json
from yuanhai.tools import r11l_effect_label_audit as audit
from yuanhai.engine import paipan, shishen_profile, phase_effects, effect_constraints, effect_counterfactual as cf

class TestR11l(unittest.TestCase):
    def test_text_labels(self):
        r=audit.run()
        self.assertEqual(len(r["记录"]),13)
        self.assertEqual(len({x["命例"] for x in r["记录"]}),6)
        self.assertEqual(r["明确正例"]["存在即有效"]["吻合"],9)
        self.assertEqual(r["含强读负例敏感性"]["存在即有效"]["相反"],["E06"])
        self.assertEqual(r["含强读负例敏感性"]["生产无假设"]["欠定"],10)
        self.assertEqual(r["生产自主覆盖"]["样本"],39)
        for id,count in (("E07",2),("E08",2),("E10",2)):
            x=next(x for x in r["记录"] if x["id"]==id)
            self.assertEqual(len(x["候选边"]),count)
        print("R11L_EFFECT "+json.dumps({k:v for k,v in r.items() if k!="记录"},ensure_ascii=False))

    def test_group_label_does_not_assign_individual(self):
        c=paipan.build_chart_from_pillars(["庚子","戊寅","戊子","丁巳"])
        g=phase_effects.phase_graph(c,shishen_profile.build_profile(c))
        ns={n["id"]:n for n in g["载体"]}
        wealth=lambda e: ns[e["源"]]["stem"]=="癸" and ns[e["源"]]["position"] in ("年","日")
        damage=[cf.key(e) for e in g["潜在关系"] if wealth(e) and e["关系"]=="财克印" and ns[e["目标"]]["stem"]=="丁"]
        kill=[cf.key(e) for e in g["潜在关系"] if wealth(e) and e["关系"]=="财生杀" and ns[e["目标"]]["position"]=="月"]
        self.assertEqual(len(damage),2)
        self.assertEqual(len(kill),2)
        clauses=[{"任一":[(k,True) for k in es],"依据":"A L1022","解释":"两子至少一边成立"} for es in (damage,kill)]
        r=effect_constraints.solve(g,damage+kill,clauses)
        self.assertEqual(r["相容组合"],9)
        self.assertTrue(all(x["状态"]=="欠定" for x in r["逐边结论"]))
        # One water can damage the print and another can generate the killer.
        # Thus the two existential claims do not prove a single shared source.
        extra=[{"任一":[(damage[0],True)],"依据":"反事实","解释":"第一财伤印"},
               {"任一":[(damage[1],False)],"依据":"反事实","解释":"第二财不伤印"},
               {"任一":[(kill[0],False)],"依据":"反事实","解释":"第一财不生杀"},
               {"任一":[(kill[1],True)],"依据":"反事实","解释":"第二财生杀"}]
        self.assertEqual(effect_constraints.solve(g,damage+kill,clauses+extra)["相容组合"],1)

    def test_phase_block_requires_strong_read(self):
        c=paipan.build_chart_from_pillars(["戊子","丁巳","甲辰","丙寅"])
        g=phase_effects.phase_graph(c,shishen_profile.build_profile(c),"壬戌")
        ns=g["载体"]
        get=lambda pos,stem,where: next(n["id"] for n in ns if (n["position"],n["stem"],n["where"])==(pos,stem,where))
        u=(get("大运","壬","stem"),get("时","丙","stem"),"偏印夺食")
        d=(u[1],get("月","戊","hidden"),"食神生财")
        a=[{"边":list(u),"状态":"有效","理由":"A L460 原文给定，非自主判断"}]
        self.assertEqual(phase_effects.obstruction(g,u,d,a)["结论"],"欠定")
        self.assertEqual(phase_effects.obstruction(g,u,d,a,strong_read=True)["结论"],"条件推得失效")
        self.assertEqual(phase_effects.obstruction(g,u,d,[],strong_read=True)["结论"],"欠定")

if __name__=="__main__":
    unittest.main()
