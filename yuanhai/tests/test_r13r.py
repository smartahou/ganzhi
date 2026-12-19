# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import congrong
from yuanhai.tools import r13r_audit
class TestR13r(unittest.TestCase):
    def test_context(self):
        x=congrong.following_directions(following=True,phase_wealth=True,natal_yi_metal=True,natal_wealth=True)
        self.assertEqual(x["岁运财乡"],"条件支持")
        self.assertEqual(x["乙金局原局财忌"],"条件支持")
        self.assertEqual(x["实际成破"],"欠定")
    def test_audit(self):
        r=r13r_audit.run()
        print("R13R_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["反事实阶段"],180)
        for m in ("H11","H13"):
            self.assertEqual(r["逐例"][1]["原局"][m]["严格文本条件"]["乙金局原局财忌"],"条件支持")
            self.assertGreater(r["统计"][m]["T1顺而T3逆或竞争"],0)
