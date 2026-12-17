# -*- coding: utf-8 -*-
"""R10m: narrow P055 officer-protection hypotheses."""
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import effect_paths, use_candidates, paipan, shishen_profile, phase_effects

def graph():
    p={"正印":[{"stem":"癸","where":"stem","position":"年","qi":None}],
       "伤官":[{"stem":"丁","where":"stem","position":"月","qi":None},
               {"stem":"丁","where":"hidden","position":"时","qi":"中气"}],
       "正官":[{"stem":"辛","where":"hidden","position":"日","qi":"本气"}],
       "偏财":[{"stem":"戊","where":"stem","position":"时","qi":None}]}
    return effect_paths.analyze_paths(p,day_stem="甲")

def a(src,dst,rel,state):
    return {"边":[src,dst,rel],"状态":state,"理由":"反事实"}

class TestR10m(unittest.TestCase):
    def test_exact_attacker_scope(self):
        r=use_candidates.compare(graph(),assumptions=[
            a(0,1,"印制伤官","有效"),a(1,3,"伤官伤官星","失效")])
        rows={x["伤官载体"]:x for x in r["官护用路径"]}
        self.assertEqual(rows[1]["条件结论"],"护官所检条件满足（假设）")
        self.assertEqual(rows[2]["条件结论"],"欠定")
        self.assertEqual(r["实际用神"],"欠定")

    def test_control_does_not_imply_suppression(self):
        for harm,expected in ((None,"欠定"),("有效","指定伤官伤官星仍有效（假设）")):
            assumptions=[a(0,1,"印制伤官","有效")]
            if harm:
                assumptions.append(a(1,3,"伤官伤官星",harm))
            r=use_candidates.compare(graph(),assumptions=assumptions)
            row=r["官护用路径"][0]
            self.assertEqual(row["条件结论"],expected)
            self.assertEqual(row["实际护官"],"欠定")

    def test_same_wealth_nourishes_officer_and_attacks_print(self):
        r=use_candidates.compare(graph(),assumptions=[
            a(4,3,"财生官","有效"),a(4,0,"财克印","有效"),
            a(0,1,"印制伤官","有效"),a(1,3,"伤官伤官星","失效")])
        row=r["官护用路径"][0]
        self.assertEqual(row["条件结论"],"护官所检条件满足（假设）")
        w=row["财的双重作用"][0]
        self.assertEqual(w["财载体"],4)
        self.assertEqual(w["条件结论"],"同一财生官且克护官之印（假设）")
        self.assertEqual(w["是否阻断印制伤官"],"欠定")

    def test_phase_new_print_keeps_source_identity(self):
        c=paipan.build_chart_from_pillars(["戊子","丁巳","甲辰","丙寅"])
        p=shishen_profile.build_profile(c)
        g=phase_effects.phase_graph(c,p,"癸酉")
        n={x["id"]:x for x in g["载体"]}
        self.assertTrue(any(e["关系"]=="印制伤官" and n[e["源"]]["position"]=="大运"
                            and n[e["目标"]]["position"]=="月" for e in g["潜在关系"]))

if __name__=="__main__":
    unittest.main()
