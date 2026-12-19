# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.engine import strength_evidence
from yuanhai.tools import r14c_audit
class TestR14c(unittest.TestCase):
    def test_text(self):
        v=strength_evidence.independent_strength_conditions(rootless=True,timely=True)
        self.assertEqual(v["无根得时旺"],"条件支持")
        self.assertEqual(v["实际旺衰"],"欠定")
    def test_audit(self):
        r=r14c_audit.run()
        print("R14C_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["去重"],119)
        self.assertEqual(r["明确旺衰数"],14)
        for row in r["逐例"]+r["阶段语境"]:
            for v in row["模型"].values():
                z=v["模型"]
                if z["G1"]=="旺":self.assertEqual(z["G2"],"旺")
                if z["G2"]=="旺":self.assertEqual(z["G3"],"旺")
                if z["G3"]=="旺" and v["甲乙司势竞争"]:self.assertEqual(z["G4"],"欠定")
                if z["G4"]!="欠定" and v["原匹配V6"] not in ("欠定",z["G4"]):self.assertEqual(z["G5"],"欠定")
                self.assertEqual(v["实际任财"],"欠定")
