# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.tools import r13ab_audit
class TestR13ab(unittest.TestCase):
    def test_panel(self):
        r=r13ab_audit.run()
        print("R13AB_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["旧盘"],107)
        self.assertEqual(len(r["端点"]),16)
        self.assertEqual(r["扩展"],107+r["新增合法去重"])
        self.assertEqual(len(r["异文"]),1)
        for row in r["端点"]:
            if not row["形式一致"]:self.assertNotIn("模型",row)
            else:
                for v in row["模型"].values():self.assertEqual(set(v["L"]),{"L1","L2","L3","L4","L5","L6","L7"})
