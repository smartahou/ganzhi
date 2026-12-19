# -*- coding: utf-8 -*-
import unittest
from yuanhai.tools import r15d_audit

class TestR15d(unittest.TestCase):
    def test_panel(self):
        import json
        from yuanhai.tools.r13b_audit import ROOT
        from yuanhai.tools.r9_external_strength import calendar_consistent
        panel=json.loads((ROOT/r15d_audit.PANEL).read_text(encoding="utf8"))
        for case in panel["cases"]:
            self.assertTrue(calendar_consistent(case["pillars"]),case["id"])
            self.assertTrue(case["anchor"])

    def test_archive(self):
        r=r15d_audit.run()
        self.assertEqual(r["去重"],5)
        by={e["id"]:e for e in r["端点"]}
        # L710 explicit 身弱 and L712 explicit 身旺: frozen G8 abstains, no conflict.
        for ident in ("R15D-04","R15D-05"):
            for m in ("H11","H13"):
                self.assertEqual(by[ident]["模型"][m]["G8"],"欠定")
        # L401 名利无成盘 belongs to the S2 negative (wealth-hurts-print) band.
        for m in ("H11","H13"):
            self.assertEqual(by["R15D-01"]["模型"][m]["S2负"],"实验忌财候选（身非旺月印有财）")
        # L319 phase-death chart is killer-heavy under K6 and cannot bear wealth.
        self.assertEqual(by["R15D-02"]["模型"]["K6"],"弱候选")
        for m in ("H11","H13"):
            self.assertEqual(by["R15D-02"]["模型"][m]["C6"],"不能任财")

if __name__=="__main__":
    unittest.main()
