# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import conditional_use, effect_paths, paipan, shishen_profile, tuiyan


class TestConditionalUse(unittest.TestCase):
    def profile(self, gzs):
        c = paipan.build_chart_from_pillars(gzs)
        return shishen_profile.build_profile(c)["positions"]

    def test_two_conditional_branches(self):
        p = self.profile(["丁卯", "己未", "甲寅", "癸酉"])
        r = conditional_use.inspect(p)
        self.assertTrue(r["三类均透"])
        self.assertIsNone(r["条件选路"])
        self.assertEqual([(b["用"], b["去"]) for b in r["分叉"]], [("财", "印"), ("印", "财")])
        for strength, expected in (("身旺", "财"), ("身弱", "印")):
            r = conditional_use.inspect(p, strength)
            self.assertEqual(r["条件选路"]["用"], expected)
            self.assertEqual(r["实际裁决"], "欠定")

    def test_hidden_not_manifest(self):
        p = self.profile(["丁卯", "己未", "甲寅", "甲子"])
        r = conditional_use.inspect(p, "身弱")
        self.assertTrue(r["全藏俱见"])
        self.assertFalse(r["三类均透"])
        self.assertIsNone(r["条件选路"])

    def test_absent_print(self):
        p = self.profile(["丁卯", "己未", "甲寅", "甲戌"])
        self.assertFalse(conditional_use.inspect(p)["分叉"])

    def test_transmission_exact_carriers(self):
        p = self.profile(["戊申", "辛酉", "甲寅", "癸酉"])
        r = effect_paths.analyze_paths(p, day_stem="甲")
        nodes = r["载体"]
        paths = r["传递路径"]
        self.assertTrue(any(x["关系"] == ["财生官", "官生印", "印生身"] and
                            [nodes[i]["stem"] for i in x["路径"]] == ["戊","辛","癸","甲"] for x in paths))
        self.assertTrue(any(x["关系"] == ["财生杀", "杀攻身"] and
                            [nodes[i]["stem"] for i in x["路径"]] == ["戊","庚","甲"] for x in paths))
        self.assertTrue(all(x["作用"] == "欠定" for x in paths))
        self.assertEqual(effect_paths.analyze_paths(p)["传递路径"], [])

    def test_chain(self):
        c = tuiyan.build_chain(["丁卯", "己未", "甲寅", "癸酉"])
        s = next(x for x in c["chain"] if x["step"] == "用神·去留")
        self.assertEqual(len(s["finding"]["伤官财印条件去留"]["分叉"]), 2)
        self.assertIsNone(s["finding"]["伤官财印条件去留"]["条件选路"])


if __name__ == "__main__":
    unittest.main()
