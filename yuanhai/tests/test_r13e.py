# -*- coding: utf-8 -*-
import json
import unittest
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13e_audit

class TestR13e(unittest.TestCase):
    def test_grounded_causal_counterfactual(self):
        self.assertEqual(exp.grounded_functions({"A","B"},{("A","B")}),({"A"},{"B"},set()))
        self.assertEqual(exp.grounded_functions({"A","B","C"},{("A","B"),("C","A")}),({"B","C"},{"A"},set()))
        self.assertEqual(exp.grounded_functions({"A","B"},{("A","B"),("B","A")}), (set(),set(),{"A","B"}))
        self.assertEqual(exp.grounded_functions({"A","B","C"},{("A","B"),("B","A"),("C","A")}),({"B","C"},{"A"},set()))
    def test_historical(self):
        r=r13e_audit.run()
        print("R13E_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],89)
        for v in r["窄域正例"].values():
            self.assertEqual(sum(v.values()),14)
        for v in r["强读负例"].values():
            self.assertEqual(sum(v.values()),1)
