# -*- coding: utf-8 -*-
"""R23/R24: 全语料台账与限层收窄重扫 audit checks."""
import unittest


class TestR23(unittest.TestCase):
    def test_ledger_complete(self):
        from yuanhai.tools import r23_audit as m
        import json
        m.run()
        d = json.loads(m.OUT.read_text(encoding="utf8"))
        cov = d["覆盖率"]
        self.assertEqual(cov["总段落数"], 2436)
        self.assertLessEqual(cov["待审占比"], 5.0)
        # 段落 id 唯一
        ids = [s["段落id"] for s in d["段落"]]
        self.assertEqual(len(ids), len(set(ids)))
        # 每段都有处置与理由
        for s in d["段落"]:
            self.assertTrue(s["处置"])
            self.assertTrue(s["理由"])

    def test_anchor_not_self_polluted(self):
        from yuanhai.tools import r23_audit as m
        import json
        m.run()
        d = json.loads(m.OUT.read_text(encoding="utf8"))
        # 锚点数必须远小于段落总数（防自扫描污染；R42 规则回链后已建模锚点 408，阈值随轮次上调）
        self.assertLess(d["覆盖率"]["已引用断语锚点数"], 500)


class TestR24(unittest.TestCase):
    def test_rate_invariance(self):
        import json
        from yuanhai.tools import r13b_audit as base
        d = json.loads((base.ROOT / "docs/r24_results.json").read_text(encoding="utf8"))
        full = d["汇总"]["全60"]; win = d["汇总"]["窗口12"]
        full_fn = full.get("凶候选", 0) + full.get("凶候选（冲突标记，吉凶并见）", 0)
        win_fn = win.get("凶候选", 0) + win.get("凶候选（冲突标记，吉凶并见）", 0)
        full_rate = full_fn / sum(full.values())
        win_rate = win_fn / sum(win.values())
        #  invariance: |rate diff| < 5pp
        self.assertLess(abs(full_rate - win_rate), 0.05)


if __name__ == "__main__":
    unittest.main()
