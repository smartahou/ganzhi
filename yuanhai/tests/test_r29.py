# -*- coding: utf-8 -*-
"""R29: 十神论层规则层与映射表 audit checks."""
import json
import unittest


class TestR29(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import shishen_rules as sr
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        for rid, meta in sr.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_136(self):
        from yuanhai.tools import r29_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/shishen_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 136)
        self.assertEqual(len(d["逐条"]), 136)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 136)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars)

    def test_rules_batch(self):
        from yuanhai.engine import shishen_rules as sr
        self.assertEqual(sr.rule_ganzhi_tong_keqi(self._c(["甲子", "丙寅", "甲寅", "丙寅"]), "M")["status"], "triggered")
        self.assertEqual(sr.rule_ganzhi_tong_keqi(self._c(["甲子", "丙寅", "甲寅", "丙寅"]), "F")["status"], "not_applicable")
        self.assertEqual(sr.rule_xinmao_wuyin_bupa_sha(self._c(["丁丑", "丁酉", "辛卯", "甲午"]))["status"], "triggered")
        self.assertEqual(sr.rule_daoshi_duoshi(self._c(["壬申", "丙午", "甲子", "丙寅"]))["status"], "triggered")
        self.assertEqual(sr.rule_seven_day_sha(self._c(["甲申", "丙寅", "甲申", "丙寅"]))["verdict"], "性情（非吉凶）")
        self.assertEqual(sr.rule_beilu_zhuma(self._c(["甲寅", "丙寅", "甲辰", "戊辰"]))["verdict"], "凶候选")
        self.assertEqual(sr.rule_yang_jiecai_baiyang(self._c(["乙丑", "丙戌", "甲子", "丙寅"]))["status"], "triggered")
        c = self._c(["乙丑", "乙亥", "甲子", "丙寅"])
        self.assertEqual(sr.rule_jiecai_duo_shangguan_duo(c, "M")["status"], "triggered")
        self.assertEqual(sr.rule_jiecai_duo_shangguan_duo(c, "F")["status"], "not_triggered")
        self.assertEqual(sr.rule_zhangguan_xi_yin_shenwang(self._c(["丁丑", "己酉", "甲子", "丙寅"]))["status"], "triggered")
        c2 = self._c(["甲子", "庚午", "甲寅", "丙寅"])
        self.assertEqual(sr.rule_shangguan_shangjin(c2, dayun=None)["status"], "indeterminate")
        self.assertEqual(sr.rule_shangguan_shangjin(c2, dayun="辛未")["status"], "triggered")
        self.assertEqual(sr.rule_yin_sijue_luck(self._c(["甲子", "丙寅", "甲寅", "丙寅"]), dayun="丁巳")["status"], "triggered")
        self.assertEqual(sr.rule_yin_duogen_shenwang_pin(self._c(["癸亥", "癸亥", "甲寅", "甲子"]))["status"], "triggered")


if __name__ == "__main__":
    unittest.main()
