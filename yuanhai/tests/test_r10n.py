# -*- coding: utf-8 -*-
"""R10n: exact carrier and independent downstream efficacy."""
import unittest
from itertools import product
from yuanhai.engine import effect_paths, action_scope, effect_constraints, effect_counterfactual

def fixture():
    p = {"偏印": [{"stem":"壬","position":"年","where":"stem","qi":None},
                  {"stem":"壬","position":"时","where":"hidden","qi":"中气"}],
         "食神": [{"stem":"丙","position":"月","where":"stem","qi":None}],
         "伤官": [{"stem":"丁","position":"时","where":"stem","qi":None}],
         "偏财": [{"stem":"戊","position":"年","where":"hidden","qi":"本气"}],
         "正官": [{"stem":"辛","position":"日","where":"hidden","qi":"中气"}]}
    g = effect_paths.analyze_paths(p,day_stem="甲")
    chart = {"day_master":{"stem":"甲"},"pillars":[{"branch":"辰"},{"branch":"寅"},{"branch":"戌"},{"branch":"午"}]}
    return g, action_scope.inspect(chart,g)

class TestR10n(unittest.TestCase):
    def test_three_print_functions_and_identity(self):
        g,s=fixture()
        rows=[r for r in s["上游制约"] if effect_counterfactual.key(r["上游关系"])==(4,0,"财克印")]
        self.assertEqual({r["下游关系"]["关系"] for r in rows},{"印生身","印制伤官","偏印夺食"})
        self.assertTrue(all(r["下游关系"]["源"]==0 for r in rows))
        self.assertFalse(any(r["下游关系"]["源"]==1 for r in rows))

    def test_no_unlicensed_implication(self):
        g,s=fixture()
        upstream=(4,0,"财克印")
        downstream=[effect_counterfactual.key(r["下游关系"]) for r in s["上游制约"]
                    if effect_counterfactual.key(r["上游关系"])==upstream]
        result=effect_constraints.solve(g,[upstream]+downstream,
            [{"任一":[(upstream,True)],"依据":"显式假设","解释":"指定财克印有效"}])
        self.assertEqual(result["相容组合"],8)
        self.assertTrue(all(x["状态"]=="欠定" for x in result["逐边结论"][1:]))
        for bits in product((False,True),repeat=3):
            assumptions=[{"边":list(k),"状态":"有效" if v else "失效","理由":"研究假设"}
                         for k,v in zip([upstream]+downstream,[True]+list(bits))]
            r=effect_counterfactual.evaluate(g,assumptions)
            self.assertEqual(len(r["改变的边"]),4)
            self.assertEqual(r["实际用神"],"欠定")

    def test_print_restraint_has_distinct_output_consequences(self):
        g,s=fixture()
        rows=[r for r in s["上游制约"] if effect_counterfactual.key(r["上游关系"])==(0,3,"印制伤官")]
        self.assertEqual({r["下游关系"]["关系"] for r in rows},{"伤官伤官星","伤官生财","食伤泄身"})
        self.assertTrue(all("不证明" in r["限制"] for r in rows))

    def test_single_edge_scenario_never_disables_print(self):
        g,s=fixture()
        r=effect_counterfactual.inspect(g,s)
        result=next(x["对照"] for x in r["局部反事实"] if any(
            e["源"]==0 and e["关系"]=="印制伤官" for e in x["对照"]["改变的边"]))
        self.assertEqual(len(result["改变的边"]),1)
        self.assertTrue(any(e["源"]==0 and e["关系"]=="印生身" and e["条件状态"]=="欠定"
                            for e in result["日主直接关系"]))

if __name__=="__main__":
    unittest.main()
