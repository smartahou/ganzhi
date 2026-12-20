# -*- coding: utf-8 -*-
"""R16i: 败财之地 P-G' audit checks."""
import unittest


class TestR16i(unittest.TestCase):
    def test_a460_zero_conflict(self):
        from yuanhai.tools import r16i_audit as m
        d = m.run()
        self.assertEqual(d["A460评分"].get("冲突", 0), 0)
        self.assertEqual(d["A460评分"].get("吻合(P-G'败财)"), 1)

    def test_l319_veto_clean(self):
        from yuanhai.tools import r16i_audit as m
        d = m.run()
        self.assertEqual(d["L319否决"], [])
        # 酉丑半合金 = 财五行 => 财存
        you = next(r for r in d["L319申酉十运P-G'"] if r["运"][1] == "酉")
        self.assertFalse(you["P-G'"])

    def test_renxu_bai_cai_witness(self):
        from yuanhai.tools import r16i_audit as m
        d = m.run()
        row = next(r for r in d["A460阶段"] if r["运"] == "壬戌")
        self.assertEqual(row["败财合"][0][0], "寅")
        self.assertEqual(row["败财合"][0][1], "火")


if __name__ == "__main__":
    unittest.main()
