# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import effect_paths, use_candidates, tuiyan

def graph(with_wealth=True):
    p={"食神":[{"stem":"丙","where":"stem","position":"月","qi":None}]}
    if with_wealth:
        p["偏财"]=[{"stem":"戊","where":"stem","position":"时","qi":None}]
    return effect_paths.analyze_paths(p,day_stem="甲")

class TestR10g(unittest.TestCase):
    def test_route_does_not_prove_capacity(self):
        g=graph()
        a=[{"边":[0,1,"食神生财"],"状态":"有效","理由":"反事实"}]
        r=use_candidates.compare(g,strength="身旺",assumptions=a)
        self.assertTrue(r["任财审查"]["局部生财路线支持"])
        self.assertEqual(r["任财审查"]["综合所检条件"],"局部路径满足但任财未证")
        self.assertEqual(r["实际用神"],"欠定")

    def test_incapacity_does_not_delete_effective_edge(self):
        g=graph()
        a=[{"边":[0,1,"食神生财"],"状态":"有效","理由":"反事实"}]
        r=use_candidates.compare(g,assumptions=a,wealth_capacity="不能任财")
        self.assertEqual(r["任财审查"]["综合所检条件"],"任财条件受阻（假设）")
        self.assertTrue(r["任财审查"]["局部生财路线支持"])
        self.assertEqual(r["共享假设"],a)
        self.assertEqual(g["潜在关系"][0]["作用"],"待辨")

    def test_capacity_independent_of_global_strength(self):
        g=graph()
        a=[{"边":[0,1,"食神生财"],"状态":"有效","理由":"反事实"}]
        r=use_candidates.compare(g,assumptions=a,wealth_capacity="能任财")
        self.assertIsNone(r["强弱假设"])
        self.assertEqual(r["任财审查"]["综合所检条件"],"局部路径及任财条件均满足（假设）")
        self.assertEqual(r["实际用神"],"欠定")

    def test_capacity_does_not_prove_route(self):
        r=use_candidates.compare(graph(),wealth_capacity="能任财")
        self.assertFalse(r["任财审查"]["局部生财路线支持"])
        self.assertEqual(r["任财审查"]["综合所检条件"],"欠定")

    def test_validation_and_absence(self):
        self.assertEqual(use_candidates.compare(graph(False))["任财审查"]["综合所检条件"],"不适用")
        with self.assertRaises(ValueError):
            use_candidates.compare(graph(False),wealth_capacity="能任财")
        with self.assertRaises(ValueError):
            use_candidates.compare(graph(),wealth_capacity="旺")

    def test_s8_integration(self):
        r=tuiyan.build_chain(["戊子","丁巳","甲辰","丙寅"])
        f=next(s["finding"] for s in r["chain"] if s["step"]=="用神·去留")
        self.assertEqual(f["取用方案比较"]["任财审查"]["任财条件"],"欠定")

if __name__=="__main__":
    unittest.main()
