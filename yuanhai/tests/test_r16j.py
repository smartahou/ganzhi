# -*- coding: utf-8 -*-
"""R16j: 败财紧口径 (引化) audit checks."""
import unittest


class TestR16j(unittest.TestCase):
    def test_renxu_still_ominous_tight(self):
        from yuanhai.tools import r16j_audit as m
        d = m.run()
        self.assertTrue(d["A460壬戌"]["紧口径仍凶"])
        self.assertIn("月令本气火（丙）", d["A460壬戌"]["引化"])

    def test_l319_veto_clean_tight(self):
        from yuanhai.tools import r16j_audit as m
        d = m.run()
        self.assertTrue(d["L319申酉"]["否决检查通过"])

    def test_tight_not_broader(self):
        from yuanhai.tools import r16j_audit as m
        d = m.run()
        self.assertLessEqual(d["全库"]["紧口径败财(引化)"], d["全库"]["宽口径败财"])


if __name__ == "__main__":
    unittest.main()
