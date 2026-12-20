# -*- coding: utf-8 -*-
"""R20/R21: P-J/P-X 影子机制与 P-E 竞争模型 audit checks."""
import unittest


class TestR20(unittest.TestCase):
    def test_guards(self):
        from yuanhai.tools import r20_audit as m
        d = m.run()
        self.assertFalse(d["反例护栏"]["L319癸酉"]["P-J触发"])
        self.assertFalse(d["反例护栏"]["A460己未"]["P-J触发"])
        self.assertFalse(d["反例护栏"]["A460辛酉"]["P-J触发"])

    def test_endpoints_20(self):
        from yuanhai.tools import r20_audit as m
        d = m.run()
        self.assertEqual(d["端点回归"]["通过"], 20)
        self.assertEqual(d["端点回归"]["总数"], 20)


class TestR21(unittest.TestCase):
    def test_endpoint_invariance(self):
        from yuanhai.tools import r21_audit as m
        d = m.run()
        self.assertTrue(d["端点不变性"]["A460辛酉仍凶"])

    def test_disputes_exist(self):
        from yuanhai.tools import r21_audit as m
        d = m.run()
        self.assertGreater(d["全库分歧面"].get("分族翻吉柱数", 0), 0)
        self.assertGreater(len(d["争议盘清单"]), 0)


if __name__ == "__main__":
    unittest.main()
