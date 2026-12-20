# -*- coding: utf-8 -*-
"""R15m: L319 岁运层 伤官见官×财救 audit (frozen directional checks)."""
import unittest


class TestR15m(unittest.TestCase):
    def test_l319_scenario_and_both_readings(self):
        from yuanhai.tools import r15m_audit as m
        d = m.run()
        n = d["L319原局"]
        self.assertTrue(n["场景S"])
        self.assertEqual(n["日主本气自根"], 0)
        v = d["L319判读"]
        self.assertTrue(v["申酉阶段财得地"])
        self.assertTrue(v["两读同真申酉"])
        self.assertTrue(v["端点吻合"])

    def test_corpus_scenario_nonempty(self):
        from yuanhai.tools import r15m_audit as m
        d = m.run()
        self.assertGreater(d["119盘场景S盘数"], 0)
        agg = d["119盘阶段类计数"]
        self.assertGreater(agg.get("财得地", 0), 0)

    def test_pc_pd_exclusive_with_pa(self):
        from yuanhai.tools import r15m_audit as m
        d = m.run()
        # spot-check semantics on L319 60 luck rows via week evaluator
        import json
        from yuanhai.engine import paipan
        case = json.loads((m.base.ROOT / "kb/supplemental/luck_endpoint_r15m.json").read_text(encoding="utf8"))["cases"][0]
        c = paipan.build_chart_from_pillars(case["pillars"])
        ev = m.eval_chart(c, m.JIAZI)
        for r in ev["阶段"]:
            if r["P-A(财得地吉)"]:
                self.assertFalse(r["P-C(干虚露不救)"])
                self.assertFalse(r["P-D(印运不妨)"])


if __name__ == "__main__":
    unittest.main()
