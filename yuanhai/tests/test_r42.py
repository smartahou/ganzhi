# -*- coding: utf-8 -*-
"""R42: 论说层·论命细法规则层与映射表 audit checks."""
import json
import unittest


class TestR42(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import ximing_rules as xm
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(xm.RULES), 26)
        for rid, meta in xm.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_59(self):
        from yuanhai.tools import r42_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/ximing_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 59)
        self.assertEqual(len(d["逐条"]), 59)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 59)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars)

    def test_rules_batch(self):
        from yuanhai.engine import ximing_rules as xm
        cA = self._c(["丁亥", "辛亥", "丙申", "庚寅"])
        self.assertEqual(xm.rule_qisha_dai_sanxing(cA)["verdict"], "过房 / 偷生（原文候选）")
        self.assertEqual(xm.rule_qidai_sanhe_zuoqi(cA)["verdict"], "亲支（原文候选）")
        self.assertEqual(xm.rule_zuoqi_touqi(cA)["verdict"], "离妻再娶（原文凶候选）")
        self.assertEqual(xm.rule_huo_ru_shuixiang(cA)["verdict"], "血疾（原文候选，岁运未联判）")
        self.assertEqual(xm.rule_zhizhong_sha_wuzhi(cA)["verdict"], "因妻致祸（原文凶候选）")
        cB = self._c(["丁未", "丁未", "己亥", "丁卯"])
        self.assertEqual(xm.rule_bijian_sanhe_sanxing(cB)["verdict"], "族人害（原文候选）")
        self.assertEqual(xm.rule_yin_gui_shadi(cB)["verdict"], "母有病（原文候选）")
        self.assertEqual(xm.rule_bingding_shuangzhe(cB)["verdict"], "顶双灵（原文候选，非吉凶）")
        cC = self._c(["丁未", "癸卯", "癸亥", "癸亥"])
        self.assertEqual(xm.rule_bijian_sanhe_sanxing(cC)["verdict"], "族人害；零落离妻（原文候选）")
        self.assertEqual(xm.rule_renkui_yinmao_shiguibaijue(cC)["verdict"], "阳不兴（原文候选）")
        cD = self._c(["丁丑", "壬寅", "己巳", "丙寅"])
        self.assertEqual(xm.rule_bijian_sanhe_sanxing(cD)["verdict"], "零落离妻（原文候选）")
        self.assertEqual(xm.rule_bijian_ansun(cD)["verdict"], "兄弟无情（原文候选）")
        self.assertEqual(xm.rule_bingding_shuangzhe(cD)["verdict"], "歪顶（原文候选，非吉凶）")
        self.assertEqual(xm.rule_huo_zhi_tiangan_dizhi(cD)["verdict"], "瘰疬（原文候选）")
        cE = self._c(["丁亥", "戊申", "壬申", "丙午"])
        self.assertEqual(xm.rule_duotou_qicai(cE)["verdict"], "须怕妇（原文候选）")
        self.assertEqual(xm.rule_shishang_jiancai_rushe(cE)["verdict"], "入舍（原文候选）")
        self.assertEqual(xm.rule_shizhu_shier_lie(cE)["verdict"], "多因孝病中成亲（原文候选）")
        self.assertEqual(xm.rule_yongsha_fanqing(cE)["verdict"], "僧道之首（原文候选）")
        cF = self._c(["丁卯", "壬子", "乙巳", "丙子"])
        self.assertEqual(xm.rule_shishen_chongxing_wuru(cF)["verdict"], "小儿无乳食（原文候选，小儿口径）")
        self.assertEqual(xm.rule_jiaoyi_mao_beifu(cF)["verdict"], "背父而生（原文候选）")
        self.assertEqual(xm.rule_wuji_bei_jiayi_ke(self._c(["乙丑", "己丑", "癸丑", "乙卯"]))["verdict"],
                         "面有疤痕（原文候选）")
        cH = self._c(["丁丑", "壬子", "壬申", "辛丑"])
        self.assertEqual(xm.rule_yinshouduo_muzhong(cH)["verdict"], "母众 / 寄养（原文候选）")
        self.assertEqual(xm.rule_renkui_yinmao_shiguibaijue(cH)["verdict"], "老后无成（原文候选）")
        self.assertEqual(xm.rule_renkui_shuisheng(cH)["verdict"], "聪明多智（原文候选；女命淫滥另注）")
        self.assertEqual(xm.rule_zhizhong_guan_wuxingpo(cH)["verdict"], "因妻发官（原文候选）")
        self.assertEqual(xm.rule_zinv_rumu(cH)["verdict"], "子女入库（原文候选）")
        self.assertEqual(xm.rule_renkui_yinmao_shiguibaijue(self._c(["丁酉", "丙午", "壬寅", "甲辰"]))["verdict"],
                         "阳不兴；老后无成（原文候选）")
        self.assertEqual(xm.rule_qixing_ru_baidi(self._c(["丙子", "丁酉", "庚午", "丙子"]))["verdict"],
                         "妻不正（原文候选）")
        cK = self._c(["丙午", "甲午", "癸亥", "乙卯"])
        self.assertEqual(xm.rule_caiduo_yinxian(cK)["verdict"], "少年剋母（原文凶候选）")
        self.assertEqual(xm.rule_huo_zhi_tiangan_dizhi(cK)["verdict"], "生疮（原文候选）")
        self.assertEqual(xm.rule_huo_zhi_tiangan_dizhi(self._c(["丙午", "癸巳", "甲子", "丙寅"]))["verdict"],
                         "瘰疬；生疮（原文候选）")
        cM = self._c(["壬子", "乙酉", "丙戌", "丁丑"])
        self.assertEqual(xm.rule_renzi_yiyou_bingxu_dingchou(cM)["verdict"], "对偏生；妻获灵（原文候选）")
        self.assertEqual(xm.rule_renzi_yiyou_bingxu_dingchou(self._c(["壬子", "乙酉", "戊午", "丙辰"]))["verdict"],
                         "对偏生（原文候选）")
        self.assertEqual(xm.rule_nvming_shishangduo(self._c(["丁酉", "丙午", "壬寅", "甲辰"]), gender="F")["verdict"],
                         "娼（原文凶候选，女命口径）")
        self.assertEqual(xm.rule_nvming_shishangduo(cF, gender="F")["verdict"], "妓（原文凶候选，女命口径）")
        self.assertEqual(xm.rule_nvming_shishangduo(cF, gender="M")["status"], "not_applicable")
        self.assertEqual(len(xm.evaluate_all(cA, gender="M")), 26)
        self.assertEqual(len(xm.evaluate_all(cF, gender="F")), 26)


if __name__ == "__main__":
    unittest.main()
