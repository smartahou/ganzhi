# -*- coding: utf-8 -*-
"""R10u: challenge R10t's visibility screen with explicitly scoped text."""
import json
import unittest
from pathlib import Path
from yuanhai.engine import paipan, shishen_profile, phase_effects

ROOT=Path(__file__).resolve().parents[1]
def load(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))["cases"]

def graph(p):
    c=paipan.build_chart_from_pillars(p)
    return phase_effects.phase_graph(c,shishen_profile.build_profile(c))

def pairs(g,relation):
    n={x["id"]:x for x in g["载体"]}
    return [(n[e["源"]],n[e["目标"]]) for e in g["潜在关系"] if e["关系"]==relation]

class TestR10u(unittest.TestCase):
    def test_hidden_controller_against_hidden_killer(self):
        c=load("kb/supplemental/control_challenge_r10u.json")[0]
        g=graph(c["pillars"])
        p=pairs(g,"食伤制杀")
        named=[(a,b) for a,b in p if (a["position"],a["stem"],a["where"])==("时","庚","hidden")
               and (b["position"],b["stem"],b["where"])==("日","乙","hidden")]
        self.assertEqual(len(named),1)
        self.assertEqual(named[0][0]["十神"],"伤官")
        self.assertEqual(named[0][1]["十神"],"偏官")
        # An existence-of-any-visible-control screen can still match the
        # chart through 辛, but misses the specific textual actor 庚.
        self.assertTrue(any(a["where"]=="stem" for a,b in p))
        self.assertFalse(any(a["where"]=="stem" for a,b in named))
        self.assertTrue(any(a["stem"]=="庚" and b["stem"]=="甲" and b["position"]=="月"
                            for a,b in pairs(g,"伤官伤官星")))
        self.assertTrue(all(e["作用"]=="待辨" for e in g["潜在关系"]))

    def test_overcontrol_context_not_unconditional_label(self):
        c=load("kb/supplemental/control_challenge_r10u.json")[1]
        g=graph(c["pillars"])
        p=pairs(g,"食伤制杀")
        self.assertEqual(len(p),8)
        self.assertEqual(sum(a["where"]=="stem" for a,b in p),4)
        self.assertTrue(all(b["stem"]=="己" and b["where"]=="hidden" for a,b in p))
        self.assertIn("待核",c["status"])
        self.assertTrue(all(e["作用"]=="待辨" for e in g["潜在关系"]))

    def test_supplemental_separate_from_canonical(self):
        new=load("kb/supplemental/control_challenge_r10u.json")
        old=load("kb/cases/cases.json")+load("holdout/r9k_context_cases.json")+load("kb/supplemental/control_evidence_r10s.json")
        self.assertEqual(len(new),2)
        self.assertTrue(all(tuple(c["pillars"]) not in {tuple(x["pillars"]) for x in old} for c in new))

if __name__=="__main__":
    unittest.main()
