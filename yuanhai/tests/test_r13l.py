# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13l_audit
class TestR13l(unittest.TestCase):
    def test_matching(self):
        n,s=exp.matching_status({(0,1),(0,2)})
        self.assertEqual(n,1);self.assertEqual(set(s.values()),{"欠定"})
        n,s=exp.matching_status({(0,1),(0,2),(2,3)})
        self.assertEqual(n,2);self.assertEqual(s[(0,1)],"有效");self.assertEqual(s[(0,2)],"失效")
    def test_audit(self):
        r=r13l_audit.run()
        print("R13L_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],89);self.assertEqual(len(r["缺时敏感性"]),12)
        for m in exp.COMBINATION_MODELS:
            self.assertEqual(r["两条原典正例"][0]["模型"][m]["原文组"],"蕴含")
