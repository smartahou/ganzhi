# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.engine import use_candidates
from yuanhai.tools import r13y_audit
class TestR13y(unittest.TestCase):
    def test_text_condition(self):
        x=use_candidates.purpose_damage_conditions(family="财",positive_function=True)
        self.assertEqual(x["文本条件"],"欠定")
        self.assertEqual(use_candidates.purpose_damage_conditions(family="官",positive_function=True,sufficient_damage=False)["文本条件"],"所检用途支持条件成立")
    def test_audit(self):
        r=r13y_audit.run()
        print("R13Y_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["去重"],107)
        self.assertEqual(len(r["端点"]),12)
        for row in r["端点"]:
            for v in row["模型"].values():
                self.assertLessEqual(v["有限护用路径数"],v["正路径数"])
                if v["模型"]["L1"]=="欠定":
                    if v["模型"]["L3"]!="欠定":self.assertEqual(v["模型"]["L2"],v["模型"]["L3"])
                    if v["阶段风险"] or v["原核心失效"]:self.assertEqual(v["模型"]["L4"],"欠定")
