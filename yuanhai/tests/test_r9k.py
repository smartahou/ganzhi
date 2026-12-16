# -*- coding: utf-8 -*-
import unittest
from yuanhai.tools import r9k_context_audit as r

class TestR9kContext(unittest.TestCase):
    def test_strict_separate(self):
        x=r.run()
        rows=x["明确标签（既有测试四柱，非新盲测）"]
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0]["id"],"X-YH-004")
        self.assertAlmostEqual(rows[0]["生扶比例"],2/12)
        self.assertEqual([rows[0][k] for k in r.coverage.MODELS],["弱","弱","旺","旺"])
        self.assertTrue(all(v["总数"]==1 for v in x["明确标签比较"].values()))

    def test_contextual_counterexamples(self):
        rows=r.run()["限定语境反例候选（不计准确率）"]
        self.assertEqual(len(rows),2)
        a,b=rows
        self.assertEqual(a["id"],"X-YH-005")
        self.assertEqual([a[k] for k in r.coverage.MODELS],["中","旺","旺","弱"])
        self.assertEqual(b["id"],"X-YH-006")
        self.assertEqual([b[k] for k in r.coverage.MODELS],["弱","弱","旺","旺"])
        self.assertTrue(any(x["柱"]=="日" and x["干"]=="己" and x["气位"]=="本气" for x in b["全藏根"]))
