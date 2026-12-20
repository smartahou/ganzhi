# -*- coding: utf-8 -*-
"""R37: 赋歌层·妖祥赋 / 络绎赋规则层与映射表 audit checks."""
import json
import unittest


class TestR37(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import yaoxiang_rules as yr
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(yr.RULES), 30)
        for rid, meta in yr.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_96(self):
        from yuanhai.tools import r37_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/yaoxiang_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 96)
        self.assertEqual(len(d["逐条"]), 96)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 96)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars)

    def test_rules_batch(self):
        from yuanhai.engine import yaoxiang_rules as yr
        cA = self._c(["丁丑", "壬子", "壬申", "辛丑"])
        self.assertEqual(yr.rule_sisheng_zhi(cA)["verdict"], "财官印綬长生（原文候选）")
        self.assertEqual(yr.rule_siku(cA)["verdict"], "禄马印星奇库（原文候选，非吉凶）")
        self.assertEqual(yr.rule_wuxing_dangling(cA)["verdict"], "得时（原文候选）")
        self.assertEqual(yr.rule_yin_lin_ziwei(cA)["verdict"], "受子之荣（原文候选）")
        self.assertEqual(yr.rule_tuke_shui_huoduan_jin(cA)["verdict"], "腹脏之疾（原文候选）")
        self.assertEqual(yr.rule_caiguan_yin_quan(cA)["verdict"], "富贵双全（原文候选）")
        self.assertEqual(yr.rule_yangshui_fengchen(self._c(["戊寅", "庚申", "壬辰", "甲辰"]))["verdict"],
                         "灾临难避（原文凶候选）")
        self.assertEqual(yr.rule_jiajian_jishi(self._c(["丙戌", "戊戌", "甲午", "己巳"]))["verdict"],
                         "财喜财乡（原文候选，岁运未联判）")
        self.assertEqual(yr.rule_dingri_xinnian(self._c(["辛丑", "丁酉", "丁巳", "丁未"]))["verdict"],
                         "岁财（原文候选，岁运未联判）")
        self.assertEqual(yr.rule_yi_feng_shen_jixing(self._c(["己巳", "癸酉", "乙丑", "甲申"]))["verdict"],
                         "忌见刑冲（原文凶候选）")
        self.assertEqual(yr.rule_guan_cang_sha_jian_youzhi(self._c(["丙寅", "戊戌", "壬戌", "辛丑"]))["verdict"],
                         "辉煌（原文候选）")
        cG = self._c(["丙子", "甲午", "辛亥", "辛卯"])
        self.assertEqual(yr.rule_guan_jian_sha_cang_shenruo(cG)["verdict"], "后终见波渣（原文凶候选）")
        self.assertEqual(yr.rule_dusha_chongpo(cG)["verdict"], "废閒人（原文凶候选）")
        self.assertEqual(yr.rule_housha_keynian(self._c(["乙酉", "辛巳", "乙卯", "辛巳"]))["verdict"],
                         "父母早丧（原文凶候选）")
        self.assertEqual(yr.rule_qiansha_kehou(self._c(["庚子", "戊寅", "壬子", "壬寅"]))["verdict"],
                         "子息必亏（原文凶候选）")
        cJ = self._c(["丁巳", "戊申", "壬子", "戊申"])
        self.assertEqual(yr.rule_sha_lin_ziwei(cJ)["verdict"], "悖逆之儿（原文候选）")
        self.assertEqual(yr.rule_tuke_shui_huoduan_jin(cJ)["verdict"], "腹脏之疾；癆瘵之灾（原文候选）")
        self.assertEqual(yr.rule_lu_ru_qigong(self._c(["乙卯", "癸未", "辛酉", "戊子"]))["verdict"],
                         "食妻之禄（原文候选）")
        cL = self._c(["丁亥", "辛亥", "丙申", "庚寅"])
        self.assertEqual(yr.rule_xiao_ju_ziwei(cL)["verdict"], "破祖之基（原文凶候选）")
        self.assertEqual(yr.rule_guiwang_shenshuai(cL)["verdict"], "鬼旺身衰（原文凶候选）")
        self.assertEqual(yr.rule_caiwang_shenshuai(cL)["verdict"], "因财丧命（原文凶候选）")
        self.assertEqual(yr.rule_zhusha_fengxing(cL)["verdict"], "凶狠辈（原文凶候选）")
        self.assertEqual(yr.rule_caiguan_yuewang(self._c(["丁丑", "壬寅", "己巳", "丙寅"]))["verdict"],
                         "得父貲财（原文候选）")
        self.assertEqual(yr.rule_shishen_anjian(self._c(["丁未", "癸卯", "癸亥", "癸亥"]))["verdict"],
                         "人物丰肥（原文候选）")
        cO = self._c(["丁亥", "戊申", "壬申", "丙午"])
        self.assertEqual(yr.rule_xiaoyin_chongsheng(cO)["verdict"], "祖财漂荡（原文凶候选）")
        self.assertEqual(yr.rule_tuke_shui_huoduan_jin(cO)["verdict"], "癆瘵之灾（原文候选）")
        self.assertEqual(yr.rule_caisha_tougan(cO)["verdict"], "凶穷两逼（原文凶候选）")
        self.assertEqual(yr.rule_yinyang_duogua(cO)["verdict"], "阳盛/阳胜于阴：宜男、男当建府（原文候选）")
        cP = self._c(["丁酉", "丙午", "壬寅", "甲辰"])
        self.assertEqual(yr.rule_xiongsha_henian(cP)["verdict"], "防自刃（原文凶候选）")
        self.assertEqual(yr.rule_youyin_choumao_zhi_dui(cP)["verdict"], "继伤婚（原文候选）")
        self.assertEqual(yr.rule_youyin_choumao_zhi_dui(self._c(["乙丑", "己丑", "癸丑", "乙卯"]))["verdict"],
                         "多性急（原文候选）")
        self.assertEqual(yr.rule_lu_zao_chongpo(self._c(["丁卯", "壬子", "乙巳", "丙子"]))["verdict"],
                         "别土离乡（原文候选）")
        self.assertEqual(yr.rule_yinyang_duogua(self._c(["丙子", "甲午", "壬辰", "甲辰"]))["verdict"],
                         "纯阳：男必孤寒（原文凶候选）")
        self.assertEqual(yr.rule_yinyang_duogua(self._c(["丁未", "丁未", "己亥", "丁卯"]))["verdict"],
                         "纯阴：女当寡困（原文凶候选）")
        self.assertEqual(yr.rule_yinyang_duogua(self._c(["乙亥", "己丑", "丁亥", "庚戌"]))["verdict"],
                         "阴多/阴盛于阳：利女、主女兴家（原文候选）")
        cV = self._c(["丙子", "己亥", "戊辰", "庚申"])
        self.assertEqual(yr.rule_caisheng_guan_caihuai_yin(cV)["verdict"], "贪财卸职（原文候选）")
        self.assertEqual(len(yr.evaluate_all(cA, gender="M")), 30)
        self.assertEqual(len(yr.evaluate_all(cA, gender="F")), 30)


if __name__ == "__main__":
    unittest.main()
