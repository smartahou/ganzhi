# -*- coding: utf-8 -*-
import unittest,json
from yuanhai.tools import r11u_source_challenge as audit

class TestR11u(unittest.TestCase):
    def test_elemental_officer_damage_separate_taxonomy(self):
        from yuanhai.engine import paipan,shishen_profile,phase_effects,use_roles,effect_counterfactual
        c=paipan.build_chart_from_pillars(["癸未","癸亥","辛未","癸巳"])
        g=phase_effects.phase_graph(c,shishen_profile.build_profile(c))
        es=[e for e in g["潜在关系"] if e["关系"]=="食神克官候选"]
        self.assertEqual(len(es),3)
        ns={n["id"]:n for n in g["载体"]}
        self.assertFalse(any(e["关系"]=="伤官伤官星" and ns[e["源"]]["stem"]=="癸" for e in g["潜在关系"]))
        self.assertTrue(any(e["关系"]=="伤官伤官星" and ns[e["源"]]["stem"]=="壬" for e in g["潜在关系"]))
        self.assertTrue(all(e["作用"]=="待辨" for e in es))
        r=use_roles.inspect(g)
        self.assertEqual(len(r["食神克官异名候选"]),3)
        self.assertTrue(all(x["状态"]=="欠定" for x in r["食神克官异名候选"]))
        e=es[0]
        a={"边":list(effect_counterfactual.key(e)),"状态":"有效","理由":"反事实，不是自主结论"}
        r=use_roles.inspect(g,selected_use=e["目标"],assumptions=[a])
        self.assertEqual(sum(x["状态"]=="有效" for x in r["食神克官异名候选"]),1)
        self.assertEqual(r["实际用神"],"欠定")
        c=paipan.build_chart_from_pillars(["戊申","辛酉","甲寅","丁卯"])
        g=phase_effects.phase_graph(c,shishen_profile.build_profile(c))
        self.assertFalse(any(e["关系"]=="食神克官候选" for e in g["潜在关系"]))

    def test_expanded_source_challenges(self):
        r=audit.run()
        self.assertEqual(r["新增数"],14)
        self.assertEqual(r["扩充生产覆盖"]["样本"],53)
        self.assertEqual(r["集合正例筛选"]["结构存在"],5)
        self.assertLess(r["集合正例筛选"]["源透干"],5)
        self.assertLess(r["集合正例筛选"]["源目标均透干"],5)
        rows={x["id"]:x for x in r["逐例"]}
        self.assertEqual(rows["R11U-13"]["原文源十神"],["食神"])
        self.assertEqual(rows["R11U-13"]["已建同对象伤官伤官星边数"],0)
        self.assertGreater(rows["R11U-13"]["原文癸丙克向数"],0)
        self.assertIn("所列字面条件通过",rows["R11U-11"]["原有入口读法"])
        self.assertIn("所列字面条件通过",rows["R11U-10"]["原有入口读法"])
        print("R11U_NEW "+json.dumps(r,ensure_ascii=False))
if __name__=="__main__":
    unittest.main()
