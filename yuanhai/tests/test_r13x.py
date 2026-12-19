# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.tools import r13x_audit
class TestR13x(unittest.TestCase):
    def test_audit(self):
        r=r13x_audit.run()
        print("R13X_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["去重"],107)
        self.assertEqual(len(r["原典端点"]),11)
        for row in r["原典端点"]:
            for v in row["模型"].values():
                self.assertEqual(v["全局成破"],"欠定")
                if len(v["P6竞争目的"])>1 or len(v["特格竞争"])>1:
                    self.assertEqual(v["P7实验主用"],"欠定")
                if v["普通用途试断"]=="印":
                    self.assertGreater(v["月印完整数"],0)
                if v["普通用途试断"]=="印官":
                    self.assertTrue(v["同月印官路径完整"])
