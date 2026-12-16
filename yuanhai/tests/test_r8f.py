# -*- coding: utf-8 -*-
"""Development regressions; known source cases, not holdout."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import effect_paths, paipan, shishen_profile, tuiyan


class TestEffectPathsIntegration(unittest.TestCase):
    def test_classical_dao_shi(self):
        chart = paipan.build_chart_from_pillars(["甲戌", "丙寅", "甲戌", "壬申"])
        r = effect_paths.analyze_paths(shishen_profile.build_profile(chart)["positions"])
        nodes = r["载体"]
        self.assertTrue(any(c["类型"] == "夺食与制杀竞争" and
                            [(nodes[i]["stem"], nodes[i]["position"]) for i in c["路径"]]
                            == [("壬","时"),("丙","月"),("庚","时")]
                            for c in r["竞争路径"]))

    def test_classical_he_sha(self):
        chart = paipan.build_chart_from_pillars(["辛丑", "乙未", "乙卯", "丙子"])
        r = effect_paths.analyze_paths(shishen_profile.build_profile(chart)["positions"])
        nodes = r["载体"]
        self.assertTrue(any(e["关系"] == "合杀" and
                            nodes[e["源"]]["stem"] == "丙" and nodes[e["目标"]]["stem"] == "辛"
                            for e in r["潜在关系"]))

    def test_chain_contains_graph(self):
        chain = tuiyan.build_chain(["甲戌", "丙寅", "甲戌", "壬申"])
        step = next(x for x in chain["chain"] if x["step"] == "病药·救应")
        self.assertTrue(step["finding"]["作用路径"]["竞争路径"])
        self.assertIn("推导", step["certainty"])


if __name__ == "__main__":
    unittest.main()
