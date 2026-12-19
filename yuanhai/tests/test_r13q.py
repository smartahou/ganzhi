# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.tools import r13q_audit
class TestR13q(unittest.TestCase):
    def test_audit(self):
        r=r13q_audit.run()
        print("R13Q_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["去重"],106)
        self.assertEqual(len(r["逐例"]),7)
        for m in ("H11","H13"):
            x=r["逐例"][1]["模型"][m]
            self.assertGreater(x["制杀变更"]["V2"],0)
            self.assertEqual(x["F4/F5"]["F4"],"从杀")
            self.assertEqual(x["F4/F5"]["F5"],"欠定")
            self.assertEqual(r["阶段反事实"][0]["模型"][m]["制杀变更"]["V2"],0)
