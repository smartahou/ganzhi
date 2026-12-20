# -*- coding: utf-8 -*-
"""R15k: C1a/C1b divergence list over the corpus (structural, unlabeled)."""
import unittest
from yuanhai.tools import r15k_audit as k

class TestR15k(unittest.TestCase):
    def test_divergence_population(self):
        d=k.run()
        rows=d["分歧盘"]
        self.assertEqual(len(rows),8)  # 偏印月+财显
        self.assertTrue(all(r["月印"]=="偏印" and r["C1a"]=="不忌财/需财" and r["C1b"]=="惧财" for r in rows))
        self.assertEqual(d["统计"].get("偏印:财显盘"),8)
        self.assertEqual(d["统计"].get("正印:财显盘"),7)
        self.assertEqual(d["统计"].get("正印财显同侧(俱忌)"),7)

if __name__=="__main__":
    unittest.main()
