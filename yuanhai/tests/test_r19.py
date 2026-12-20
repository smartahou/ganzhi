# -*- coding: utf-8 -*-
"""R19: 印轴岁运规则 audit checks."""
import unittest


class TestR19(unittest.TestCase):
    def test_guihai_official_not_omen(self):
        from yuanhai.tools import r19_audit as m
        d = m.run()
        row = next(r for r in d["端点"] if r["运"] == "癸亥")
        self.assertEqual(row["预测"], "不妨")
        self.assertTrue(row["判定"].startswith("吻合"))

    def test_gengshen_wealth_breaks_print(self):
        from yuanhai.tools import r19_audit as m
        d = m.run()
        row = next(r for r in d["端点"] if r["运"] == "庚申")
        self.assertTrue(row["R-IND-1财"])
        self.assertEqual(row["判定"], "吻合(R-IND-1)")

    def test_yuefei_not_print_month(self):
        from yuanhai.tools import r19_audit as m
        d = m.run()
        self.assertFalse(d["岳飞对照"]["印格"])
        self.assertEqual(d["岳飞对照"]["月支十神"], "劫财")


if __name__ == "__main__":
    unittest.main()
