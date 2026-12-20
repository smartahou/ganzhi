# -*- coding: utf-8 -*-
"""R16f: 分歧盘端点落位 audit checks."""
import unittest


class TestR16f(unittest.TestCase):
    def test_run_shape(self):
        from yuanhai.tools import r16f_audit as m
        d = m.run()
        self.assertEqual(len(d["分歧盘全清单"]), 8)
        self.assertGreaterEqual(len(d["端点行"]), 6)

    def test_c1a_no_conflict_on_relevant(self):
        from yuanhai.tools import r16f_audit as m
        d = m.run()
        c1a = d["评分（相关端点+轴外弃权）"]["C1a"]
        self.assertEqual(c1a.get("冲突", 0), 0)
        self.assertGreaterEqual(c1a.get("吻合", 0), 2)

    def test_l401_axis_off_discarded(self):
        from yuanhai.tools import r16f_audit as m
        d = m.run()
        row = [r for r in d["端点行"] if r["id"] == "R16F-03" and r["预测模型"] == "C1b"]
        self.assertTrue(row)
        self.assertIn("轴外", row[0]["判定"])

    def test_r16f02_positive(self):
        from yuanhai.tools import r16f_audit as m
        d = m.run()
        rows = {r["预测模型"]: r for r in d["端点行"] if r["id"] == "R16F-02"}
        self.assertEqual(rows["C1a"]["判定"], "吻合")
        self.assertEqual(rows["C1b"]["判定"], "冲突")


if __name__ == "__main__":
    unittest.main()
