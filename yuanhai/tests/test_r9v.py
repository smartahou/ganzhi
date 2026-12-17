# -*- coding: utf-8 -*-
import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class TestStrengthReasoning(unittest.TestCase):
    def test_source_anchors_and_case_identity(self):
        report=json.loads((ROOT/"docs/strength_reasoning_r9v.json").read_text(encoding="utf-8"))
        raw=(ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf-8")
        cases={x["id"]:x for x in json.loads((ROOT/"kb/cases/cases.json").read_text(encoding="utf-8"))["cases"]}
        self.assertEqual(len(report["cases"]),10)
        self.assertEqual(len({tuple(x["pillars"]) for x in report["cases"]}),10)
        for r in report["cases"]:
            self.assertEqual(r["pillars"],cases[r["id"]]["pillars"])
            marker="【"+"，".join(r["pillars"])+"】"
            para=raw[raw.index(marker):].split("\n\n")[0]
            for q in [r["anchor"],*r["explicit_quotes"]]:
                self.assertIn(q,para)
            self.assertTrue(r["open"])
        by_id={x["id"]:x for x in report["cases"]}
        for cid in ("C-YH-004","C-YH-009"):
            self.assertEqual(by_id[cid]["explicit_quotes"],[])
        self.assertIn("局部",by_id["C-YH-012"]["label"])
        self.assertIn("相对",by_id["C-YH-018"]["label"])
        self.assertIn(report["old_holdout_context"]["anchor"],raw)
