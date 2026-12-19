# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.engine import experimental_r13 as exp,relations
from yuanhai.tools import r13ad_audit
class TestR13ad(unittest.TestCase):
    def test_frame_math(self):
        for body in relations.WUXING:
            output=relations.SHENG[body];wealth=relations.KE[body]
            self.assertEqual(exp.frame_family(body,wealth),"财")
            self.assertEqual(exp.frame_family(output,wealth),"食伤")
            self.assertEqual(exp.frame_family(output,output),"比劫")
    def test_audit(self):
        r=r13ad_audit.run()
        print("R13AD_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["去重"],118)
        self.assertEqual(len(r["原典端点"]["反事实"]),60)
        for row in [r["原典端点"]["原局"]]+[x["模型"] for x in r["原典端点"]["反事实"]]:
            for v in row.values():
                q=v["模式"]
                if q["QF1"]!="欠定":self.assertEqual(q["QF2"],q["QF1"])
                if q["QF2"]!="欠定":self.assertEqual(q["QF3"],q["QF2"])
                if v["新增冲"]:self.assertTrue(all(z=="欠定" for z in q.values()))
                self.assertEqual(v["实际合化"],"欠定")
                self.assertEqual(v["实际全局成破"],"欠定")
