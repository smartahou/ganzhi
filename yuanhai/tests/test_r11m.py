# -*- coding: utf-8 -*-
import json
import unittest
from yuanhai.engine import paipan, shishen_profile, phase_effects, action_scope, combination_block as b, tuiyan, effect_counterfactual as cf
from yuanhai.tools import r11m_negative_effect_audit as audit

def fixture(p):
    c=paipan.build_chart_from_pillars(p.split())
    g=phase_effects.phase_graph(c,shishen_profile.build_profile(c))
    return c,g,action_scope.inspect(c,g)

class TestR11m(unittest.TestCase):
    def test_missing_hour_sensitivity(self):
        r=audit.run()
        self.assertTrue(r["结构稳定"])
        self.assertEqual(len(r["假设完成"]),12)
        self.assertTrue(all(x["无假设"]==x["仅合成立"]=="欠定" for x in r["假设完成"]))
        self.assertTrue(all(x["额外强读"]=="条件推得失效" for x in r["假设完成"]))
        self.assertEqual(r["生产自主覆盖"]["样本"],39)
        print("R11M_BLOCK "+json.dumps(r,ensure_ascii=False))

    def test_local_block_not_global(self):
        c,g,s=fixture("庚申 己卯 甲寅 庚午")
        ns={n["id"]:n for n in g["载体"]}
        rows=b.inspect(c,g,s)
        self.assertEqual(len(rows),2)
        row=next(x for x in rows if ns[x["合对"][1]]["position"]=="年")
        k=row["攻身边"]
        self.assertEqual(b.compare(c,g,s,row["合对"],combination=True)["条件结论"],"欠定")
        self.assertEqual(b.compare(c,g,s,row["合对"],combination=False,reading="P026完全阻断强读")["条件结论"],"欠定")
        r=b.compare(c,g,s,row["合对"],combination=True,reading="P026完全阻断强读")
        self.assertEqual(r["新增假设"][0]["边"],k)
        ev=cf.evaluate(g,r["新增假设"])
        attacks=[e for e in ev["日主直接关系"] if e["关系"]=="杀攻身"]
        self.assertEqual(sum(e["条件状态"]=="失效" for e in attacks),1)
        self.assertTrue(any(e["条件状态"]=="欠定" for e in attacks))
        r=b.compare(c,g,s,row["合对"],combination=True,reading="P026完全阻断强读",
                    assumptions=[{"边":k,"状态":"有效","理由":"反事实"}])
        self.assertEqual(r["条件结论"],"假设冲突")
        self.assertEqual(r["新增假设"],[])

    def test_scope_not_other_combination(self):
        c,g,s=fixture("辛丑 乙未 乙卯 丙子")
        self.assertEqual(b.inspect(c,g,s),[])
        c,g,s=fixture("庚申 己卯 甲寅 庚午")
        with self.assertRaises(ValueError):
            b.compare(c,g,s,[999,999],combination=True,reading="P026完全阻断强读")
        r=tuiyan.build_chain(["庚申","己卯","甲寅","庚午"])
        f=next(x["finding"] for x in r["chain"] if x["step"]=="病药·救应")
        self.assertEqual(len(f["卯刃合杀阻断条件"]),2)
        self.assertTrue(all(x["实际攻身"]=="欠定" for x in f["卯刃合杀阻断条件"]))

if __name__=="__main__":
    unittest.main()
