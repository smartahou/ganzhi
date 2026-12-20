# -*- coding: utf-8 -*-
"""R26: 喜忧篇拆分器 audit checks."""
import json
import unittest


class TestR26(unittest.TestCase):
    def test_queue_built(self):
        from yuanhai.tools import r26_audit as m
        from yuanhai.tools import r13b_audit as base
        m.run()
        d = json.loads((base.ROOT / "docs/xiji_endpoint_queue.json").read_text(encoding="utf8"))
        self.assertGreaterEqual(d["候选端点数"], 80)
        self.assertEqual(d["总段落"], 135)
        atts = set(d["统计"].keys())
        self.assertTrue(all(a in ("喜候选", "忌候选", "待裁（并见）", "中性（待辨）") for a in atts))

    def test_ids_unique(self):
        from yuanhai.tools import r26_audit as m
        from yuanhai.tools import r13b_audit as base
        m.run()
        d = json.loads((base.ROOT / "docs/xiji_endpoint_queue.json").read_text(encoding="utf8"))
        ids = [r["端点id"] for r in d["端点"]]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main()
