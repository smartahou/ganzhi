# -*- coding: utf-8 -*-
import json
import unittest
from pathlib import Path
from yuanhai.tools import r9_root_audit as r

ROOT=Path(__file__).resolve().parents[1]

class TestRootAudit(unittest.TestCase):
    def test_source_anchors(self):
        doc=json.loads((ROOT/"docs/root_sources_r9x.json").read_text(encoding="utf-8"))
        lines=(ROOT.parent/doc["source"]).read_text(encoding="utf-8").split("\n")
        self.assertEqual(len(doc["anchors"]),18)
        for x in doc["anchors"]:
            self.assertIn(x["quote"],lines[x["line"]-1])

    def test_structural_non_equivalence(self):
        rows=r.run()["十干十二支"]
        self.assertEqual(len(rows),120)
        lu=[x for x in rows if x["临官禄位代理"]]
        self.assertEqual(len(lu),10)
        self.assertTrue(all(x["同干藏"] for x in lu))
        self.assertEqual(sum(x["同五行本气"] for x in lu),8)
        birth=[x for x in rows if x["长生位次"]=="长生"]
        self.assertEqual(sum(x["同五行藏"] for x in birth),5)
        self.assertTrue(r.inspect("戊","巳")["临官禄位代理"])
        self.assertFalse(r.inspect("戊","巳")["同五行本气"])
        self.assertFalse(r.inspect("丁","酉")["同五行藏"])
        self.assertTrue(r.inspect("丁","未")["同干藏"])
        self.assertFalse(r.inspect("丁","未")["临官禄位代理"])

    def test_known_scope_counterexamples(self):
        by_id={x["id"]:x for x in r.run()["命例"]}
        self.assertEqual(by_id["C-YH-018"]["旧标签"],"弱")
        self.assertTrue(by_id["C-YH-018"]["有临官"])
        self.assertTrue(by_id["C-YH-018"]["有同干藏"])
        self.assertFalse(by_id["C-YH-018"]["有本气同类"])
        self.assertTrue(by_id["C-YH-018"]["范围"])
        self.assertTrue(by_id["C-YH-012"]["有本气同类"])
        self.assertTrue(by_id["C-YH-012"]["范围"])
        self.assertFalse(by_id["C-YH-007"]["有同五行藏"])
        self.assertTrue(by_id["C-YH-024"]["有临官"])
