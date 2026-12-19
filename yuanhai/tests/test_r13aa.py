# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.tools import r13aa_audit
class TestR13aa(unittest.TestCase):
    def test_audit(self):
        r=r13aa_audit.run()
        print("R13AA_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["去重"],107)
        self.assertEqual(r["阶段反事实数"],240)
        for row in r["端点"]:
            for x in [row["原局"]]+[p["模型"] for p in row["反事实"]]:
                for v in x.values():
                    a=v["模型"]
                    if a["L4"]!="欠定":
                        self.assertEqual(a["L5"],a["L4"])
                        self.assertEqual(a["L6"],a["L4"])
                    if a["L5"]!="欠定":self.assertEqual(a["L6"],a["L5"])
                    if a["L6"]=="财" and a["L4"]=="欠定":
                        self.assertTrue(v["财局"]["原局全字齐"])
                        self.assertFalse(v["财局"]["新增局冲"])
                        self.assertTrue(v["仅分财拒绝的候选"])
                    if v["阶段损伤风险"]:self.assertEqual(a["L7"],"欠定")
                    self.assertEqual(v["全局成破"],"欠定")
