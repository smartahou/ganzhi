# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.engine import use_candidates
from yuanhai.tools import r13ac_audit
class TestR13ac(unittest.TestCase):
    def test_conditions(self):
        x=use_candidates.officer_food_conditions(monthly_officer=True,food_special_structure=True,food_special_objection=False)
        self.assertEqual(x["正官局部条件"],"欠定")
        self.assertEqual(x["食神专旺字面条件"],"条件支持")
        self.assertEqual(x["食神专旺功能条件"],"欠定")
    def test_audit(self):
        r=r13ac_audit.run()
        print("R13AC_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["去重"],118)
        self.assertEqual(len(r["端点"]),15)
        for row in r["端点"]:
            for v in row["模型"].values():
                o=v["官竞争"]
                if o["O1"]=="官":self.assertEqual(o["O2"],"官")
                if o["O2"]=="官":self.assertEqual(o["O3"],"官")
                if v["食神专旺"]["岁月字面异议"]:
                    self.assertTrue(all(x=="欠定" for x in v["食神专旺"]["模型"].values()))
                self.assertEqual(v["实际成破"],"欠定")
