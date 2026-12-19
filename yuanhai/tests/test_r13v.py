# -*- coding: utf-8 -*-
import json,unittest
from yuanhai.engine import killer_remedies,experimental_r13 as exp
from yuanhai.tools import r13v_audit
class TestR13v(unittest.TestCase):
    def test_original_conditions(self):
        a=killer_remedies.mediation_text(uses_print=True,killer_to_print=True,print_to_body=True,attack_active=True)
        self.assertEqual(a["宝法杀印取用"],"条件支持")
        self.assertEqual(a["实际攻身停止"],"欠定")
        self.assertEqual(killer_remedies.mediation_text(weak_body=True,strong_killer=True)["玄机赋杀旺无伤"],"欠定")
    def test_properties(self):
        r=r13v_audit.run()
        print("R13V_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["去重"],107)
        self.assertEqual(len(r["固定A端点"]),9)
        for row in r["固定A端点"]:
            for m,v in row["模型"].items():
                eligible={tuple(x["攻身边"]) for x in v["逐官杀"] if x["原状态"]=="有效" and any(p["状态"]=="所检完整" for p in x["印路径"])}
                self.assertEqual({tuple(x) for x in v["撤回攻击"]},eligible)
        # An unknown or damaged path must not be mistaken for clean.
        for row in r["固定A端点"]:
            for m,v in row["模型"].items():
                for a in v["逐官杀"]:
                    for p in a["印路径"]:
                        if p["状态"]=="所检完整":
                            self.assertTrue(p["印有本气同类"])
                            self.assertTrue(all(x["状态"]=="失效" for x in p["财伤印边"]))
