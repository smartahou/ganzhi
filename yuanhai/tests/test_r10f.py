# -*- coding: utf-8 -*-
import os
import sys
import unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import paipan, strength_evidence

def inspect(pillars):
    return strength_evidence.inspect(paipan.build_chart_from_pillars(pillars))

def counts(r):
    return [x["计数"] for x in r["得地"]["认根口径对照"]]

class TestR10f(unittest.TestCase):
    def test_c006_explicit_wang_despite_no_unclashed_exact_root(self):
        r=inspect(["辛丑","丁酉","丁巳","丁未"])
        self.assertEqual(counts(r),[2,1,1,0])
        roots=r["得地"]["根载体"]
        self.assertEqual({(x["支"],x["干"]) for x in roots},{("巳","丙"),("未","丁")})
        self.assertTrue(all(x["依托效力"]=="欠定" for x in roots))
        self.assertEqual(r["综合旺衰"],"欠定")

    def test_c004_nonweak_is_not_wang_label(self):
        r=inspect(["己未","己巳","丁未","辛丑"])
        self.assertEqual(counts(r),[3,1,2,0])
        self.assertEqual(r["综合旺衰"],"欠定")

    def test_c013_clashed_root_pre_damage_context(self):
        r=inspect(["甲戌","丙寅","甲戌","壬申"])
        self.assertEqual(counts(r),[1,0,1,0])
        self.assertEqual(r["得地"]["根载体"][0]["日干在该支长生"],"临官")
        self.assertEqual(r["综合旺衰"],"欠定")

    def test_different_polarity_and_stage(self):
        # Synthetic input; not a personal or historical birth record.
        r=inspect(["丁亥","乙巳","辛亥","辛卯"])
        # 巳中庚 is same-element but opposite polarity, clashed by both 亥.
        self.assertEqual(counts(r),[1,0,0,0])
        root=r["得地"]["根载体"][0]
        self.assertEqual(len(root["冲对象"]),2)
        self.assertFalse(root["同干"])
        self.assertEqual(root["日干在该支长生"],"死")
        self.assertEqual(root["根干在该支长生"],"长生")
        self.assertEqual(root["依托效力"],"欠定")

    def test_month_stage_not_deterministic(self):
        a=inspect(["戊子","丁巳","甲辰","丙寅"])
        b=inspect(["庚子","戊寅","戊子","丁巳"])
        self.assertEqual(a["得时"]["日干月支长生"],"病")
        self.assertEqual(b["得时"]["日干月支长生"],"长生")
        self.assertEqual(a["综合旺衰"],"欠定")
        self.assertEqual(b["综合旺衰"],"欠定")

if __name__=="__main__":
    unittest.main()
