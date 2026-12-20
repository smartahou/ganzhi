# -*- coding: utf-8 -*-
"""R15n: P-B 精化 (G11 交叉) audit checks."""
import unittest


class TestR15n(unittest.TestCase):
    def test_l319_must_fire(self):
        from yuanhai.tools import r15n_audit as m
        d = m.run()
        self.assertTrue(d["L319"]["申酉P-B'(G弱)"])
        self.assertTrue(d["L319"]["申酉P-A"])

    def test_a460_control_no_fire(self):
        from yuanhai.tools import r15n_audit as m
        d = m.run()
        self.assertEqual(d["A460控制"]["其中P-B'触发"], [])
        self.assertGreater(d["A460控制"]["财得地运数"], 0)

    def test_overbreadth_direction(self):
        from yuanhai.tools import r15n_audit as m
        d = m.run()
        # refinement must not be broader than the old criterion
        self.assertLessEqual(d["全库"]["P-B'精化数"], d["全库"]["P-B旧过宽数"])


if __name__ == "__main__":
    unittest.main()
