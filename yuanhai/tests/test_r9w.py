# -*- coding: utf-8 -*-
import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class TestStrengthSemantics(unittest.TestCase):
    def test_exact_anchors_and_search_counts(self):
        r=json.loads((ROOT/"docs/strength_semantics_r9w.json").read_text(encoding="utf-8"))
        lines=(ROOT.parent/r["source"]).read_text(encoding="utf-8").split("\n")
        self.assertEqual(len(r["anchors"]),19)
        for x in r["anchors"]:
            self.assertIn(x["quote"],lines[x["line"]-1])
        for term,count in r["counts"].items():
            self.assertEqual(sum(term in l for l in lines),count)
        self.assertEqual(len(r["hypotheses"]),3)
        self.assertEqual(r["hypotheses"][0]["status"],"严格排他定义不支持")
        self.assertEqual(r["hypotheses"][1]["status"],"未证")
