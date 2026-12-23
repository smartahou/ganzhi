"""A145 单字校读、岁运必要条件与假设历表交集。"""
import json
import unittest

from yuanhai.tools import r43_calendar as audit


class TestA145Calendar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = audit.run()

    def test_source_kept(self):
        report = self.result
        self.assertEqual(json.loads(json.dumps(report)), report)
        self.assertEqual(report["source_id"], "YH-004-P032")
        self.assertEqual(report["fixed"], ["辛未", "丙寅", "甲午"])
        self.assertEqual(report["original"], {
            "pillars": "乙丑乙亥壬申乙巳", "valid": False, "expected_month": "丁亥",
            "steps": {"逆": 4}, "year_offset": 1, "worlds": [],
        })

    def test_single_edits(self):
        report = self.result
        self.assertEqual(report["single_edits"], 80)
        valid = {r["pillars"]: r for r in report["valid_edits"]}
        self.assertEqual(set(valid), {"己丑乙亥壬申乙巳", "乙丑丁亥壬申乙巳", "乙丑乙酉壬申乙巳"})
        self.assertEqual(report["candidates"], ["己丑乙亥壬申乙巳"])
        self.assertEqual(valid["己丑乙亥壬申乙巳"]["worlds"],
                         [{"direction": "逆", "gender": "M", "step": 4, "delta": 37}])
        for alt in ("乙丑丁亥壬申乙巳", "乙丑乙酉壬申乙巳"):
            self.assertFalse(valid[alt]["steps"])

    def test_month_intersection(self):
        result = self.result["calendar"]
        if not result["available"]:
            self.assertIsNone(result["overlaps"])
            self.skipTest("具体时刻依赖 sxtwl")
        rows = result["rows"]
        self.assertEqual((len(rows), result["overlaps"], result["full_months"]), (6, 3, 3))
        self.assertEqual([r["birth"] for r in rows if r["full_month"]],
                         ["1049-11-16", "1289-11-17", "1529-11-20"])
        for r in rows:
            self.assertEqual(int(r["birth"][:4]) + 37, r["event_year"])
            start, end = r["step_age"]
            a, b = r["month_age"]
            if r["full_month"]:
                self.assertTrue(start < a < b < end)
                self.assertTrue(31 < r["overlap_days"] < 32)
            else:
                self.assertLess(b, start)
                self.assertEqual(r["overlap_days"], 0)
