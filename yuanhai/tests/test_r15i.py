# -*- coding: utf-8 -*-
"""R15i: visible-wealth re-inspection of frozen S2/S3 groups (descriptive)."""
import json
import unittest
from yuanhai.tools import r15i_audit as i

class TestR15i(unittest.TestCase):
    def test_summary_counts(self):
        d=i.run()
        s=d["摘要"]
        self.assertEqual(s["S2正盘数"],3)
        self.assertEqual(s["S2正财显>0"],3)
        self.assertEqual(s["S2负盘数"],11)
        self.assertEqual(s["S2负财显>0"],11)
        self.assertEqual(s["S3盘数"],3)

    def test_p037_in_s2_positive(self):
        d=i.run()
        pil=[["乙卯","癸未","辛酉","戊子"]]
        hits=[r for r in d["S2正"] if r["四柱"] in pil]
        self.assertEqual(len(hits),1)
        self.assertEqual(hits[0]["财显"],2)

if __name__=="__main__":
    unittest.main()
