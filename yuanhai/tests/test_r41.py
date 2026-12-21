# -*- coding: utf-8 -*-
"""R41: 论说层·人鑑论规则层与映射表 audit checks."""
import json
import unittest


class TestR41(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import renjian_rules as rj
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(rj.RULES), 14)
        for rid, meta in rj.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_58(self):
        from yuanhai.tools import r41_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/renjian_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 58)
        self.assertEqual(len(d["逐条"]), 58)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 58)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars)

    def test_rules_batch(self):
        from yuanhai.engine import renjian_rules as rj
        cA = self._c(["丁亥", "辛亥", "丙申", "庚寅"])
        self.assertEqual(rj.rule_chongdie_guisheng(cA)["verdict"], "乐道有山林之兴（原文候选）")
        self.assertEqual(rj.rule_sha_ju_taisui(cA)["verdict"], "居安不可虑危（原文候选）")
        self.assertEqual(rj.rule_wuxing_chunci_bazi_zazhan(self._c(["壬子", "壬子", "壬子", "壬寅"]))["verdict"],
                         "五行醇而不疵（原文候选）")
        cC = self._c(["丁丑", "壬子", "壬申", "辛丑"])
        self.assertEqual(rj.rule_wuxing_chunci_bazi_zazhan(cC)["verdict"], "八字杂而又战（原文候选，凶象）")
        self.assertEqual(rj.rule_fudie_shengshen(cC)["verdict"], "可比老彭之寿（原文候选）")
        self.assertEqual(rj.rule_gengxin_zai_renkui_jiaoyi_xing_bingding(cC)["verdict"], "遇而不遇（原文候选）")
        self.assertEqual(rj.rule_suiyue_jieduo(cC)["verdict"], "百岁孤寒（原文凶候选）")
        self.assertEqual(rj.rule_shayin_zhongwang(self._c(["丁巳", "戊申", "壬子", "戊申"]))["verdict"],
                         "早入科名（原文候选）")
        self.assertEqual(rj.rule_xiongduo_fengdi(self._c(["丁未", "癸卯", "癸亥", "癸亥"]))["verdict"],
                         "范子之贫（原文凶候选）")
        self.assertEqual(rj.rule_siwei_kejue(self._c(["乙酉", "乙酉", "乙酉", "甲申"]))["verdict"],
                         "嗣位剋绝（原文凶候选）")
        cG = self._c(["丁丑", "壬寅", "己巳", "丙寅"])
        self.assertEqual(rj.rule_qigong_youke(cG)["verdict"], "妻位犯伤（原文凶候选）")
        self.assertEqual(rj.rule_shengshi_xingchong(cG)["verdict"], "一生屡乏（原文凶候选）")
        self.assertEqual(rj.rule_qigong_youke_guiwei_fengshang(cG)["verdict"], "少年无早娶（原文候选）")
        self.assertEqual(rj.rule_shizhi_piancai(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"],
                         "家富又添好业（原文候选）")
        self.assertEqual(rj.rule_ren_ru_xuxiang(self._c(["丙寅", "戊戌", "壬戌", "辛丑"]))["verdict"],
                         "凶（原文凶候选，岁运未联判）")
        self.assertEqual(rj.rule_gengxin_zai_renkui_jiaoyi_xing_bingding(
            self._c(["丁酉", "丙午", "壬寅", "甲辰"]))["verdict"], "忧而不忧（原文候选）")
        self.assertEqual(rj.rule_qigong_youke_guiwei_fengshang(
            self._c(["丙子", "丁酉", "庚午", "丙子"]))["verdict"], "少年无早娶；末岁损子（原文候选）")
        self.assertEqual(rj.rule_qigong_youke_guiwei_fengshang(
            self._c(["丁卯", "壬子", "乙巳", "丙子"]))["verdict"], "末岁损子（原文候选）")
        self.assertEqual(len(rj.evaluate_all(cA, gender="M")), 14)
        self.assertEqual(len(rj.evaluate_all(cG, gender="F")), 14)


if __name__ == "__main__":
    unittest.main()
