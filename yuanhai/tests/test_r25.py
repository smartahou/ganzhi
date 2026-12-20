# -*- coding: utf-8 -*-
"""R25: 神煞格层（阳刃/日刃/魁罡/日贵/日德）audit checks."""
import unittest


class TestR25(unittest.TestCase):
    def test_ge_canzheng_endpoint(self):
        from yuanhai.tools import r25_audit as m
        d = m.run()
        ep = d["端点葛参政命"]
        self.assertTrue(ep["通过"])
        self.assertEqual(ep["方向"], "吉候选")
        self.assertEqual(ep["凶候选"], [])
        self.assertTrue(ep["格局"]["日刃"])

    def test_detect_kinds(self):
        from yuanhai.engine import paipan, experimental_r25 as r25
        c = paipan.build_chart_from_pillars(["壬申", "壬子", "庚戌", "己卯"])
        d = r25.detect(c)
        self.assertTrue(d["魁罡"])
        c2 = paipan.build_chart_from_pillars(["甲寅", "丙寅", "壬子", "庚子"])
        d2 = r25.detect(c2)
        self.assertEqual(d2["阳刃"]["支"], "子")
        self.assertTrue(d2["日刃"])

    def test_scan_present(self):
        from yuanhai.tools import r25_audit as m
        d = m.run()
        agg = d["全库"]
        self.assertGreater(agg.get("格:阳刃", 0), 0)
        self.assertGreater(agg.get("格:魁罡", 0), 0)


if __name__ == "__main__":
    unittest.main()
