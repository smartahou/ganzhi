# -*- coding: utf-8 -*-
import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import tuiyan
from engine import heju


class TestTuiyan(unittest.TestCase):
    def test_chain_structure(self):
        r = tuiyan.build_chain(["庚子", "戊寅", "戊子", "丁巳"], gender="M")
        names = [s["step"] for s in r["chain"]]
        # 有序推演链的关键步存在
        for key in ["排盘·十神", "月令提纲", "旺衰·强弱分层", "刑冲会合",
                    "取格候选", "成格·破格", "病药·救应", "用神·去留", "十神·位置"]:
            self.assertIn(key, names)
        # 每步都有依据与确定性
        for s in r["chain"]:
            self.assertTrue(s["basis"], s["step"])
            if s["step"] in ("旺衰·强弱分层", "取格候选"):
                self.assertTrue(s["certainty"].startswith("推导"), s["step"])
            self.assertIn(s["certainty"], ["原文", "原文（司权日数欠定）", "推导（藏干分层，能否为依待考）",
                                            "推导（明本列冲对，遇冲是否失效待考）", "推导（多候选，具体格名归属并列）",
                                            "原文/部分（断语为类比）", "推导（岁运触发条件）", "推导（结构线索，成破待辨）",
                                            "原文原则 / 历法事实 / 进退气假说（司权日数欠定）",
                                            "推导（原文病药原则，路径与优先级待辨）", "原文原则 / 条件裁决（实际取用欠定）"], s["step"])

    def test_female_case(self):
        r = tuiyan.build_chain(["癸酉", "癸亥", "己丑", "乙亥"], gender="F")
        names = [s["step"] for s in r["chain"]]
        self.assertIn("六亲·女命", names)
        lq = [s for s in r["chain"] if s["step"] == "六亲·女命"][0]
        self.assertIn("女命线索", lq["finding"])

    def test_suiyun_adds_step(self):
        r = tuiyan.build_chain(["庚子", "戊寅", "戊子", "丁巳"], gender="M",
                               dayun_ganzhi="己卯", liunian_ganzhi="丙午")
        names = [s["step"] for s in r["chain"]]
        self.assertIn("岁运引动", names)

    def test_narrative_and_certainty(self):
        r = tuiyan.build_chain(["庚子", "戊寅", "戊子", "丁巳"], gender="M")
        self.assertIn("依据", r["narrative"])
        self.assertTrue(r["certainty_summary"])

    def test_qisha_alias_not_zero(self):
        """回归：七杀（规范键『偏官』）不得因别名读取而恒为 0。

        C-YH-020 辛丑 乙未 乙卯 丙子：乙日，辛为七杀两见。R4 修复别名时独漏推演链，
        曾导致 S1 七杀=0、S3 官杀=0、S8『有杀先论杀』恒不触发。
        """
        from engine import shishen_profile, paipan
        chart = paipan.build_chart_from_pillars(["辛丑", "乙未", "乙卯", "丙子"], "M")
        prof = shishen_profile.build_profile(chart)
        qisha_real = prof["counts"].get("偏官", {}).get("total", 0)
        self.assertEqual(qisha_real, 2)

        r = tuiyan.build_chain(["辛丑", "乙未", "乙卯", "丙子"], gender="M")
        s1 = [s for s in r["chain"] if s["step"] == "排盘·十神"][0]
        self.assertEqual(s1["finding"]["十神计数"]["七杀"], qisha_real)
        s3 = [s for s in r["chain"] if s["step"] == "旺衰·强弱分层"][0]
        self.assertEqual(s3["finding"]["受制"]["官杀"], qisha_real)
        s8 = [s for s in r["chain"] if s["step"] == "用神·去留"][0]
        self.assertIn("制杀", s8["finding"]["主导"])


class TestHeju(unittest.TestCase):
    def test_sanhe_full(self):
        # 申子辰全 -> 水局
        from engine import paipan
        chart = paipan.build_chart_from_pillars(["庚子", "甲申", "壬辰", "丙午"], "M")
        hj = heju.heju_profile(chart)
        elems = [s["五行"] for s in hj["三合"]]
        self.assertIn("水", elems)

    def test_sanhe_half_pending(self):
        from engine import paipan
        chart = paipan.build_chart_from_pillars(["庚子", "甲申", "壬辰", "丁未"], "M")
        # 申子辰其实全在；改缺辰之盘
        chart2 = paipan.build_chart_from_pillars(["庚子", "甲申", "壬午", "丁未"], "M")
        hj2 = heju.heju_profile(chart2)
        self.assertTrue(hj2["半合待考"])  # 子申 两字在

    def test_liuchong(self):
        from engine import paipan
        chart = paipan.build_chart_from_pillars(["庚午", "戊子", "戊午", "壬子"], "M")
        hj = heju.heju_profile(chart)
        pairs = [x["冲"] for x in hj["六冲"]]
        self.assertTrue("子午" in pairs or "午子" in pairs)


if __name__ == "__main__":
    unittest.main()
