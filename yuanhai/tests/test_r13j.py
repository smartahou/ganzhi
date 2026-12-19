# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import experimental_r13 as exp,control_balance as strict
from yuanhai.tools import r13j_audit

class TestR13j(unittest.TestCase):
    def test_strict_text(self):
        self.assertEqual(strict.repeated_control_text()["L547"]["状态"],"欠定")
        d=strict.repeated_control_text(killer_count=1,effective_control_count=2,control_luck=True,control_in_place=True)
        self.assertTrue(d["竞争"])
        self.assertEqual(d["实际轻重"],"欠定")
        self.assertEqual(strict.repeated_control_text(killer_count=2,effective_control_count=2,control_luck=True)["L547"]["状态"],"前提不满足")
    def test_bins(self):
        self.assertEqual([exp.degree_bin(x,.5,2) for x in (0,.1,1,3)],["无有效制伏","有制但不足","得宜","太过"])
        self.assertEqual(len(exp.DEGREE_GRID),36)
    def test_historical(self):
        r=r13j_audit.run()
        print("R13J_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],89)
        self.assertEqual(len(r["逐例"]),7)
