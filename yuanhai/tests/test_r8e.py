# -*- coding: utf-8 -*-
"""R8e structural controls; not birth-date claims or blind holdout."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import changsheng, geju_life_death, paipan, rules


class TestPrintScopeIntegration(unittest.TestCase):
    def setUp(self):
        self.chart = paipan.build_chart_from_pillars(["壬寅", "戊寅", "甲寅", "丙寅"])

    def scope(self, luck=None, year=None):
        result = geju_life_death.geju_life_death(self.chart, year, luck)
        return result["岁运触发"]["印绶死绝对照"]

    def test_opposite_subjects(self):
        self.assertEqual(changsheng.stage("甲", "午")[0], "死")
        a = self.scope("戊午")
        self.assertTrue(a["日主口径"]["同运"])
        self.assertFalse(a["印干口径"]["同运"])
        b = self.scope("己卯")
        self.assertFalse(b["日主口径"]["同运"])
        self.assertTrue(b["印干口径"]["同运"])

    def test_two_phases(self):
        r = self.scope("戊辰", "丁卯")
        self.assertFalse(r["印干口径"]["同运"])
        self.assertTrue(r["印干口径"]["运年并见"])
        self.assertFalse(self.scope(None, "己卯")["财运线索"])

    def test_trace_includes_subject(self):
        tr = rules.rule_geju_life_death(self.chart, dayun_gz="己卯")
        self.assertTrue(any(x["desc"].startswith("死绝对象对照") and
                            "壬死" in x["result"] for x in tr["checks"]))

    def test_natal_immutable(self):
        a = geju_life_death.geju_life_death(self.chart)
        b = geju_life_death.geju_life_death(self.chart, "丁卯", "戊辰")
        self.assertEqual(a["原局病根"], b["原局病根"])
        self.assertFalse(a["岁运触发"]["印绶死绝对照"]["阶段"])


if __name__ == "__main__":
    unittest.main()
