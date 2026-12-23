"""检查交叉对照的两格未知，以及原有证据和后来补入的区别。"""
import json
import unittest
from yuanhai.tools import r51_counterfactual as cf


class TestCross(unittest.TestCase):
    def test_diagonal_does_not_assign_missing_results(self):
        report = cf.run()
        self.assertEqual(report, json.loads(cf.OUT.read_bytes()))
        rows = report["交叉替换年日支"]
        self.assertEqual(len({tuple(x["四柱"]) for x in rows}), 4)
        self.assertEqual([x["原注水运"] for x in rows], ["受损",None,None,"得利"])
        self.assertEqual([len(x["原局"]["根"]) for x in rows], [0,1,1,2])
        self.assertTrue(rows[1]["假说"]["一根即可"])
        self.assertFalse(rows[1]["假说"]["年癸坐水根"])
        self.assertTrue(rows[2]["假说"]["年癸坐水根"])
        self.assertFalse(rows[2]["假说"]["至少两支有水根"])

    def test_new_root_is_not_a_natal_root(self):
        report = cf.run()
        for case in (report["另例运来才有根"],report["交叉替换年日支"][0]):
            self.assertEqual(case["原局"]["根"], [])
            for stage in case["运"].values():
                self.assertEqual(stage["合看水根"],stage["运带来"])
                self.assertTrue(stage["运带来"])
                self.assertEqual(stage["残留原根"], [])
