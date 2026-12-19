# -*- coding: utf-8 -*-
import json
import unittest
from yuanhai.tools import r13d_audit
from yuanhai.engine import experimental_r13 as exp

class TestR13d(unittest.TestCase):
    def test_scope_and_interference_logic(self):
        g={"潜在关系":[{"源":0,"目标":1,"关系":"财克印"},{"源":0,"目标":2,"关系":"财克印"},
                       {"源":1,"目标":3,"关系":"印生身"},{"源":2,"目标":3,"关系":"印生身"}]}
        v={"财克印":exp.EFFECTIVE,"印生身":exp.EFFECTIVE}
        x=exp.functional_interference(g,v)[0]
        self.assertEqual(x["H7a"],"共享载体可能非必然")
        self.assertEqual(x["H7b"],"实验功能受扰")
        self.assertEqual(x["完全阻断"],exp.UNKNOWN)
        self.assertEqual(exp.scoped_positive_projection(g,v,[(0,1,"财克印")]),"仅相容未蕴含")
        self.assertEqual(exp.scoped_positive_projection(g,v,[(0,1,"财克印"),(0,2,"财克印")]),"蕴含")
        g["潜在关系"]=[e for e in g["潜在关系"] if e["目标"]!=2 and e["源"]!=2]
        self.assertEqual(exp.functional_interference(g,v)[0]["H7a"],"共享载体必然")
    def test_audit(self):
        r=r13d_audit.run()
        print("R13D_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],89)
        self.assertTrue(r["逐标签"])
        for m,v in r["窄域标签"].items():
            self.assertEqual(sum(v.values()),len(r["逐标签"]))
