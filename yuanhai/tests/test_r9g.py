# -*- coding: utf-8 -*-
import unittest
from yuanhai.engine import control_balance, paipan, shishen_profile, effect_paths, action_scope, tuiyan


class TestControlBalance(unittest.TestCase):
    def test_effect_and_adequacy_distinct(self):
        self.assertEqual(control_balance.possibilities(effective=True),
                         ["有制但不足", "得宜", "太过"])
        self.assertEqual(control_balance.possibilities(effective=False), ["无有效制伏"])
        self.assertEqual(control_balance.possibilities(effective=False, adequacy="得宜"), [])
        self.assertEqual(control_balance.possibilities(), list(control_balance.STATES))

    def test_strengthening_not_automatic_excess(self):
        r = control_balance.compare("得宜", change="增强", fixed_context=True)
        self.assertEqual([p["后状态"] for p in r["相容转换"]], ["得宜", "太过"])
        r = control_balance.compare("有制但不足", change="增强", fixed_context=True)
        self.assertEqual([p["后状态"] for p in r["相容转换"]], ["有制但不足", "得宜", "太过"])
        self.assertEqual(control_balance.compare("太过","得宜",change="增强",fixed_context=True)["相容转换"], [])

    def test_decreasing_and_context(self):
        r = control_balance.compare("太过", change="减弱", fixed_context=True)
        self.assertEqual(len(r["相容转换"]),4)
        self.assertEqual(len(control_balance.compare()["相容转换"]),16)
        self.assertEqual(len(control_balance.compare(change="不变",fixed_context=True)["相容转换"]),4)
        with self.assertRaises(ValueError):
            control_balance.compare("得宜",change="增强")
        with self.assertRaises(ValueError):
            control_balance.possibilities(effective="有效")

    def test_no_count_verdict(self):
        chart = paipan.build_chart_from_pillars(["乙卯","丙寅","甲子","庚午"])
        p = shishen_profile.build_profile(chart)
        old = shishen_profile.seven_killings(chart,p)
        self.assertGreaterEqual(old["制伏数"],3)
        self.assertIsNone(old["制伏过度提示"])
        self.assertTrue(old["旧要素计数线索"])
        g = effect_paths.analyze_paths(p["positions"],day_stem="甲")
        r = control_balance.inspect(g,action_scope.inspect(chart,g))
        self.assertTrue(r["逐杀"])
        self.assertTrue(all(x["轻重候选"] == list(control_balance.STATES) for x in r["逐杀"]))
        self.assertEqual(r["全局制伏裁决"],"欠定")

    def test_each_target_retained(self):
        r = tuiyan.build_chain(["甲午","丙寅","庚子","丙子"])
        s = next(x for x in r["chain"] if x["step"]=="病药·救应")
        rows = s["finding"]["制伏轻重"]["逐杀"]
        visible = [x for x in rows if x["七杀"]["where"]=="stem"]
        self.assertEqual(len(visible),2)
        self.assertNotEqual(visible[0]["七杀"]["id"],visible[1]["七杀"]["id"])
        self.assertTrue(all(x["实际轻重"]=="欠定" for x in rows))

    def test_order_exhaustive(self):
        for change in ("增强","减弱","不变"):
            r=control_balance.compare(change=change,fixed_context=True)
            actual={(p["原状态"],p["后状态"]) for p in r["相容转换"]}
            expected={(a,b) for i,a in enumerate(control_balance.STATES)
                      for j,b in enumerate(control_balance.STATES)
                      if (i<=j if change=="增强" else i>=j if change=="减弱" else i==j)}
            self.assertEqual(actual,expected)
