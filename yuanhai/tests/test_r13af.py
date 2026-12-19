# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.engine import use_candidates
from yuanhai.tools import r13af_audit
class TestR13af(unittest.TestCase):
    def test_conditions(self):
        a=use_candidates.direct_officer_conditions(monthly_officer=True,officer_has_place=True,body_not_weak=True,sufficient_damage=False,mixed_killer_resolved=True,wealth_generation=False)
        self.assertEqual(a["月官直接条件"],"条件支持")
        self.assertEqual(a["实际官用"],"欠定")
    def test_audit(self):
        r=r13af_audit.run()
        print("R13AF_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["去重"],118)
        self.assertEqual(len(r["端点"]),11)
        for row in r["端点"]+r["变化"]:
            for v in row["模型"].values():
                for a in v["官直接路线"]:
                    q=a["支持"]
                    for k,b in zip(("O4","O5","O6"),("O5","O6","O7")):
                        if q[k]:self.assertTrue(q[b])
                    if any(q.values()):self.assertTrue(a["直接官作用"])
                self.assertEqual(v["实际全局成破"],"欠定")
