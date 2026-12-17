# -*- coding: utf-8 -*-
"""R10s supplementary textual witnesses; not an independent validation set."""
import json
import unittest
from pathlib import Path
from yuanhai.engine import paipan, shishen_profile, phase_effects

ROOT=Path(__file__).resolve().parents[1]
def load(p):
    return json.loads((ROOT/p).read_text(encoding="utf-8"))["cases"]
def build(p,dayun=None):
    c=paipan.build_chart_from_pillars(p)
    return phase_effects.phase_graph(c,shishen_profile.build_profile(c),dayun)
def find(g,rel,a,b):
    n={x["id"]:x for x in g["载体"]}
    return [e for e in g["潜在关系"] if e["关系"]==rel and
            (n[e["源"]]["position"],n[e["源"]]["stem"])==a and
            (n[e["目标"]]["position"],n[e["目标"]]["stem"])==b]

class TestR10s(unittest.TestCase):
    def test_source_layer_and_unique_inputs(self):
        cases=load("kb/supplemental/control_evidence_r10s.json")
        old={tuple(c["pillars"]) for c in load("kb/cases/cases.json")+load("holdout/r9k_context_cases.json")}
        self.assertEqual(len(cases),7)
        self.assertEqual(len({tuple(c["pillars"]) for c in cases}),7)
        for c in cases:
            self.assertNotIn(tuple(c["pillars"]),old)
            self.assertTrue(c["source"] and c["locator"] and c["layer"])
            self.assertTrue(build(c["pillars"])["载体"])

    def test_three_control_contexts(self):
        c={x["id"]:x for x in load("kb/supplemental/control_evidence_r10s.json")}
        for i,a,b in [("01",("年","己"),("月","壬")),
                      ("06",("月","丙"),("时","辛")),
                      ("07",("年","庚"),("时","甲"))]:
            g=build(c["R10S-"+i]["pillars"])
            self.assertTrue(find(g,"食伤制杀",a,b))
            self.assertEqual(bool(find(g,"合杀",a,b)),i=="06")

    def test_phase_control_and_heavy_killing_coexist(self):
        g=build(["乙酉","辛巳","乙卯","辛巳"],"丁丑")
        self.assertTrue(find(g,"食伤制杀",("大运","丁"),("时","辛")))
        self.assertTrue(all(e["作用"]=="待辨" for e in g["潜在关系"]))

if __name__=="__main__":
    unittest.main()
