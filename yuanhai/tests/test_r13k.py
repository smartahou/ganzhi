# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.tools import r13k_audit
class TestR13k(unittest.TestCase):
    def test_audit(self):
        r=r13k_audit.run()
        print("R13K_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],89)
        self.assertEqual(len(r["单调阈值逆序"]),6)
        self.assertEqual(len(r["任财评价"]),2)
        for row in r["单调阈值逆序"]:self.assertLessEqual(row["确定逆序参数"],row["参数数"])
