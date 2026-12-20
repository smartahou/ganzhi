# -*- coding: utf-8 -*-
"""R15o: 月本气根遇冲/合局 audit checks."""
import unittest


class TestR15o(unittest.TestCase):
    def test_zero_conflict(self):
        from yuanhai.tools import r15o_audit as m
        d = m.run()
        self.assertEqual(d["评分"].get("冲突", 0), 0)

    def test_yuefei_he_and_chong(self):
        from yuanhai.tools import r15o_audit as m
        d = m.run()
        row = next(r for r in d["端点"] if r["id"] == "R15O-02")
        self.assertEqual(row["合局"][0], "亥卯未")
        self.assertIn("酉", row["冲"])
        self.assertEqual(row["判定"], "吻合")

    def test_control_abstains(self):
        from yuanhai.tools import r15o_audit as m
        d = m.run()
        row = next(r for r in d["端点"] if r["id"] == "R15O-04")
        self.assertEqual(row["判定"], "弃权")

    def test_g_blind_spot_witnessed(self):
        from yuanhai.tools import r15o_audit as m
        d = m.run()
        # L710/L712 are undetermined under frozen G series
        for cid in ("R15O-01", "R15O-03"):
            row = next(r for r in d["端点"] if r["id"] == cid)
            self.assertIn("欠定", (row["强度"]["H11"]["G8"], row["强度"]["H11"]["G11"]))


if __name__ == "__main__":
    unittest.main()
