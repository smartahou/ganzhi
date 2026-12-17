# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.engine import effect_implications as imp
from yuanhai.tools import r12b_text_effect_audit as old, r12k_implication_audit as audit

def claim(i,e,v=True):
    return {"ID":i,"依据":"合成条件","边":[e],"量词":"全部边有效" if v else "全部边失效"}

class TestEffectImplications(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g=old.graph("戊子 丁巳 甲辰 丙寅".split(),"壬戌")
        cls.rules=imp.inspect(cls.g)
        cls.block=next(r for r in cls.rules if r["规则"]=="P024")
        cls.rescue=next(r for r in cls.rules if r["规则"]=="P050" and r["后件"]==cls.block["前件"])
    def test_opt_in_and_certificate(self):
        r=self.block; g=self.g
        cs=[claim("fact",r["前件"])]
        a=imp.solve(g,cs,query_edges=[r["后件"]])
        self.assertIn(r["后件"],a["欠定边"])
        b=imp.solve(g,cs,enabled=[r["ID"]])
        row=next(x for x in b["必然边"] if x["边"]==r["后件"])
        self.assertEqual(row["状态"],"失效")
        self.assertEqual(set(row["最小支持"]),{"fact",r["ID"]})
    def test_rescue_does_not_imply_restoration(self):
        a,b=self.rescue,self.block
        r=imp.solve(self.g,[claim("rescue",a["前件"])],enabled=[a["ID"],b["ID"]])
        self.assertIn(b["后件"],r["欠定边"])
        self.assertTrue(any(x["边"]==a["后件"] and x["状态"]=="失效" for x in r["必然边"]))
    def test_conflict_certificate(self):
        b=self.block
        r=imp.solve(self.g,[claim("harm",b["前件"]),claim("effect",b["后件"])],enabled=[b["ID"]])
        self.assertEqual(r["状态"],"条件互斥")
        self.assertEqual(set(r["冲突证据"]),{"harm","effect",b["ID"]})
    def test_unrelated_carriers_not_disabled(self):
        b=self.block
        other=next(e for e in self.g["潜在关系"] if e["关系"]=="伤官生财")
        k=[other["源"],other["目标"],other["关系"]]
        r=imp.solve(self.g,[claim("harm",b["前件"])],enabled=[b["ID"]],query_edges=[k])
        self.assertIn(k,r["欠定边"])
    def test_blade_attack_scope(self):
        g=old.graph("庚申 己卯 甲寅 甲子".split())
        b=next(x for x in imp.inspect(g) if x["规则"]=="P026")
        r=imp.solve(g,[claim("combine",b["前件"])],enabled=[b["ID"]])
        self.assertTrue(any(x["边"]==b["后件"] and x["状态"]=="失效" for x in r["必然边"]))
    def test_no_rules_automatically_enabled(self):
        self.assertEqual(imp.summary(self.g)["已启用"],[])
        with self.assertRaises(ValueError):
            imp.solve(self.g,enabled=["no such rule"])
    def test_all_development_charts_no_unfounded_conclusions(self):
        r=audit.library()
        print("R12K_LIBRARY",json.dumps({k:v for k,v in r.items() if k!="逐盘"},ensure_ascii=False))
        self.assertEqual(r["盘数"],89)
        self.assertGreater(r["实例总数"],0)
        self.assertEqual(r["仅强读自主必然边"],0)
        self.assertEqual(r["互斥盘"],0)

    def test_held_out_negative_projection(self):
        r=audit.held_out_projection()
        print("R12K_HELD_OUT",json.dumps(r,ensure_ascii=False))
        self.assertTrue(r["基线欠定"])
        self.assertEqual(r["推论"]["状态"],"失效")
        self.assertIn("E05",r["推论"]["最小支持"])
        self.assertNotIn("E06",r["推论"]["最小支持"])

    def test_phase_comparison_does_not_invent_prior_effect(self):
        groups=old.build_groups()
        before=groups[("C-YH-024",None,None)]
        after=groups[("C-YH-024","壬戌",None)]
        fact=next(x for x in after["主张"] if x["ID"]=="E05")
        target=next(x for x in after["强读"] if x["ID"]=="E06")["边"][0]
        rule=next(x for x in imp.inspect(after["图"]) if x["规则"]=="P024" and x["前件"] in fact["边"] and x["后件"]==target)
        r=imp.compare_phases(before["图"],after["图"],before_claims=before["主张"],after_claims=[fact],after_enabled=[rule["ID"]])
        row=next(x for x in r["逐边"] if x["稳定边"][2]=="食神生财")
        self.assertEqual(row["前状态"],"欠定")
        self.assertEqual(row["后状态"],"失效")
        self.assertEqual(row["变化"],"后阶段首次有条件结论")
        self.assertIn("E05",row["后证据"])

    def test_frozen_audit(self):
        r=audit.run()
        print("R12K_IMPLICATION",json.dumps({k:v for k,v in r.items() if k!="逐盘"},ensure_ascii=False))
        self.assertEqual(r["阶段盘"],12)
        self.assertGreater(r["规则实例"],0)
        self.assertEqual(r["基线必然边"],4)
if __name__=="__main__":
    unittest.main()
