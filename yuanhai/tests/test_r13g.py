# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.tools import r13g_audit as audit

class TestR13g(unittest.TestCase):
    def test_audit(self):
        r=audit.run()
        print("R13G_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],89)
        self.assertEqual(len(r["逐端点"]),9)
        for m in audit.WORLDS:
            self.assertEqual(sum(v for k,v in r["端点评价"][m].items() if k.startswith("任财:C1:")),2)
        # The target must not be mistaken for realized use during impairment.
        for m in audit.WORLDS:
            self.assertEqual(r["逐端点"][2]["模型"][m]["目标"]["P3"],r["逐端点"][6]["模型"][m]["目标"]["P3"])
