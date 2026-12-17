# -*- coding: utf-8 -*-
"""R10l: historical conditions are not individual risk verdicts."""
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import geju_life_death as gj, paipan, rules

def chart(s):
    return paipan.build_chart_from_pillars(s.split())

class TestR10l(unittest.TestCase):
    def test_cooccurrence_does_not_establish_harm(self):
        c=chart("甲午 丙寅 庚子 丙子")
        r=gj.geju_life_death(c)
        self.assertTrue(r["原局病根"])
        for row in r["原局病根"]:
            self.assertEqual(row["实际病根"],"欠定")
            self.assertEqual(row["实际救应"],"欠定")
            self.assertTrue(row["待证条件"])
            self.assertTrue(row["已见载体"])
            self.assertNotIn("必死",row["判"])
        self.assertNotIn("最高风险",str(r["候选"]))

    def test_phase_pairs_do_not_relabel_natal_pairs(self):
        c=chart("甲子 丙寅 甲午 丙寅")
        a=gj._suiyun_chonghe(c,None,"甲子")
        pairs=[p for p in a["逐载体"] if p["关系"]=="六冲"]
        self.assertEqual(len(pairs),1)
        self.assertEqual({n["柱"] for n in pairs[0]["载体"]},{"大运","日"})
        self.assertEqual(pairs[0]["实际效力"],"欠定")

    def test_phase_pair_between_luck_and_year(self):
        c=chart("甲寅 丙寅 甲寅 丙寅")
        a=gj._suiyun_chonghe(c,"庚午","甲子")
        p=next(p for p in a["逐载体"] if p["关系"]=="六冲")
        self.assertEqual(p["范围"],"岁运之间")
        self.assertEqual({n["柱"] for n in p["载体"]},{"大运","流年"})

    def test_year_wealth_is_not_wealth_luck(self):
        c=chart("戊辰 丙子 甲子 戊辰")
        r=gj.geju_life_death(c,"戊午",None)
        self.assertFalse(r["岁运触发"]["印绶死绝对照"]["财运线索"])
        d=next(x for x in r["岁运触发"]["引动病根"] if x["病根"]=="印綬见财")
        self.assertEqual(set(d["逐阶段重见"]),{"流年"})
        self.assertEqual(d["实际引动"],"欠定")
        self.assertIn("条件不足",d["级别"])
        self.assertIn("非实际病根",rules.rule_geju_life_death(c,"戊午")["conclusion"])

if __name__=="__main__":
    unittest.main()
