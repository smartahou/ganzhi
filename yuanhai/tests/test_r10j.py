# -*- coding: utf-8 -*-
"""R10j regression witnesses from frozen R9z; not independent birth cases."""
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import congrong, paipan, rules, tuiyan

def chart(s):
    return paipan.build_chart_from_pillars(s.split())

class TestR10j(unittest.TestCase):
    def test_root_group_not_temporal_break(self):
        p = "甲子 丁丑 丙寅 己亥"
        r = congrong.cong_ge(chart(p))
        self.assertEqual(r["从格三态"]["从杀"]["状态"], "条件不足")
        self.assertEqual(r["从格三态"]["从杀"]["实际破格"], "欠定")
        self.assertTrue(r["根局并见"])
        self.assertFalse(r["破格项"])
        self.assertNotIn("破格主凶", str(rules.rule_cong_ge(chart(p))))
        s = next(x["finding"] for x in tuiyan.build_chain(p.split())["chain"] if x["step"]=="取格候选")
        self.assertEqual(s["从格检索状态"]["从杀"]["实际成从"],"欠定")
        self.assertTrue(s["根局并见"])

    def test_minor_hidden_only_count_is_not_formation(self):
        for p, ge in (("庚午 辛巳 乙酉 辛巳","从财"),
                      ("丁卯 丙午 壬午 丙午","从杀")):
            with self.subTest(p=p):
                r = congrong.cong_ge(chart(p))
                st = r["从格三态"][ge]
                self.assertTrue(st["三见检索"])
                self.assertFalse(st["旧无冲会局"])
                self.assertEqual(st["状态"],"条件不足")
                self.assertEqual(st["实际成从"],"欠定")
                c = next(c for c in r["从格候选"] if c["格"]=="弃命"+ge+"格")
                self.assertFalse(c["成立"])
                self.assertIn("成势未证",c["会财"] if ge=="从财" else c["会杀"])

    def test_structural_group_is_not_actual_following(self):
        r = congrong.cong_ge(chart("戊巳 己酉 乙丑 庚戌"))
        c = next(c for c in r["从格候选"] if c["格"]=="弃命从杀格")
        self.assertTrue(c["成立"])  # compatibility: structure gate only
        self.assertEqual(c["实际成从"],"欠定")

if __name__=="__main__":
    unittest.main()
