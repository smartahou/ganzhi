# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.tools import r13p_audit
from yuanhai.engine import congrong
class TestR13p(unittest.TestCase):
    def test_conditions(self):
        self.assertEqual(congrong.following_conditions(pressure_dominant=True,no_support=True,no_control=True)["成势读法"],"条件支持")
        self.assertEqual(congrong.following_conditions(pressure_dominant=True,no_support=True,no_control=True)["会杀必要读法"],"欠定")
    def test_audit(self):
        r=r13p_audit.run()
        print("R13P_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["基线"],102)
        self.assertEqual(len(r["逐例"]),7)
