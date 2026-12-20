# -*- coding: utf-8 -*-
"""R30: 格论层规则层与映射表 audit checks."""
import json
import unittest


class TestR30(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import geju_rules as gr
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        for rid, meta in gr.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_61(self):
        from yuanhai.tools import r30_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/geju_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 61)
        self.assertEqual(len(d["逐条"]), 61)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 61)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars)

    def test_rules_batch(self):
        from yuanhai.engine import geju_rules as gr
        # R-SS-32 建禄财官透
        self.assertEqual(gr.rule_jianlu_xi_caiguan(self._c(["戊辰", "甲寅", "甲子", "丙寅"]))["verdict"], "吉候选")
        # R-SS-33 从杀（无根无印无比劫，官杀载体3柱）
        self.assertEqual(gr.rule_qiming_congsha(self._c(["戊申", "庚申", "甲戌", "庚午"]))["verdict"], "从杀格（候选）")
        # R-SS-34 癸水无根火乡有贵 / 壬水无根火乡即畏
        self.assertEqual(gr.rule_renshui_wugen_huo_luck(self._c(["庚午", "戊寅", "癸酉", "甲寅"]), dayun="丙午")["verdict"], "吉候选")
        # R-SS-35 丙火无根子申全见无制无生
        self.assertEqual(gr.rule_binghuo_wugen_zishen(self._c(["丙申", "丙申", "丙子", "丙申"]))["verdict"], "凶候选")
        # R-SS-36 甲申日三重见子
        self.assertEqual(gr.rule_jia_shen_sanchong_zi(self._c(["甲子", "丙子", "甲申", "甲子"]))["verdict"], "凶候选")
        # R-SS-37 戊寅杀旺露火成名
        self.assertEqual(gr.rule_wuyin_sha_huo_shui(self._c(["甲子", "丙寅", "戊寅", "丙辰"]))["verdict"], "吉候选")
        # R-SS-38 庚午支火炎炎见土取贵 / 见水为嫌
        self.assertEqual(gr.rule_gengwu_zhihuo(self._c(["庚午", "辛巳", "庚午", "丙戌"]))["verdict"], "吉候选")
        self.assertEqual(gr.rule_gengwu_zhihuo(self._c(["庚午", "辛巳", "庚午", "丙子"]))["verdict"], "凶候选")
        # R-SS-39 辛金身弱卯提入格
        self.assertEqual(gr.rule_xinjin_mao_ti(self._c(["丁卯", "癸卯", "辛卯", "甲午"]))["verdict"], "入格候选（诗诀）")
        # R-SS-40 癸酉主衰见财成格
        self.assertEqual(gr.rule_guiyou_chengg(self._c(["丁巳", "丙午", "癸酉", "丁巳"]))["verdict"], "成格候选（诗诀）")
        # R-SS-41 己入亥月怕阴木
        self.assertEqual(gr.rule_ji_hai_yinmu(self._c(["乙亥", "丁亥", "己卯", "乙丑"]))["verdict"], "凶候选")
        # R-SS-42 己日逢杀印旺财伏
        self.assertEqual(gr.rule_ji_sha_yinwang_caifu(self._c(["乙卯", "丙戌", "己巳", "丙寅"]))["verdict"], "吉候选")
        # R-SS-43 壬寅日阳土透露不混官星
        self.assertEqual(gr.rule_renyin_renxu_yangtu(self._c(["戊申", "庚申", "壬寅", "戊申"]))["verdict"], "吉候选")
        # R-SS-44 印财并见无比肩，行财运
        self.assertEqual(gr.rule_yinjiancai_luck(self._c(["庚子", "戊子", "甲子", "丙寅"]), dayun="戊子")["verdict"], "凶候选")
        # R-SS-45 五行死地诗诀
        self.assertEqual(gr.rule_wuxing_sidi(self._c(["庚午", "辛巳", "乙酉", "壬午"]))["verdict"], "死地提示（诗诀）")


if __name__ == "__main__":
    unittest.main()
