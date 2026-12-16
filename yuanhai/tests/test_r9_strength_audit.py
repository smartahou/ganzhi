# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools import r9_strength_audit


class TestStrengthAudit(unittest.TestCase):
    def test_development_set_and_baselines(self):
        r = r9_strength_audit.run()
        self.assertEqual(len(r["命例"]), 9)
        self.assertEqual(r["非弱附例"], ["C-YH-004"])
        self.assertEqual(r["旺弱八例比较"], {
            "计数基线": {"一致": 2, "相反": 2, "中间态": 4, "总数": 8},
            "月支基线": {"一致": 5, "相反": 3, "中间态": 0, "总数": 8},
            "全藏根基线": {"一致": 6, "相反": 2, "中间态": 0, "总数": 8},
            "本气根基线": {"一致": 7, "相反": 1, "中间态": 0, "总数": 8},
        })

    def test_counterexamples(self):
        rows = {r["id"]: r for r in r9_strength_audit.run()["命例"]}
        a, b = rows["C-YH-012"], rows["C-YH-013"]
        self.assertAlmostEqual(a["生扶比例"], 2/3)
        self.assertEqual((a["标签"], a["计数基线"], a["本气根基线"]), ("弱", "旺", "旺"))
        self.assertAlmostEqual(b["生扶比例"], .375)
        self.assertEqual((b["标签"], b["计数基线"]), ("旺", "弱"))
        self.assertEqual(rows["C-YH-004"]["计数基线"], "弱")


if __name__ == "__main__":
    unittest.main()
