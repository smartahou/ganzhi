# -*- coding: utf-8 -*-
import unittest
from yuanhai.engine import temporal_layers as t, tuiyan


class TestTemporalLayers(unittest.TestCase):
    def test_direct_rows(self):
        r=t.audit_table()
        self.assertEqual(r["直接核对格数"],72)
        self.assertEqual(r["一致"],72)
        self.assertEqual(r["未直接核对干"],list("丙丁戊己"))

    def test_same_element_different_stages(self):
        a,b=t.inspect("甲","午"),t.inspect("乙","午")
        self.assertEqual(a["四时"],b["四时"])
        self.assertEqual(a["十二长生"]["位"],"死")
        self.assertEqual(b["十二长生"]["位"],"长生")
        self.assertEqual(a["实际旺衰"],"欠定")
        self.assertEqual(b["实际旺衰"],"欠定")

    def test_four_storage_months_not_earth_every_day(self):
        for branch,expected in zip("辰未戌丑",["木","火","金","水"]):
            r=t.inspect("戊",branch)
            self.assertEqual(r["四时"]["粗分候选"],[expected,"土"])
            self.assertTrue(r["四时"]["季末土旺另列"])
        self.assertEqual(t.inspect("甲","卯")["四时"]["粗分候选"],["木"])
        self.assertEqual(4*(72+18),360)

    def test_command_not_season(self):
        c={"birth_jd":2450001,"prev_jie":{"name":"立春","jd":2450000},
           "next_jie":{"name":"惊蛰","jd":2450030}}
        r=t.inspect("甲","寅",c)
        self.assertEqual(r["四时"]["粗分候选"],["木"])
        self.assertEqual(r["十二长生"]["位"],"临官")
        self.assertEqual(r["分日司令"][1]["候选干"],"戊")
        self.assertEqual(r["分日司令"][1]["候选对日主"],"被克")
        self.assertEqual(r["实际得令"],"欠定")

    def test_integration(self):
        r=tuiyan.build_chain(["甲申","丙寅","甲午","甲子"])
        s=next(s for s in r["chain"] if s["step"]=="月令提纲")
        self.assertEqual(s["finding"]["时间层次"]["实际得令"],"欠定")
        self.assertIn("月支五行",s["finding"]["月令关系"])
        self.assertNotIn("得令（同我",s["finding"]["月令关系"])
