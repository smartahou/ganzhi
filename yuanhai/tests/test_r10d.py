# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import paipan, shishen_profile, phase_effects, relations

def inspect(pillars, dayun=None, year=None):
    c = paipan.build_chart_from_pillars(pillars)
    p = shishen_profile.build_profile(c)
    g = phase_effects.phase_graph(c,p,dayun,year)
    return g, phase_effects.combination_changes(phase_effects.phase_graph(c,p),g)

class TestR10d(unittest.TestCase):
    def test_five_pair_nominal_control(self):
        # Minimal synthetic graph, not five real birth records.
        for a,b in ("甲己","乙庚","丙辛","丁壬","戊癸"):
            nodes = [{"id":i,"stem":s,"where":"stem","十神":"日主" if i==0 else "其他",
                      "稳定标识":[pos,s,"stem",None,None,"日主" if i==0 else "其他"]}
                     for i,(s,pos) in enumerate(((a,"日"),(b,"大运")))]
            g = {"载体":nodes,"潜在关系":[]}
            r = phase_effects.combination_changes(g,g)["合对变化"][0]["同对五行克向"]
            self.assertEqual(relations.KE[relations.ELEM_OF_GAN[r["源"][1]]],
                             relations.ELEM_OF_GAN[r["目标"][1]])
            self.assertEqual(r["实际克制"],"欠定")

    def test_c024_structural_pair_does_not_erase_attack(self):
        g,r=inspect(["戊子","丁巳","甲辰","丙寅"],"壬戌")
        m=next(x for x in r["合对变化"] if {n[1] for n in x["载体"]}=={"丁","壬"})
        nodes={n["id"]:n for n in g["载体"]}
        self.assertTrue(any(e["关系"]=="偏印夺食" and nodes[e["源"]]["position"]=="大运"
                            and nodes[e["目标"]]["position"]=="时" for e in m["参与者对外边"]))
        self.assertTrue(all(e["作用"]=="待辨" for e in m["相关潜在边"]))

    def test_partition_and_no_auto_disable(self):
        # Constructed fixture, not a personal birth record.
        g,r=inspect(["乙酉","辛巳","癸丑","乙卯"],"戊寅","丙午")
        m=next(x for x in r["合对变化"] if {n[1] for n in x["载体"]}=={"丙","辛"})
        self.assertTrue(any(e["关系"]=="财克印" for e in m["同对内部边"]))
        self.assertTrue(any(e["关系"]=="印生身" for e in m["参与者对外边"]))
        self.assertTrue(any(e["关系"]=="偏印夺食" for e in m["参与者对外边"]))
        for x in r["合对变化"]:
            parts=x["同对内部边"]+x["参与者对外边"]+x["外部对参与者边"]
            k=lambda e:(e["源"],e["目标"],e["关系"])
            self.assertEqual(sorted(map(k,parts)),sorted(map(k,x["相关潜在边"])))
            self.assertTrue(all(e["作用"]=="待辨" for e in parts))
        self.assertEqual(m["实际效力"],"欠定")

if __name__=="__main__":
    unittest.main()
