# -*- coding: utf-8 -*-
"""R16a: item reason chains vs frozen edge taxonomy (projection only)."""
import json
import unittest
from yuanhai.engine import paipan, experimental_r16 as r16
from yuanhai.tools import r13b_audit as base

class TestR16a(unittest.TestCase):
    def test_l401_reasons(self):
        c=paipan.build_chart_from_pillars(r16.ITEMS["R16A-01"]["pillars"])
        s=r16.item_reason_scan(c)
        self.assertGreaterEqual(s["边类计数"].get("偏印夺食",0),4)  # 金局剋食可投影
        self.assertEqual(len(s["食伤->正官"]["已有"]),0)            # 乙=食神, 无剋官边
        self.assertGreater(len(s["食伤->正官"]["缺失候选"]),0)      # 分类学缺口

    def test_l1024_reasons(self):
        c=paipan.build_chart_from_pillars(r16.ITEMS["R16A-02"]["pillars"])
        s=r16.item_reason_scan(c)
        self.assertGreater(s["边类计数"].get("财生杀",0),0)
        self.assertGreater(s["边类计数"].get("杀攻身",0),0)

    def test_panel_matches_engine_items(self):
        panel=json.loads((base.ROOT/"kb/supplemental/item_endpoint_r16a.json").read_text(encoding="utf8"))
        self.assertEqual(sorted(c["id"] for c in panel["cases"]),["R16A-01","R16A-02"])
        for case in panel["cases"]:
            self.assertEqual(case["pillars"],r16.ITEMS[case["id"]]["pillars"])
            self.assertEqual(case["locator"],r16.ITEMS[case["id"]]["locator"])

    def test_scan_is_read_only(self):
        c=paipan.build_chart_from_pillars(r16.ITEMS["R16A-01"]["pillars"])
        s=r16.item_reason_scan(c)
        self.assertIn("限制",s)
        self.assertNotIn("新增边",s)

if __name__=="__main__":
    unittest.main()
