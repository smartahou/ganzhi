# -*- coding: utf-8 -*-
"""R32: 六亲层（六亲总篇）规则层与映射表 audit checks."""
import json
import unittest


class TestR32(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import liuqin_rules as lr
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(lr.RULES), 32)
        for rid, meta in lr.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_73(self):
        from yuanhai.tools import r32_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/liuqin_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 73)
        self.assertEqual(len(d["逐条"]), 73)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 73)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars, gender="M"):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars, gender)

    def test_rules_batch(self):
        from yuanhai.engine import liuqin_rules as lr
        # R-SS-70 六亲作合（含日干比肩作合）
        self.assertEqual(lr.rule_liuqin_zuohe(self._c(["丁丑", "壬子", "壬申", "辛丑"]))["verdict"],
                         "六亲作合（不正候选）")
        # R-SS-71 五行空亡（上吉/主凶/并见）
        self.assertEqual(lr.rule_wuxing_kongwang(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"], "空亡上吉（原文）")
        self.assertEqual(lr.rule_wuxing_kongwang(self._c(["丁卯", "壬子", "乙巳", "丙子"]))["verdict"], "空亡主凶（原文）")
        self.assertEqual(lr.rule_wuxing_kongwang(self._c(["癸卯", "丁巳", "壬寅", "甲辰"]))["verdict"], "空亡吉凶并见（原文）")
        # R-SS-72 剋父 / 有救
        self.assertEqual(lr.rule_ke_fu(self._c(["丙午", "甲午", "癸亥", "乙卯"]))["verdict"], "剋父（原文凶候选）")
        self.assertEqual(lr.rule_ke_fu(self._c(["丁亥", "辛亥", "丙申", "庚寅"]))["verdict"], "有救（原文：得庚申字救）")
        # R-SS-73..75 父衰 / 父临杀地 / 父居衰败墓绝
        self.assertEqual(lr.rule_fu_shuai(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"], "父衰有疾少靠（原文候选）")
        self.assertEqual(lr.rule_fu_lin_shadi(self._c(["丁未", "癸卯", "癸亥", "癸亥"]))["verdict"], "父死他乡（原文凶候选）")
        self.assertEqual(lr.rule_fu_shuai_jue(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"], "父平常不得父力（原文候选）")
        # R-SS-76..78 财剋母 / 印临长生 / 母临阳刃绝墓
        self.assertEqual(lr.rule_cai_ke_mu(self._c(["丁酉", "丙午", "壬寅", "甲辰"]))["verdict"], "剋母·母嫁二夫（原文类比候选）")
        self.assertEqual(lr.rule_cai_ke_mu(self._c(["丁丑", "壬子", "壬申", "辛丑"]))["verdict"], "剋母（原文候选）")
        self.assertEqual(lr.rule_yin_changsheng(self._c(["丁丑", "壬寅", "己巳", "丙寅"]))["verdict"], "母慈淑寿长（原文候选）")
        self.assertEqual(lr.rule_mu_lin_rensha(self._c(["丁丑", "壬子", "壬申", "辛丑"]))["verdict"], "母不贤或有疾（原文候选）")
        # R-SS-79..80 剋兄伤弟 / 比劫多争财
        self.assertEqual(lr.rule_gansha_ke_xiong(self._c(["丁丑", "壬子", "壬申", "辛丑"]))["verdict"], "剋兄伤弟（原文候选）")
        self.assertEqual(lr.rule_bijie_duo_zhengcai(self._c(["丁未", "丁未", "己亥", "丁卯"]))["verdict"],
                         "兄弟姊妹夺财不和（原文候选）")
        # R-SS-81..89 妻妾（男命；女命不适用）
        c81 = self._c(["乙卯", "乙酉", "甲辰", "丙寅"])
        self.assertEqual(lr.rule_bijie_ju_shangqi(c81, "M")["verdict"], "比劫成局伤妻（原文候选）")
        self.assertEqual(lr.rule_bijie_ju_shangqi(c81, "F")["status"], "not_applicable")
        self.assertEqual(lr.rule_cai_shuai_mu_jue(self._c(["丁丑", "壬寅", "己巳", "丙寅"]))["verdict"],
                         "妻有疾不贤/年高再嫁（原文候选）")
        self.assertEqual(lr.rule_riyue_zuo_caiguan(self._c(["丁丑", "壬寅", "己巳", "丙寅"]))["verdict"],
                         "妻多内助得妻财（原文候选）")
        self.assertEqual(lr.rule_piancai_dewei(self._c(["丁亥", "辛亥", "丙申", "庚寅"]))["verdict"], "妾胜于妻（原文候选）")
        self.assertEqual(lr.rule_caiwang_qiburonqie(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"], "妻不容妾（原文候选）")
        self.assertEqual(lr.rule_guansha_chongjian_qizhao(self._c(["丁丑", "壬子", "壬申", "辛丑"]))["verdict"],
                         "妻招干蛊可畏（原文候选）")
        self.assertEqual(lr.rule_caiguan_bingmei_paqi(self._c(["丁丑", "壬子", "壬申", "辛丑"]))["verdict"], "为人怕妻（原文候选）")
        self.assertEqual(lr.rule_caiguan_bingmei_paqi(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"],
                         "怕妻·见杀尤忌（原文候选）")
        self.assertEqual(lr.rule_caiduo_shenruo_qisheng(self._c(["丁亥", "辛亥", "丙申", "庚寅"]))["verdict"], "妻反胜夫（原文候选）")
        self.assertEqual(lr.rule_cai_youqi_deqili(self._c(["丁酉", "丙午", "壬寅", "甲辰"]))["verdict"],
                         "妻妾和顺得妻力（原文候选）")
        # R-SS-90 阳日阳时四态
        self.assertEqual(lr.rule_yangri_yangshi(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"], "男重见（原文）")
        self.assertEqual(lr.rule_yangri_yangshi(self._c(["丁丑", "壬子", "壬申", "辛丑"]))["verdict"], "先男后女（原文）")
        self.assertEqual(lr.rule_yangri_yangshi(self._c(["丁未", "丁未", "己亥", "丁卯"]))["verdict"], "女重见（原文）")
        self.assertEqual(lr.rule_yangri_yangshi(self._c(["丁丑", "壬寅", "己巳", "丙寅"]))["verdict"], "先女后男（原文）")
        # R-SS-91..92 伤官见官子孙凶顽 / 时上伤官及空亡
        self.assertEqual(lr.rule_shangguan_jianguan_zisun(self._c(["丙子", "丁酉", "庚午", "丙子"]))["verdict"],
                         "子孙凶顽（原文候选）")
        self.assertEqual(lr.rule_shishang_shangguan_kongwang(self._c(["丁卯", "壬子", "乙巳", "丙子"]))["verdict"],
                         "难为子息（原文候选）")
        # R-SS-93 女命印梟夺子
        self.assertEqual(lr.rule_nv_yin_xiao_duozi(self._c(["丁卯", "壬子", "乙巳", "丙子"], "F"), "F")["verdict"],
                         "难得子（原文候选）")
        self.assertEqual(lr.rule_nv_yin_xiao_duozi(self._c(["丁卯", "壬子", "乙巳", "丙子"], "M"), "M")["status"],
                         "not_applicable")
        # R-SS-94 男命官杀得地 / 太过 / 死绝减半
        self.assertEqual(lr.rule_nan_guansha_dezi(self._c(["丙子", "丁酉", "庚午", "丙子"]))["verdict"],
                         "太过有子而多剋夭（原文候选）")
        self.assertEqual(lr.rule_nan_guansha_dezi(self._c(["丁丑", "壬寅", "己巳", "丙寅"]))["verdict"],
                         "官杀得地有子（原文候选）")
        self.assertEqual(lr.rule_nan_guansha_dezi(self._c(["丁未", "丁未", "己亥", "丁卯"]))["verdict"], "死绝减半（原文候选）")
        # R-SS-95 子息数：甲子日甲子时「庚死于子」→ 0 子
        r95 = lr.rule_zisun_shu(self._c(["甲子", "丙寅", "甲子", "甲子"]))
        self.assertEqual(r95["verdict"], "子息数（原文推法）")
        self.assertIn("原文数0（至老没儿郎）", r95["detail"])
        # R-SS-96..97 子息岁运
        self.assertEqual(lr.rule_wu_zixing_luck(self._c(["丁卯", "壬子", "乙巳", "丙子"]), dayun="庚午")["verdict"],
                         "运行官杀旺乡主有子（原文候选）")
        self.assertEqual(lr.rule_zixing_shangshi_luck(self._c(["丁丑", "壬子", "壬申", "辛丑"]), dayun="甲子")["verdict"],
                         "伤损其子（原文候选）")
        # R-SS-98..99 一杀一子 / 身杀两停多子
        self.assertEqual(lr.rule_yisha_yizi(self._c(["丁丑", "壬子", "壬申", "辛丑"]))["verdict"], "子数（原文推法）")
        self.assertEqual(lr.rule_shensha_liangting_duozi(self._c(["丁丑", "壬子", "壬申", "辛丑"]))["verdict"], "多子（原文候选）")
        # R-SS-100..101 小儿财多 / 身旺印生
        self.assertEqual(lr.rule_xiaoer_caiduo_shuchu(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"],
                         "庶出螟蛉·剋父母（原文候选）")
        self.assertEqual(lr.rule_xiaoer_caiduo_shuchu(self._c(["丁丑", "壬子", "壬申", "辛丑"]), dayun="丙寅")["verdict"],
                         "幼年行财运亦然（原文候选）")
        self.assertEqual(lr.rule_xiaoer_shenwang_yinsheng(self._c(["丙午", "癸巳", "甲子", "丙寅"]))["verdict"],
                         "易生灾少（原文候选）")
        self.assertEqual(lr.rule_xiaoer_shenwang_yinsheng(self._c(["丁亥", "辛亥", "丙申", "庚寅"]))["verdict"],
                         "身弱难养（原文候选）")
        self.assertEqual(lr.rule_xiaoer_shenwang_yinsheng(self._c(["丁丑", "壬子", "壬申", "辛丑"]))["verdict"],
                         "身旺亦多灾（原文候选）")
        # 评估条数：32 条（男/女口径）
        self.assertEqual(len(lr.evaluate_all(self._c(["丁丑", "壬子", "壬申", "辛丑"]), gender="M")), 32)
        self.assertEqual(len(lr.evaluate_all(self._c(["丁丑", "壬子", "壬申", "辛丑"]), gender="F")), 32)


if __name__ == "__main__":
    unittest.main()
