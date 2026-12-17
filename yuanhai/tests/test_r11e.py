# -*- coding: utf-8 -*-
"""R11e: print current production coverage, not a success-rate target."""
import json
import unittest
from yuanhai.tools.r11e_autonomy_audit import run

class TestR11e(unittest.TestCase):
    def test_autonomous_coverage(self):
        r=run()
        self.assertEqual(r["总体"]["样本"],31)
        self.assertEqual(r["总体"]["成功运行"],31)
        self.assertEqual(r["总体"]["有格候选"],31)
        self.assertEqual(len({tuple(x["四柱"]) for x in r["命例"]}),31)
        for k in ("自主旺衰有裁决","自主成破有裁决","自主用神有裁决","至少一条完整局部路线通过"):
            self.assertTrue(0<=r["总体"][k]<=31)
        print("R11E_AUTONOMY "+json.dumps(r,ensure_ascii=False))

if __name__=="__main__":
    unittest.main()
