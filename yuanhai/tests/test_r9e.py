# -*- coding: utf-8 -*-
import unittest
from yuanhai.engine import paipan, shishen_profile, effect_paths, action_scope, effect_counterfactual, tuiyan


class TestEffectCounterfactual(unittest.TestCase):
    def graph(self, gzs):
        chart = paipan.build_chart_from_pillars(gzs)
        prof = shishen_profile.build_profile(chart)
        g = effect_paths.analyze_paths(prof["positions"], day_stem=chart["day_master"]["stem"])
        return g, action_scope.inspect(chart, g)

    def test_specific_killer_only(self):
        g, s = self.graph(["丙寅","辛卯","乙卯","辛丑"])
        r = effect_counterfactual.inspect(g, s)
        c = next(x for x in r["局部反事实"] if "合杀" in x["假设"])["对照"]
        attacks = [x for x in c["日主直接关系"] if x["关系"] == "杀攻身"]
        self.assertEqual(sum(x["条件状态"] == "失效" for x in attacks), 1)
        self.assertGreaterEqual(sum(x["条件状态"] == "欠定" for x in attacks), 1)
        self.assertEqual(c["实际旺衰"], "欠定")
        self.assertTrue(all(x["条件状态"] == "欠定" for x in r["基线"]["日主直接关系"]))

    def test_wealth_killer_path_blocked(self):
        g, _ = self.graph(["戊申","辛酉","甲寅","癸酉"])
        attack = next(x for x in g["潜在关系"] if x["关系"] == "杀攻身")
        k = list(effect_counterfactual.key(attack))
        r = effect_counterfactual.evaluate(g,[{"边":k,"状态":"失效","理由":"反事实"}])
        self.assertTrue(any(x["条件状态"] == "路径受阻（假设）" and x["关系"] == ["财生杀","杀攻身"] for x in r["传递路径"]))
        self.assertTrue(all(x["条件状态"] == "欠定" for x in r["传递路径"] if x["关系"] == ["财生官","官生印","印生身"]))
        self.assertEqual(len(r["改变的边"]),1)

    def test_all_edges_needed(self):
        g, _ = self.graph(["戊申","辛酉","甲寅","癸酉"])
        p = next(x for x in g["传递路径"] if x["关系"] == ["财生官","官生印","印生身"])
        ks = list(zip(p["路径"],p["路径"][1:],p["关系"]))
        a = [{"边":list(k),"状态":"有效","理由":"测试假设"} for k in ks]
        def state(xs):
            r = effect_counterfactual.evaluate(g,xs)
            return next(x["条件状态"] for x in r["传递路径"] if x["路径"] == p["路径"])
        self.assertEqual(state(a[:-1]), "欠定")
        self.assertEqual(state(a), "路径贯通（假设）")

    def test_invalid_and_conflicting(self):
        g, _ = self.graph(["戊申","辛酉","甲寅","癸酉"])
        k = list(effect_counterfactual.key(g["潜在关系"][0]))
        a = {"边":k,"状态":"有效","理由":"测试"}
        with self.assertRaises(ValueError):
            effect_counterfactual.evaluate(g,[a,{**a,"状态":"失效"}])
        with self.assertRaises(ValueError):
            effect_counterfactual.evaluate(g,[{"边":[999,999,"不存在"],"状态":"有效","理由":"测试"}])
        with self.assertRaises(ValueError):
            effect_counterfactual.evaluate(g,[{**a,"理由":""}])

    def test_integration(self):
        r = tuiyan.build_chain(["辛丑","乙未","乙卯","丙子"])
        s = next(s for s in r["chain"] if s["step"] == "病药·救应")
        self.assertTrue(s["finding"]["作用反事实"]["局部反事实"])
        self.assertEqual(s["finding"]["作用反事实"]["基线"]["实际用神"], "欠定")
