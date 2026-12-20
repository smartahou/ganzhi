# -*- coding: utf-8 -*-
"""R38: 赋歌层·玄机赋规则层与映射表 audit checks."""
import json
import unittest


class TestR38(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import xuanji_rules as xr
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(xr.RULES), 30)
        for rid, meta in xr.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_85(self):
        from yuanhai.tools import r38_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/xuanji_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 85)
        self.assertEqual(len(d["逐条"]), 85)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 85)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars)

    def test_rules_batch(self):
        from yuanhai.engine import xuanji_rules as xr
        cA = self._c(["丁丑", "壬子", "壬申", "辛丑"])
        self.assertEqual(xr.rule_guan_yin_cai_shi_wupo(cA)["verdict"], "清高（原文候选）")
        self.assertEqual(xr.rule_shui_ju_haizi(cA)["verdict"], "戊己难侵（原文候选）")
        self.assertEqual(xr.rule_shenwang_caishuai(cA)["verdict"], "财旺乡发福（原文候选，岁运未联判）")
        self.assertEqual(xr.rule_chongfan_guanxing(cA)["verdict"], "只宜制伏（原文候选）")
        self.assertEqual(xr.rule_wangshen_rumu(cA)["verdict"], "入墓有祸（原文凶候选）")
        self.assertEqual(xr.rule_yinwang_guanwang(cA)["verdict"], "声名特达（原文候选）")
        self.assertEqual(xr.rule_shenwang_yixie_shenshuai_xifu(cA)["verdict"], "宜泄宜伤（原文候选）")
        self.assertEqual(xr.rule_guan_yin_weicai(self._c(["丙子", "辛卯", "丙子", "辛卯"]))["verdict"],
                         "助财为祸（原文凶候选）")
        cC = self._c(["丁亥", "辛亥", "丙申", "庚寅"])
        self.assertEqual(xr.rule_caixing_taizhong(cC)["verdict"], "幼失双亲（原文凶候选）")
        self.assertEqual(xr.rule_shenruo_ji_caiguan(cC)["verdict"], "忌见财官（原文凶候选）")
        self.assertEqual(xr.rule_ri_gan_wuqi_yujie(cC)["verdict"], "遇劫为强（原文候选）")
        self.assertEqual(xr.rule_wuxing_shiling_daiyun(cC)["verdict"], "火土木方贵显（原文候选，岁运未联判）")
        self.assertEqual(xr.rule_shenruo_youyin_shawang(cC)["verdict"], "杀旺无伤，忌行财地（原文候选）")
        self.assertEqual(xr.rule_shenshuai_yugui(cC)["verdict"], "一世无权（原文凶候选）")
        self.assertEqual(xr.rule_shenwang_yixie_shenshuai_xifu(cC)["verdict"], "喜扶喜助（原文候选）")
        cD = self._c(["丁亥", "戊申", "壬申", "丙午"])
        self.assertEqual(xr.rule_ri_tong_yueling(cD)["verdict"], "得祖安身（原文候选）")
        self.assertEqual(xr.rule_shuiduo_detu_huoyan_fengbo(cD)["verdict"], "财多蓄；禄位高（原文候选）")
        self.assertEqual(xr.rule_caiwang_yubi(cD)["verdict"], "遇比何妨（原文候选）")
        self.assertEqual(xr.rule_dangling_jianguansha(self._c(["甲申", "丙寅", "乙卯", "辛巳"]))["verdict"],
                         "假为权（原文候选）")
        self.assertEqual(xr.rule_dangling_jianguansha(self._c(["癸未", "己未", "丙戌", "己丑"]))["verdict"],
                         "福厚（原文候选）")
        cG = self._c(["丁丑", "壬寅", "己巳", "丙寅"])
        self.assertEqual(xr.rule_tu_feng_siji_muzhong(cG)["verdict"], "成名（原文候选）")
        self.assertEqual(xr.rule_caiguan_yin_po(cG)["verdict"], "破则无功（原文凶候选）")
        self.assertEqual(xr.rule_wuxing_shiling_daiyun(cG)["verdict"], "西南方有救（原文候选，岁运未联判）")
        self.assertEqual(xr.rule_wanjin_wuhuo_qiangmu_wujin(cG)["verdict"], "清名难著（原文凶候选）")
        self.assertEqual(xr.rule_shuiduo_detu_huoyan_fengbo(cG)["verdict"], "禄位高（原文候选）")
        self.assertEqual(xr.rule_yindduo_xingcai(cG)["verdict"], "行财而发（原文候选，岁运未联判）")
        cH = self._c(["丙子", "丁酉", "庚午", "丙子"])
        self.assertEqual(xr.rule_jin_zuo_shenyou_jianhuo(cH)["verdict"], "发福（原文候选）")
        self.assertEqual(xr.rule_guangui_taisheng(cH)["verdict"], "旺处必倾（原文凶候选）")
        self.assertEqual(xr.rule_wuxing_shiling_daiyun(self._c(["丙子", "甲午", "辛亥", "辛卯"]))["verdict"],
                         "水土运无伤（原文候选，岁运未联判）")
        self.assertEqual(xr.rule_heguan(self._c(["丙子", "甲午", "辛亥", "辛卯"]))["verdict"], "非为贵取（原文候选）")
        self.assertEqual(xr.rule_wuxing_shiling_daiyun(self._c(["壬午", "庚戌", "甲午", "庚午"]))["verdict"],
                         "水木火运荣昌（原文候选，岁运未联判）")
        cK = self._c(["丙寅", "戊戌", "壬戌", "辛丑"])
        self.assertEqual(xr.rule_wuxing_shiling_daiyun(cK)["verdict"], "金木宜荣（原文候选，岁运未联判）")
        self.assertEqual(xr.rule_zaqi_caiguan_xingchong(cK)["verdict"], "刑冲则发（原文候选）")
        self.assertEqual(xr.rule_shangguan_caiyin_juzhang(self._c(["己巳", "癸酉", "乙丑", "甲申"]))["verdict"],
                         "身弱用印，用印去财（原文候选）")
        self.assertEqual(xr.rule_shangguan_caiyin_juzhang(self._c(["壬寅", "乙巳", "癸亥", "庚申"]))["verdict"],
                         "身旺用财，用财去印（原文候选）")
        self.assertEqual(xr.rule_shishen_diejian(self._c(["丁酉", "丙午", "壬寅", "甲辰"]))["verdict"],
                         "须忌官乡（原文候选，岁运未联判）")
        self.assertEqual(xr.rule_wanjin_wuhuo_qiangmu_wujin(self._c(["乙卯", "癸未", "辛酉", "戊子"]))["verdict"],
                         "大用不成（原文凶候选）")
        self.assertEqual(xr.rule_shishang_shenwang_yuku(self._c(["丁未", "癸卯", "癸亥", "癸亥"]))["verdict"],
                         "遇库兴灾（原文凶候选）")
        cQ = self._c(["丁卯", "壬子", "乙巳", "丙子"])
        self.assertEqual(xr.rule_nvming_shangguan_pianyin(cQ, gender="F")["verdict"], "丧子刑夫（原文凶候选）")
        self.assertEqual(xr.rule_nvming_shangguan_pianyin(cQ, gender="M")["status"], "not_applicable")
        self.assertEqual(len(xr.evaluate_all(cA, gender="M")), 30)
        self.assertEqual(len(xr.evaluate_all(cQ, gender="F")), 30)


if __name__ == "__main__":
    unittest.main()
