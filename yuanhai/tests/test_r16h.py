# -*- coding: utf-8 -*-
"""R16h: A460 岁运层第二端点 — P-E / P-F'(已否决) audit checks."""
import unittest


class TestR16h(unittest.TestCase):
    def test_pe_hits_on_officer_stages(self):
        from yuanhai.tools import r16h_audit as m
        d = m.run()
        row = next(r for r in d["A460阶段"] if r["运"] == "辛酉")
        self.assertTrue(row["P-E"])
        self.assertTrue(row["判定"].startswith("吻合"))

    def test_pf_veto_recorded_on_l319(self):
        from yuanhai.tools import r16h_audit as m
        d = m.run()
        # P-F' (枭边) fires on L319 乙酉 => veto confirmed and recorded
        self.assertTrue(any(v["运"] == "乙酉" for v in d["L319申酉枭边否决"]))

    def test_a460_pf_on_renxu(self):
        from yuanhai.tools import r16h_audit as m
        d = m.run()
        row = next(r for r in d["A460阶段"] if r["运"] == "壬戌")
        self.assertTrue(row["P-F'"])
        self.assertTrue(row["判定"].startswith("吻合"))


if __name__ == "__main__":
    unittest.main()
