# -*- coding: utf-8 -*-
"""R40: 赋歌层·珞琭子消息赋规则层与映射表 audit checks."""
import json
import unittest


class TestR40(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import luolu_rules as lr
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(lr.RULES), 11)
        for rid, meta in lr.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_72(self):
        from yuanhai.tools import r40_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/luolu_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 72)
        self.assertEqual(len(d["逐条"]), 72)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 72)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars)

    def test_rules_batch(self):
        from yuanhai.engine import luolu_rules as lr
        self.assertEqual(lr.rule_jinmu_jiaozheng_shuihuo_xiangwei(self._c(["乙卯", "癸未", "辛酉", "戊子"]))["verdict"],
                         "不仁不义（原文候选）")
        cB = self._c(["丙子", "甲午", "辛亥", "辛卯"])
        self.assertEqual(lr.rule_jinmu_jiaozheng_shuihuo_xiangwei(cB)["verdict"], "不仁不义；或是或非（原文候选）")
        cC = self._c(["丁亥", "戊申", "壬申", "丙午"])
        self.assertEqual(lr.rule_jinmu_jiaozheng_shuihuo_xiangwei(cC)["verdict"], "或是或非（原文候选）")
        self.assertEqual(lr.rule_shenke_sha_qingzhong(cC)["verdict"], "身剋杀而尚轻（原文候选）")
        cD = self._c(["丙辰", "甲午", "己未", "丁卯"])
        self.assertEqual(lr.rule_nian_feng_guandai(cD)["verdict"], "尚有餘灾（原文候选）")
        self.assertEqual(lr.rule_shengyue_dailu(cD)["verdict"], "入仕居赫奕之尊（原文候选）")
        cE = self._c(["丁亥", "辛亥", "丙申", "庚寅"])
        self.assertEqual(lr.rule_tianyuan_leiruo_rixia_xinglong(cE)["verdict"], "天元羸弱，宫吉不及以为营（原文候选）")
        self.assertEqual(lr.rule_shenke_sha_qingzhong(cE)["verdict"], "杀剋身而尤重（原文凶候选）")
        cF = self._c(["丁丑", "壬寅", "己巳", "丙寅"])
        self.assertEqual(lr.rule_tianyuan_leiruo_rixia_xinglong(cF)["verdict"], "日下兴隆，月凶不能成其咎（原文候选）")
        self.assertEqual(lr.rule_muqi_sheng_renchang_gengxin_kui_yigua(cF)["verdict"], "义寡（原文候选）")
        self.assertEqual(lr.rule_tianyuan_yiqi(self._c(["壬子", "壬子", "壬子", "壬寅"]))["verdict"],
                         "侯伯之尊荣（原文候选，非吉凶）")
        self.assertEqual(lr.rule_yu_bijian_zhengjing(self._c(["丁未", "丁未", "己亥", "丁卯"]))["verdict"],
                         "争竞（原文候选）")
        self.assertEqual(lr.rule_muren_kunyu_jinxiang(self._c(["丙戌", "丙申", "甲午", "丙寅"]))["verdict"],
                         "困于金乡（原文候选）")
        self.assertEqual(lr.rule_gengxin_lin_jiaoyi(self._c(["乙酉", "辛巳", "乙卯", "辛巳"]))["verdict"],
                         "君子可以求官（原文候选）")
        self.assertEqual(lr.rule_bingyin_dingmao_qiutian_jichi(self._c(["丙寅", "戊戌", "壬戌", "辛丑"]))["verdict"],
                         "宜保持（原文候选）")
        self.assertEqual(lr.rule_bingyin_dingmao_qiutian_jichi(self._c(["丙子", "己亥", "戊辰", "庚申"]))["verdict"],
                         "脱厄（原文候选）")
        self.assertEqual(lr.rule_muqi_sheng_renchang_gengxin_kui_yigua(self._c(["乙巳", "乙酉", "癸酉", "乙卯"]))["verdict"],
                         "仁昌（原文候选）")
        self.assertEqual(lr.rule_muqi_sheng_renchang_gengxin_kui_yigua(self._c(["丙午", "甲午", "癸亥", "乙卯"]))["verdict"],
                         "仁昌；义寡（原文候选）")
        self.assertEqual(len(lr.evaluate_all(cB, gender="M")), 11)
        self.assertEqual(len(lr.evaluate_all(cC, gender="F")), 11)


if __name__ == "__main__":
    unittest.main()
