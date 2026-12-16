# -*- coding: utf-8 -*-
"""R8c: text regressions, not a blind holdout. Pure tests run without calendar."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from engine import congrong, paipan, rules


class TestR8cIntegration(unittest.TestCase):
    def result(self, gzs, name):
        chart = paipan.build_chart_from_pillars(gzs)
        result = congrong.cong_ge(chart)
        self.assertTrue(any(z["格"] == name for z in result["专旺候选"]))
        return chart, result

    def test_runge_classical(self):
        _, r = self.result(["庚子", "庚辰", "壬申", "辛亥"], "润下格")
        self.assertIn({"格": "润下格", "项": "原局土", "判": "支本气", "evidence": "YH-P-092"}, r["专旺观察项"])
        self.assertFalse(r["专旺破格项"])

    def test_congge_classical(self):
        _, r = self.result(["辛酉", "戊戌", "庚申", "辛巳"], "从革格")
        self.assertTrue(any(x["项"] == "原局火" and x["判"] == "支本气" for x in r["专旺观察项"]))
        self.assertFalse(r["专旺破格项"])

    def test_quzhi_hidden_vs_exposed(self):
        _, r = self.result(["甲寅", "丁卯", "甲辰", "乙亥"], "曲直格")
        self.assertTrue(any(x["项"] == "原局金" and x["判"] == "未见" for x in r["专旺观察项"]))
        self.assertFalse(any(x["项"] == "藏金适用范围" for x in r["专旺待辨项"]))
        self.assertFalse(r["专旺破格项"])
        _, r = self.result(["甲寅", "丁卯", "甲辰", "己巳"], "曲直格")
        self.assertTrue(any(x["项"] == "藏金适用范围" for x in r["专旺待辨项"]))
        self.assertFalse(r["专旺破格项"])
        chart, r = self.result(["庚寅", "己卯", "甲辰", "乙亥"], "曲直格")
        self.assertEqual(r["专旺破格项"][0]["项"], "庚辛明透")
        trace = rules.rule_cong_ge(chart)
        self.assertTrue(any(c["desc"].startswith("专旺条件不满足：曲直格") for c in trace["checks"]))

    def test_yanshang_clash_separated(self):
        _, r = self.result(["丙寅", "甲午", "丙戌", "戊子"], "炎上格")
        self.assertFalse(r["专旺候选"][0]["成局"])
        self.assertFalse(r["专旺破格项"])
        self.assertTrue(any(x["项"] == "局内受冲" for x in r["专旺待辨项"]))
