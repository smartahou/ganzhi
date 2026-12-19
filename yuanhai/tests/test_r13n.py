# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.engine import killer_remedies
from yuanhai.tools import r13n_audit
class TestR13n(unittest.TestCase):
    def test_text_scope(self):
        self.assertEqual(killer_remedies.textual_remedy(strength="身旺",combination=True,body_attack=True)["身旺合杀"]["状态"],"条件支持")
        self.assertEqual(killer_remedies.textual_remedy(strength="身弱",combination=True)["身旺合杀"]["状态"],"前提不符")
        self.assertEqual(killer_remedies.textual_remedy(strength="身旺",control=True)["身强制伏中和"]["状态"],"欠定")
    def test_audit(self):
        r=r13n_audit.run()
        print("R13N_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],89)
        self.assertEqual(len(r["专篇逐例"]),13)
        self.assertEqual(len(r["明确和语境端点"]),7)
