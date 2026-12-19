# -*- coding: utf-8 -*-
import json
import unittest
from yuanhai.tools import r13c_audit
from yuanhai.engine import text_effect_evidence as sat

class TestR13c(unittest.TestCase):
    def test_joint_implication_counterfactual(self):
        # Synthetic Boolean claims only; not a historical chart.
        g={"潜在关系":[{"源":0,"目标":1,"关系":"A"},{"源":2,"目标":1,"关系":"A"},
                       {"源":3,"目标":4,"关系":"B"},{"源":5,"目标":4,"关系":"B"}]}
        a=[(0,1,"A"),(2,1,"A")]
        b=[(3,4,"B"),(5,4,"B")]
        def claim(k,edges):
            return {"ID":k,"边":edges,"量词":"至少一边有效","依据":"合成"}
        routes=[[(("边",*x,"有效"),),(("边",*y,"有效"),)] for x in a for y in b]
        self.assertEqual(sat.classify_alternatives(g,[claim("A",a),claim("B",b)],routes),
                         "至少一路由文本条件支持（未定位唯一路线）")
        self.assertEqual(sat.classify_alternatives(g,[claim("A",a)],routes),"尚缺条件")
        self.assertEqual(sat.classify_alternatives(g,[claim("A",a),claim("B",b)],routes[:-1]),"尚缺条件")
    def test_historical(self):
        r=r13c_audit.run()
        print("R13C_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],89)
        for v in r["模型"].values():
            self.assertGreaterEqual(v["联合族证明"],v["单族证明"])
