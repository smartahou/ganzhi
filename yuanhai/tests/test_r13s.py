# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import congrong
from yuanhai.tools import r13s_audit
class TestR13s(unittest.TestCase):
    def test_conditional(self):
        x=congrong.wealth_follow_conditions(wealth_dominant=True,no_support=True,following=True,added_support=True,added_officer=True,added_killer=True)
        self.assertEqual(x["成势读法"],"条件支持")
        self.assertEqual(x["会财必要读法"],"欠定")
        self.assertEqual(x["从财忌扶"],"条件支持")
        self.assertEqual(x["从财官运诗诀"],"条件支持")
        self.assertEqual(x["从财忌杀通论"],"条件支持")
    def test_audit(self):
        r=r13s_audit.run()
        print("R13S_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertGreaterEqual(r["去重"],106)
        self.assertEqual(len(r["端点"]),6)
        self.assertFalse(r["端点"][0]["形式一致"])
        self.assertTrue(all(x["形式一致"] for x in r["端点"][1:]))
        self.assertEqual(len(r["西方运敏感性"]),10)
