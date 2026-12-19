# -*- coding: utf-8 -*-
import json
import unittest
from yuanhai.tools import r13f_audit

class TestR13f(unittest.TestCase):
    def test_audit(self):
        r=r13f_audit.run()
        print("R13F_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],89)
        for v in r["窄域正例"].values():
            self.assertEqual(sum(v.values()),14)
        # A L460 explicitly identifies the blocked function in 壬戌; H12
        # automatic rescue remains a rival to test, not a new required truth.
        stage=r["阶段取用"][4]["模型"]
        self.assertTrue(stage["H11"]["硬阻断候选"])
        self.assertTrue(any(any(x["可救援"].values()) for x in stage["H12"]["硬阻断候选"]))
        self.assertEqual(r["强读负例"]["H11"].get("吻合"),1)
