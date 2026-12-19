# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.tools import r13o_audit
class TestR13o(unittest.TestCase):
    def test_audit(self):
        r=r13o_audit.run()
        print("R13O_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],102)
        self.assertEqual(len(r["逐端点"]),7)
        for k in ("H11","H13"):
            a=r["逐端点"][1]["模型"][k]
            self.assertTrue(a["组级支持"])
            self.assertTrue(a["组级新增支持"])
            self.assertIn("杀",a["R4组级取用竞争"])
        self.assertTrue(r["重复损伤"][0]["模型"]["H11"]["补充"]["同类新增攻击风险"])
        self.assertFalse(r["重复损伤"][-1]["模型"]["H11"]["补充"]["同类新增攻击风险"])
