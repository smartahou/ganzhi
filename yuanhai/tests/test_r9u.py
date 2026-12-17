# -*- coding: utf-8 -*-
import unittest
from itertools import product
from yuanhai.engine import paipan, shishen_profile, phase_effects, feedback_experiment as f, rescue_constraints

def sample():
    c=paipan.build_chart_from_pillars(["戊子","丁巳","甲辰","丙寅"])
    g=phase_effects.phase_graph(c,shishen_profile.build_profile(c),"壬戌")
    ns={n["id"]:n for n in g["载体"]}
    p=next(p for p in rescue_constraints.inspect(g)["路径"] if p["同一财闭环"]
           and ns[p["救边"][0]]["position"]=="年"
           and ns[p["救边"][1]]["position"]=="大运"
           and ns[p["救边"][1]]["where"]=="stem"
           and ns[p["害边"][1]]["position"]=="时"
           and ns[p["害边"][1]]["where"]=="stem")
    return g,p["救边"],p["害边"],p["原作用"]

class TestFeedbackExperiment(unittest.TestCase):
    def test_two_fixed_points_not_unique(self):
        x=f.experiment(*sample())
        self.assertEqual(x["固定点"],["010","101"])
        self.assertEqual(x["固定点约束校验"]["相容组合"],2)
        self.assertEqual(sorted(c["周期长度"] for c in x["同步吸引循环"]),[1,1,3,3])
        self.assertEqual(sorted(x["异步终端强连通分量"]),[["010"],["101"]])
        self.assertTrue(x["顺序敏感起点"])
        self.assertEqual(x["实际效力"],"欠定")

    def test_independent_rescue_changes_fixed_points(self):
        x=f.experiment(*sample(),independent_rescue=True)
        self.assertEqual(x["固定点"],["101"])
        self.assertEqual(x["同步吸引循环"][0]["起点"],["000","001","010","011","100","101","110","111"])
        self.assertEqual(x["异步终端强连通分量"],[["101"]])
        self.assertFalse(x["顺序敏感起点"])

    def test_all_16_capacity_configurations(self):
        args=sample()
        for a,b,c,ind in product((False,True),repeat=4):
            x=f.experiment(*args,available=(a,b,c),independent_rescue=ind)
            expected=["%d%d%d"%(r,h,o) for r,h,o in product((False,True),repeat=3)
                      if r==(a and (ind or o)) and h==(b and not r) and o==(c and not h)]
            self.assertEqual(x["固定点"],expected)
            self.assertEqual(sum(len(y["起点"]) for y in x["同步吸引循环"]),8)
            for row in x["六种固定顺序迭代"]:
                self.assertEqual(sum(len(y["起点"]) for y in row["吸引循环"]),8)
            self.assertEqual(x["实际稳定性"],"欠定")

    def test_open_path_rejected(self):
        g,r,h,o=sample()
        p=next(p for p in rescue_constraints.inspect(g)["路径"] if not p["同一财闭环"])
        with self.assertRaises(ValueError):
            f.experiment(g,p["救边"],p["害边"],p["原作用"])
        with self.assertRaises(ValueError):
            f.experiment(g,r,h,o,available=(True,True,1))
