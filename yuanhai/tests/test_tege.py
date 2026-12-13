# -*- coding: utf-8 -*-
"""命名格局 YH-A-031（喜忌篇 + 内十八格）与岁运引动 YH-A-032 测试。"""
import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import tege, paipan, rules, geju_life_death, tuiyan


def ch(gzs):
    return paipan.build_chart_from_pillars(gzs, gender="M")


def passed_names(res):
    return [c["格"] for c in res["候选"] if c["成立"]]


class TestTege(unittest.TestCase):
    def test_helu(self):
        r = tege.tege_profile(ch(["戊申", "庚申", "戊申", "庚申"]))
        self.assertIn("合禄格", passed_names(r))

    def test_helu_broken(self):
        # 戊日庚申时，但年支卯、年干甲 -> 遇而不遇
        r = tege.tege_profile(ch(["甲午", "丁卯", "戊申", "庚申"]))
        c = [x for x in r["候选"] if x["格"] == "合禄格"][0]
        self.assertFalse(c["成立"])
        self.assertTrue(c["破格"])

    def test_ziyaosi(self):
        r = tege.tege_profile(ch(["甲子", "丙子", "甲子", "甲子"]))
        self.assertIn("子遥巳格", passed_names(r))

    def test_liuyishugui(self):
        r = tege.tege_profile(ch(["辛丑", "庚子", "乙卯", "丙子"]))
        self.assertIn("六乙鼠贵格", passed_names(r))

    def test_renqilongbei(self):
        r = tege.tege_profile(ch(["壬辰", "甲辰", "壬辰", "丙午"]))
        self.assertIn("壬骑龙背格", passed_names(r))

    def test_jinglancha_broken_by_ren(self):
        # 庚日申子辰全，但见壬 -> 忌壬癸
        r = tege.tege_profile(ch(["壬申", "庚子", "庚辰", "甲申"]))
        c = [x for x in r["候选"] if x["格"] == "井栏叉格"][0]
        self.assertFalse(c["成立"])

    def test_guilu_broken_by_guan(self):
        # C-YH-024：甲日寅时归禄，但巳藏庚(杀) -> 见官杀，归禄不成
        r = tege.tege_profile(ch(["戊子", "丁巳", "甲辰", "丙寅"]))
        c = [x for x in r["候选"] if x["格"] == "归禄格"][0]
        self.assertFalse(c["成立"])

    def test_liuyin_chaoyang(self):
        r = tege.tege_profile(ch(["癸酉", "癸亥", "辛丑", "戊子"]))
        self.assertIn("六阴朝阳格", passed_names(r))

    def test_rule_tg01(self):
        t = rules.rule_tege(ch(["壬辰", "甲辰", "壬辰", "丙午"]))
        self.assertEqual(t["rule_id"], "R-TG-01")
        self.assertEqual(t["status"], "triggered")
        self.assertIn("壬骑龙背格", t["conclusion"])

    def test_tuiyan_s5_includes_tege(self):
        r = tuiyan.build_chain(["壬辰", "甲辰", "壬辰", "丙午"], gender="M")
        s5 = [s for s in r["chain"] if s["step"] == "取格候选"][0]
        cands = s5["finding"]["格候选集"]
        self.assertTrue(any(str(x["格候选"]).startswith("特格：") for x in cands))


class TestSuiyunYindong(unittest.TestCase):
    def test_c024_gengshen_yundong(self):
        # C-YH-024 甲日，行庚申运：甲绝于申 -> 岁运死绝；伤官见财忌官引动
        c = ch(["戊子", "丁巳", "甲辰", "丙寅"])
        r = geju_life_death.geju_life_death(c, dayun_gz="庚申")
        self.assertTrue(any(x["支"] == "申" and x["长生"] == "绝" for x in r["岁运触发"]["死绝"]))
        self.assertTrue(r["岁运触发"]["引动病根"])

    def test_no_suiyun_states(self):
        c = ch(["戊子", "丁巳", "甲辰", "丙寅"])
        r = geju_life_death.geju_life_death(c)
        self.assertIn("无岁运", r["岁运触发"]["状态"])

if __name__ == "__main__":
    unittest.main()
