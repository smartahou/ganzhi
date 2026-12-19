# -*- coding: utf-8 -*-
import json,unittest,itertools
from yuanhai.engine import experimental_r14 as r
from yuanhai.tools import r14a_audit
class TestR14a(unittest.TestCase):
    def test_matching(self):
        # Exact exhaustive small domain proof against injective assignments.
        for a in itertools.product(range(3),repeat=3):
            for b in itertools.product(range(3),repeat=2):
                brute=any(all(x>=y for x,y in zip(p,b)) for p in itertools.permutations(a,2))
                self.assertEqual(r._cover([(x,) for x in a],[(y,) for y in b]),brute)
        self.assertFalse(r._cover([(1,)],[(1,)]))
        self.assertTrue(r._cover([(2,)],[(1,)]))
    def test_audit(self):
        v=r14a_audit.run()
        print("R14A_AUDIT="+json.dumps(v,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(v["去重"],119)
        self.assertEqual(v["明确旺衰数"],14)
        for row in v["旺衰逐例"]:
            for x in row["模型"].values():
                a=x["匹配"]
                if a["模型"]["V6"]!="欠定":
                    self.assertEqual(len({a["模型"][k] for k in ("V2","V3","V4","V5")}),1)
                self.assertEqual(a["文本限定"]["实际旺衰"],"欠定")
        for row in v["病象端点"]:
            for x in row["积聚"]["逐病象"]:
                if x["模型"]["N6"]:self.assertTrue(x["模型"]["N5"])
