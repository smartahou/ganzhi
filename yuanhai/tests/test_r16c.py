# -*- coding: utf-8 -*-
"""R16c: 食伤克官 shadow layer against textual endpoints (seen, 3 machine-checkable)."""
import json
import unittest
from yuanhai.engine import paipan, experimental_r16 as r16
from yuanhai.tools import r13b_audit as base

def n_pairs(pillars):
    s=r16.shadow_edges(paipan.build_chart_from_pillars(pillars))
    return sum(1 for e in s["影子边"] if e["边"]=="食伤克官候选(影子)")

class TestR16c(unittest.TestCase):
    def test_positive_endpoint_l401(self):
        self.assertEqual(n_pairs(["乙巳","乙酉","癸酉","乙卯"]),4)

    def test_negative_endpoint_officer_intact(self):
        # 己未己巳丁未辛丑: 正官壬 natal-absent -> no fabricated 剋官 pair.
        self.assertEqual(n_pairs(["己未","己巳","丁未","辛丑"]),0)

    def test_luck_layer_not_backfilled(self):
        # 戊子丁巳甲辰丙寅: 官凶只在庚申辛酉运; natal shadow pairs must be 0.
        self.assertEqual(n_pairs(["戊子","丁巳","甲辰","丙寅"]),0)

    def test_panel_pillars_match(self):
        panel=json.loads((base.ROOT/"kb/supplemental/shadow_endpoint_r16c.json").read_text(encoding="utf8"))
        by={c["id"]:c for c in panel["cases"]}
        self.assertEqual(by["R16C-01"]["pillars"],["乙巳","乙酉","癸酉","乙卯"])
        self.assertEqual(by["R16C-02"]["pillars"],["己未","己巳","丁未","辛丑"])
        self.assertEqual(by["R16C-03"]["pillars"],["戊子","丁巳","甲辰","丙寅"])

if __name__=="__main__":
    unittest.main()
