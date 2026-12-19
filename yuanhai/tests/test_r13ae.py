# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.tools import r13ae_audit as a
class TestR13ae(unittest.TestCase):
    def test_audit(self):
        r=a.run()
        print("R13AE_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["去重"],118)
        self.assertEqual(len(r["端点"]),8)
        for row in r["变化"]:
            for x in row["恢复证人"]:
                if x["H14"]:self.assertTrue(x["H15"])
                self.assertTrue(x["源独立锚代理"])
        for row in r["端点"]:
            for x in row["软未决"]:
                if x["H14"]:self.assertTrue(x["H15"])
    def test_no_hard_reversal(self):
        c,g,w,v,rows=a.predict("戊子 丁巳 甲辰 丙寅".split(),"壬戌")
        d=lambda m:{tuple(x["边"]):x["状态"] for x in w[m]["边假设"]}
        for m in ("H14","H15"):
            self.assertTrue(all(d(m).get(k)==z for k,z in d("H13").items()))
