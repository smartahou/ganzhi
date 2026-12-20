# -*- coding: utf-8 -*-
"""R16g: 有效财限定 audit checks."""
import unittest


class TestR16g(unittest.TestCase):
    def test_l401_dissolved_structurally(self):
        from yuanhai.tools import r16g_audit as m
        d = m.run()
        row = next(r for r in d["端点明细"] if r["id"] == "R16F-03")
        self.assertEqual(row["有效财"], 0)
        self.assertEqual(row["C1a有效财预测"], "欠定")

    def test_p037_wealth_preserved(self):
        from yuanhai.tools import r16g_audit as m
        d = m.run()
        row = next(r for r in d["端点明细"] if r["id"] == "R16F-01")
        self.assertGreaterEqual(row["有效财"], 2)
        self.assertEqual(row["C1a有效财预测"], "吉")

    def test_s2_positive_all_have_effective_wealth(self):
        from yuanhai.tools import r16g_audit as m
        d = m.run()
        self.assertEqual(len(d["S2正组回查"]), 3)
        for r in d["S2正组回查"]:
            self.assertGreaterEqual(r["有效数"], 1)

    def test_no_new_conflict(self):
        from yuanhai.tools import r16g_audit as m
        d = m.run()
        self.assertEqual(d["重评分"]["C1a有效财"].get("冲突", 0), 0)


if __name__ == "__main__":
    unittest.main()
