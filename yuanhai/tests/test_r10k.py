# -*- coding: utf-8 -*-
"""R10k: structural group gates are not effective formation."""
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import heju, paipan, tege, rules, tuiyan

def chart(p):
    return paipan.build_chart_from_pillars(p.split())

class TestR10k(unittest.TestCase):
    def test_full_group_with_and_without_clash(self):
        for p, gate in (("庚午 戊子 庚辰 壬申",False),
                        ("壬申 庚子 庚辰 甲申",True)):
            c=chart(p)
            h=heju.heju_profile(c)
            for rows in (h["三合"],h["会局关系"]):
                g=next(x for x in rows if "申子辰" in x["局"])
                self.assertTrue(g["全字齐"])
                self.assertEqual(g["旧无冲口径"],gate)
                self.assertEqual(g["成局"],gate)
                for k in ("实际成局","实际破局","实际化气"):
                    self.assertEqual(g[k],"欠定")
            self.assertIn("实际成破欠定",rules.rule_heju(c)["conclusion"])

    def test_sanhui_same_contract(self):
        h=heju.heju_profile(chart("戊辰 甲寅 甲辰 丁卯"))
        g=h["三会"][0]
        self.assertTrue(g["旧无冲口径"])
        self.assertEqual(g["实际成局"],"欠定")

    def test_named_pattern_pass_and_conflict(self):
        for p, gate in (("戊申 庚申 戊申 庚申",True),
                        ("甲午 丁卯 戊申 庚申",False)):
            c=chart(p)
            g=next(x for x in tege.tege_profile(c)["候选"] if x["格"]=="合禄格")
            self.assertEqual(g["成立"],gate)
            self.assertEqual(g["实际成格"],"欠定")
            self.assertEqual(g["实际破格"],"欠定")
            self.assertIn("实际成破欠定",rules.rule_tege(c)["conclusion"])

    def test_conflicted_group_not_erased_from_chain(self):
        p="庚午 戊子 庚辰 壬申"
        s=next(x["finding"] for x in tuiyan.build_chain(p.split())["chain"] if x["step"]=="取格候选")
        self.assertTrue(any("申子辰" in x["局"] and not x["旧无冲口径"] for x in s["会局全字候选"]))
        self.assertEqual(s["实际成破"],"欠定")
        g=next(x for x in s["格候选集"] if x["格候选"].startswith("会局："))
        self.assertIn("有冲竞争待辨",g["格候选"])
        self.assertFalse(g["旧无冲口径"])
        self.assertEqual(g["实际成格"],"欠定")

if __name__=="__main__":
    unittest.main()
