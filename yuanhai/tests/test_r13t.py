# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.engine import congrong
from yuanhai.tools import r13t_audit
class TestR13t(unittest.TestCase):
    def test_weak_premise(self):
        self.assertEqual(congrong.wealth_follow_conditions(following=False,added_support=True)["普通财弱喜扶"],"欠定")
        self.assertEqual(congrong.wealth_follow_conditions(following=False,added_support=True,body_weak=True)["普通财弱喜扶"],"条件支持")
    def test_audit(self):
        r=r13t_audit.run()
        print("R13T_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(len(r["同前三柱12时辰"]),12)
        self.assertEqual(len(r["端点"]),5)
        self.assertGreaterEqual(r["去重"],106)
