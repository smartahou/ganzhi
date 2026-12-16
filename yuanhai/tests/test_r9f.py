# -*- coding: utf-8 -*-
import unittest
from yuanhai.tools import r9_effect_constraints
from yuanhai.engine import effect_constraints


class TestEffectConstraints(unittest.TestCase):
    def test_source_projections(self):
        rows = r9_effect_constraints.run()["结果"]
        self.assertEqual(len(rows),5)
        self.assertEqual([(r["投影总组合"],r["相容组合"]) for r in rows],
                         [(4,2),(64,48),(64,3),(4,2),(32,9)])
        self.assertEqual([r["id"] for r in rows],
                         ["C-YH-009","C-YH-010","C-YH-010","C-YH-013","C-YH-018"])

    def test_inference_is_local(self):
        rows = r9_effect_constraints.run()["结果"]
        for i in (0,3):
            r = rows[i]
            self.assertEqual([e["状态"] for e in r["逐边结论"]],["约束下有效","欠定"])
            self.assertGreater(r["未纳入变量数"],0)
        self.assertEqual(sum(e["状态"]=="约束下失效" for e in rows[2]["逐边结论"]),4)

    def test_unsat_and_unconstrained(self):
        edge = {"源":0,"目标":1,"关系":"测试"}
        k = (0,1,"测试")
        g = {"潜在关系":[edge]}
        c = lambda v:{"任一":[(k,v)],"依据":"测试","解释":"测试"}
        r = effect_constraints.solve(g,[k],[c(True),c(False)])
        self.assertEqual(r["相容组合"],0)
        self.assertEqual(r["逐边结论"][0]["状态"],"无相容解")
        self.assertEqual(effect_constraints.solve(g,[k],[])["相容组合"],2)

    def test_validation(self):
        k = (0,1,"测试")
        g = {"潜在关系":[{"源":0,"目标":1,"关系":"测试"}]}
        with self.assertRaises(ValueError):
            effect_constraints.solve(g,[k,k],[])
        with self.assertRaises(ValueError):
            effect_constraints.solve(g,[k],[],max_variables=0)
        with self.assertRaises(ValueError):
            effect_constraints.solve(g,[k],[{"任一":[((1,0,"测试"),True)],"依据":"测试","解释":"测试"}])
