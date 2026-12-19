# -*- coding: utf-8 -*-
"""R13b: one audit test, no frozen source edits or production rule changes."""
import json
import unittest
from yuanhai.tools import r13b_audit

class TestR13b(unittest.TestCase):
    def test_historical_recompute_and_experimental_comparison(self):
        r=r13b_audit.run()
        # Emit actual counts even if a historical invariant changed.
        print("R13B_AUDIT="+json.dumps(r,ensure_ascii=False,sort_keys=True),flush=True)
        self.assertEqual(r["样本"],89)
        self.assertEqual(r["严格"]["有格候选"],89)
        self.assertEqual(r["严格"]["自主旺衰"],0)
        self.assertEqual(r["严格"]["自主成破"],0)
        self.assertEqual(r["严格"]["自主用神"],0)
        self.assertEqual(r["严格"]["完整六格路线盘"],0)
        for m in ("H1","H2","H3"):
            for k in ("R11U-01","R11U-02","R11U-03"):
                self.assertEqual(r["挑战"][k][m]["财生官"],"实验有效")
        self.assertEqual(r["挑战"]["R12D-01"]["H3"]["财生官"],"实验有效")
        self.assertEqual(r["挑战"]["R11U-03"]["H4"]["财生官"],"实验不足")
        for m in ("H1","H2","H3","H4"):
            self.assertEqual([x["财克印"][m] for x in r["阶段"]],
                             ["结构缺失","结构缺失","实验有效"])

        from yuanhai.engine import experimental_r13 as exp
        phases=exp.build_experiment("己卯 丁卯 丙辰 壬辰".split(),"癸亥","庚申")["阶段"]
        self.assertEqual([p["自主推演"]["模型"]["H1"]["财克印"] for p in phases],
                         ["结构缺失","结构缺失","实验有效"])
