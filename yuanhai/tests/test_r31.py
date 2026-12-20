# -*- coding: utf-8 -*-
"""R31: 专题语义层（女命/小儿/关煞）规则层与映射表 audit checks."""
import json
import unittest


class TestR31(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import nvming_rules as nr
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(nr.RULES), 24)
        for rid, meta in nr.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_139(self):
        from yuanhai.tools import r31_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/nvming_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 139)
        self.assertEqual(len(d["逐条"]), 139)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 139)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars, gender="F"):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars, gender)

    def test_rules_batch(self):
        from yuanhai.engine import nvming_rules as nr
        # R-SS-46/49/50/51/56/62/65/68/69 同盘多规则
        c0 = self._c(["丁丑", "壬子", "壬申", "辛丑"])
        self.assertEqual(nr.rule_xiaoer_qiang_caiguan(c0)["verdict"], "有关无煞（原文候选）")
        self.assertEqual(nr.rule_xiaoer_bu_dai_xingchong(c0)["verdict"], "夜啼急性（原文性情，非吉凶）")
        self.assertEqual(nr.rule_xiaoer_jiashi(c0)["verdict"], "富贵之家（原文家世候选）")
        self.assertEqual(nr.rule_xiaoer_guansha_suishu(c0)["verdict"], "关煞岁数（原文推法）")
        self.assertEqual(nr.rule_nv_shenruo_wenrou(c0, "F")["verdict"], "身强欺夫（原文凶候选）")
        self.assertEqual(nr.rule_nv_heduo(c0, "F")["verdict"], "非妓亦讴歌（原文类比候选）")
        self.assertEqual(nr.rule_nv_jinshui_xiangfeng(c0, "F")["verdict"], "必招美丽容（原文性情，非吉凶）")
        self.assertEqual(nr.rule_nv_dizhi_chongzi(c0, "F")["verdict"], "两度成婚（原文类比候选）")
        self.assertEqual(nr.rule_nv_zimei_touguan(c0, "F")["verdict"], "争夫（原文候选）")
        # R-SS-47 日干弱财官少
        self.assertEqual(nr.rule_xiaoer_ruo_caiguan_shao(self._c(["乙巳", "乙酉", "癸酉", "乙卯"]))["verdict"],
                         "常病可养（原文候选）")
        # R-SS-48 有关有煞 / 三合聚煞难养
        self.assertEqual(nr.rule_xiaoer_ruo_caiguan_duo(self._c(["丁亥", "辛亥", "丙申", "庚寅"]))["verdict"],
                         "有关有煞（原文候选）")
        self.assertEqual(nr.rule_xiaoer_ruo_caiguan_duo(self._c(["丁未", "丁未", "己亥", "丁卯"]))["verdict"],
                         "聚煞难养（原文凶候选）")
        # R-SS-50 其他家世分支
        self.assertEqual(nr.rule_xiaoer_jiashi(self._c(["丁亥", "戊申", "壬申", "丙午"]))["verdict"],
                         "偏生庶出/第三四胎（原文候选）")
        self.assertEqual(nr.rule_xiaoer_jiashi(self._c(["丙午", "甲午", "癸亥", "乙卯"]))["verdict"],
                         "贫贱之家（原文家世候选）")
        self.assertEqual(nr.rule_xiaoer_jiashi(self._c(["丙辰", "甲午", "己未", "丁卯"]))["verdict"],
                         "平常之家（原文家世候选）")
        # R-SS-52 年上伤官
        self.assertEqual(nr.rule_nv_nianshang_shangguan(self._c(["丙午", "癸巳", "甲子", "丙寅"]), "F")["verdict"],
                         "产厄带疾（原文凶候选）")
        # R-SS-53 伤官见杀：贫 / 富
        self.assertEqual(nr.rule_nv_shangguan_jiansha(self._c(["丙子", "丁酉", "庚午", "丙子"]), "F")["verdict"],
                         "贫（原文候选）")
        self.assertEqual(nr.rule_nv_shangguan_jiansha(self._c(["丙子", "甲午", "辛亥", "辛卯"]), "F")["verdict"],
                         "富（原文候选）")
        # R-SS-54 官星被合取：原文三例（甲用辛官丙合、乙用庚官见丁、戊用乙官见辛）
        for p in (["丙寅", "辛卯", "甲子", "甲子"], ["丁丑", "庚戌", "乙亥", "甲申"],
                  ["辛酉", "乙未", "戊辰", "壬子"]):
            self.assertEqual(nr.rule_nv_guanxing_beihe(self._c(p), "F")["verdict"], "官星被合取（招嫁不定候选）")
        # R-SS-55 官杀透干无根
        self.assertEqual(nr.rule_nv_guansha_tougan_wugen(self._c(["辛亥", "庚子", "甲辰", "乙亥"]), "F")["verdict"],
                         "偏房婢妾（原文候选）")
        # R-SS-56 身弱温柔
        self.assertEqual(nr.rule_nv_shenruo_wenrou(self._c(["丁亥", "辛亥", "丙申", "庚寅"]), "F")["verdict"],
                         "性纯粹温柔（原文候选）")
        # R-SS-57 孤鸾煞日
        self.assertEqual(nr.rule_guluan_ri(self._c(["丁巳", "戊申", "壬子", "戊申"]))["verdict"],
                         "孤鸾煞日（原文：主女寡而男孤）")
        # R-SS-58 / R-SS-59 岁运规则
        self.assertEqual(nr.rule_nv_wu_guansha_luck(self._c(["丁卯", "壬子", "乙巳", "丙子"]), dayun="乙丑", gender="F")["verdict"],
                         "夫星得地则孤（原文候选）")
        self.assertEqual(nr.rule_nv_caiguan_ju_you_luck(c0, dayun="甲子", gender="F")["verdict"],
                         "难为夫宫（原文候选）")
        # R-SS-60 夫荣子旺
        self.assertEqual(nr.rule_nv_furong_ziwang(self._c(["丙子", "甲午", "壬辰", "甲辰"]), "F")["verdict"],
                         "富贵荣华（原文候选）")
        # R-SS-61 辰戌三态
        self.assertEqual(nr.rule_nv_chenxu(self._c(["庚辰", "丙戌", "戊戌", "甲寅"]), "F")["verdict"],
                         "辰戌相见（原文类比凶候选）")
        self.assertEqual(nr.rule_nv_chenxu(self._c(["丁酉", "丙午", "壬寅", "甲辰"]), "F")["verdict"],
                         "有辰无戌（原文：命孤晚景寂寞）")
        self.assertEqual(nr.rule_nv_chenxu(self._c(["丙寅", "戊戌", "壬戌", "辛丑"]), "F")["verdict"],
                         "有戌无辰（原文：初年劳碌中年好）")
        # R-SS-63 阳刃带伤官 / R-SS-64 印多损子
        self.assertEqual(nr.rule_nv_yangren_shangguan(self._c(["丙子", "丁酉", "庚午", "丙子"]), "F")["verdict"],
                         "驳杂事多端（原文候选）")
        self.assertEqual(nr.rule_nv_yinduo_sunzi(self._c(["丁丑", "壬寅", "己巳", "丙寅"]), "F")["verdict"],
                         "损子（原文类比候选）")
        # R-SS-66 四支全（四生/四正/四库）
        self.assertEqual(nr.rule_nv_sizhi_quan(self._c(["壬寅", "乙巳", "癸亥", "庚申"]), "F")["verdict"],
                         "孤淫口便便（原文类比）")
        self.assertEqual(nr.rule_nv_sizhi_quan(self._c(["庚子", "壬午", "乙卯", "乙酉"]), "F")["verdict"],
                         "定是随人走（原文类比）")
        self.assertEqual(nr.rule_nv_sizhi_quan(self._c(["辛未", "辛丑", "庚戌", "庚辰"]), "F")["verdict"],
                         "妇道之大忌（原文类比）")
        # R-SS-67 财官藏库逢冲
        self.assertEqual(nr.rule_nv_caiguan_cangku_chong(self._c(["己未", "己巳", "丁未", "辛丑"]), "F")["verdict"],
                         "富（原文候选）")
        # 男命：女命规则不适用，小儿结构规则仍评估
        res_m = nr.evaluate_all(self._c(["丁丑", "壬子", "壬申", "辛丑"], "M"), gender="M")
        self.assertEqual(len(res_m), 24)
        na = {r["rule_id"] for r in res_m if r["status"] == "not_applicable"}
        self.assertIn("R-SS-52", na)
        self.assertNotIn("R-SS-51", na)
        # 关煞岁数：原文五例逐字吻合（甲 4/9、丙 1/6、戊 3/8、庚 2/7、壬 5/10）
        for p, ages in ((["庚午", "戊寅", "甲子", "丙寅"], "关 4、9 岁"),
                        (["壬申", "壬子", "丙寅", "甲午"], "关 1、6 岁"),
                        (["甲子", "丙寅", "戊辰", "甲寅"], "关 3、8 岁"),
                        (["丙寅", "庚寅", "庚午", "丙戌"], "关 2、7 岁"),
                        (["戊申", "壬戌", "壬子", "戊申"], "关 5、10 岁")):
            self.assertIn(ages, nr.rule_xiaoer_guansha_suishu(self._c(p))["detail"])


if __name__ == "__main__":
    unittest.main()
