# -*- coding: utf-8 -*-
"""R34: 论说层·杂论口诀规则层与映射表 audit checks."""
import json
import unittest


class TestR34(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import zalun_rules as zr
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(zr.RULES), 17)
        for rid, meta in zr.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_85(self):
        from yuanhai.tools import r34_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/zalun_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 85)
        self.assertEqual(len(d["逐条"]), 85)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 85)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars)

    def test_rules_batch(self):
        from yuanhai.engine import zalun_rules as zr
        c0 = self._c(["丁丑", "壬子", "壬申", "辛丑"])
        self.assertEqual(zr.rule_guan_pa_shang_cai_pa_jie(c0)["verdict"], "官怕伤/财怕劫（原文凶候选）")
        self.assertEqual(zr.rule_yin_jian_cai_yuduo_yuzai(c0)["verdict"], "印綬见财（原文凶候选）")
        self.assertEqual(zr.rule_yin_jian_cai_yuduo_yuzai(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"],
                         "愈多愈灾（原文凶候选）")
        self.assertEqual(zr.rule_shangguan_jiecai_pin(self._c(["丙午", "甲午", "癸亥", "乙卯"]))["verdict"], "贫（原文候选）")
        self.assertEqual(zr.rule_sizhu_shangguan(self._c(["丙午", "癸巳", "甲子", "丙寅"]))["verdict"], "年上伤官（富贵不久）")
        self.assertEqual(zr.rule_sizhu_shangguan(self._c(["丙午", "甲午", "癸亥", "乙卯"]))["verdict"], "月上伤官（父母不完）")
        self.assertEqual(zr.rule_rishi_caiguan(c0)["verdict"], "先贫后富（原文候选）")
        self.assertEqual(zr.rule_guansha_hunza_caiyin(self._c(["丙子", "丁酉", "庚午", "丙子"]))["verdict"],
                         "无财印者凶（原文凶候选）")
        self.assertEqual(zr.rule_guansha_hunza_caiyin(self._c(["丙子", "甲午", "辛亥", "辛卯"]))["verdict"],
                         "有财印者吉（原文候选）")
        self.assertEqual(zr.rule_cai_ru_yueling(self._c(["丁酉", "丙午", "壬寅", "甲辰"]))["verdict"],
                         "勤俭悭吝（原文性情，非吉凶）")
        self.assertEqual(zr.rule_qisha_xiao_zhong(self._c(["丁亥", "辛亥", "丙申", "庚寅"]))["verdict"], "走遍他乡（原文候选）")
        self.assertEqual(zr.rule_chongfan_caiguan(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"], "贵（原文候选）")
        self.assertEqual(zr.rule_ming_sha_hequ(self._c(["己卯", "丁卯", "丙辰", "壬辰"]))["verdict"], "明杀合去（原文吉候选）")
        self.assertEqual(zr.rule_shangguan_yongyin_qucai(self._c(["丁卯", "壬子", "乙巳", "丙子"]))["verdict"],
                         "方可驰名（原文候选）")
        self.assertEqual(zr.rule_rishi_chongxing(self._c(["丁丑", "壬寅", "己巳", "丙寅"]))["verdict"], "时日冲刑（原文凶候选）")
        self.assertEqual(zr.rule_xingduo_chongduo_heduo(c0)["verdict"], "合多（原文）")
        self.assertEqual(zr.rule_xingduo_chongduo_heduo(self._c(["丙子", "丁酉", "庚午", "丙子"]))["verdict"], "冲多（原文）")
        self.assertEqual(zr.rule_xingduo_chongduo_heduo(self._c(["丁丑", "壬寅", "己巳", "丙寅"]))["verdict"], "刑多（原文）")
        self.assertEqual(zr.rule_chenduo_xuduo(self._c(["丙子", "甲午", "壬辰", "甲辰"]))["verdict"], "辰多（原文性情）")
        self.assertEqual(zr.rule_chenduo_xuduo(self._c(["丙寅", "戊戌", "壬戌", "辛丑"]))["verdict"], "戌多（原文性情）")
        self.assertEqual(zr.rule_rishi_kongwang(c0)["verdict"], "难为妻子（原文候选）")
        self.assertEqual(zr.rule_shishuai_xiaowang(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"],
                         "不死也灾（原文凶候选）")
        self.assertEqual(zr.rule_huagi_shiri(self._c(["丙子", "辛卯", "丙子", "辛卯"]))["verdict"], "化气日（富贵盈余候选）")
        self.assertEqual(len(zr.evaluate_all(c0, gender="M")), 17)


if __name__ == "__main__":
    unittest.main()
