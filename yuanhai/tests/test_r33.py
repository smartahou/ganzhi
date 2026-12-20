# -*- coding: utf-8 -*-
"""R33: 赋歌层·科甲歌规则层与映射表 audit checks."""
import json
import unittest


class TestR33(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import kejia_rules as kr
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(kr.RULES), 11)
        for rid, meta in kr.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_113(self):
        from yuanhai.tools import r33_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/kejia_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 113)
        self.assertEqual(len(d["逐条"]), 113)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 113)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars, gender="M"):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars, gender)

    def test_rules_batch(self):
        from yuanhai.engine import kejia_rules as kr
        # R-SS-102 木生春令逢伤食
        self.assertEqual(kr.rule_mu_chun_shangshi(self._c(["甲戌", "丙寅", "甲戌", "壬申"]))["verdict"],
                         "文场义理深（科名候选）")
        # R-SS-103 财印两轻官杀足
        self.assertEqual(kr.rule_caiyin_liangqing_guansha_zu(self._c(["丙子", "丁酉", "庚午", "丙子"]))["verdict"],
                         "甲第连科（科名候选）")
        # R-SS-104 金水秋气
        self.assertEqual(kr.rule_jinshui_qiuqi(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"],
                         "亲黄榜（科名候选）")
        # R-SS-105 杀重身轻逢印
        self.assertEqual(kr.rule_shazhong_shenqing_fengyin(self._c(["丁亥", "辛亥", "丙申", "庚寅"]))["verdict"],
                         "印綬作魁星（科名候选）")
        # R-SS-106 月支年同
        self.assertEqual(kr.rule_yue_nian_zhi_tong(self._c(["丁亥", "辛亥", "丙申", "庚寅"]))["verdict"],
                         "破刑祖基（原文候选）")
        # R-SS-107 壬癸生申酉：土旺则贵 / 水旺则贫
        self.assertEqual(kr.rule_renkui_sheng_shenyou(self._c(["丁巳", "戊申", "壬子", "戊申"]))["verdict"],
                         "土旺则贵（科名候选）")
        self.assertEqual(kr.rule_renkui_sheng_shenyou(self._c(["壬申", "戊申", "壬子", "庚子"]))["verdict"],
                         "水旺则贫（原文候选）")
        # R-SS-108 丙丁无根水乡忌救（岁运）
        c108 = self._c(["丁亥", "辛亥", "丙申", "庚寅"])
        self.assertEqual(kr.rule_bingding_wugen_shuixiang(c108, dayun="甲子")["verdict"], "凶候选（阳火无根，水乡必忌）")
        self.assertEqual(kr.rule_bingding_wugen_shuixiang(c108)["status"], "indeterminate")
        # R-SS-109 女命伤官带财印
        self.assertEqual(kr.rule_nv_shangguan_dai_caiyin(self._c(["乙亥", "己丑", "丁亥", "庚戌"], "F"), "F")["verdict"],
                         "返成富贵（原文候选）")
        self.assertEqual(kr.rule_nv_shangguan_dai_caiyin(c108, "M")["status"], "not_applicable")
        # R-SS-110 金多无火 / 木重无金
        self.assertEqual(kr.rule_jinduo_wuhuo_muzhong_wujin(self._c(["乙酉", "乙酉", "乙酉", "甲申"]))["verdict"],
                         "功名蹭蹬（原文候选）")
        self.assertEqual(kr.rule_jinduo_wuhuo_muzhong_wujin(self._c(["丙午", "甲午", "癸亥", "乙卯"]))["verdict"],
                         "岁月蹉跎（原文候选）")
        # R-SS-111 三合局全 / R-SS-112 食神生旺
        self.assertEqual(kr.rule_sanhe_juquan(self._c(["丁未", "丁未", "己亥", "丁卯"]))["verdict"], "功名富贵（科名候选）")
        self.assertEqual(kr.rule_shishen_shengwang_shengcaiguan(self._c(["丁未", "癸卯", "癸亥", "癸亥"]))["verdict"],
                         "胜似财官（科名候选）")
        # 评估条数：11 条
        self.assertEqual(len(kr.evaluate_all(c108, gender="M")), 11)


if __name__ == "__main__":
    unittest.main()
