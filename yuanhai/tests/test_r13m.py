# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.tools import r13m_audit
class TestR13m(unittest.TestCase):
    def test_panel(self):
        r=r13m_audit.run()
        print("R13M_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["原基线"],89)
        self.assertEqual(len(r["逐例"]),9)
        self.assertGreater(r["登记端点"],9)
