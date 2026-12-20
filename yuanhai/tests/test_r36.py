# -*- coding: utf-8 -*-
"""R36: 赋歌层·爱憎赋规则层与映射表 audit checks."""
import json
import unittest


class TestR36(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import aizeng_rules as ar
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(ar.RULES), 32)
        for rid, meta in ar.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_102(self):
        from yuanhai.tools import r36_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/aizeng_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 102)
        self.assertEqual(len(d["逐条"]), 102)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 102)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars)

    def test_rules_batch(self):
        from yuanhai.engine import aizeng_rules as ar
        cA = self._c(["丁丑", "壬子", "壬申", "辛丑"])
        self.assertEqual(ar.rule_rizuo_changsheng_shuaipai(cA)["verdict"], "招君子之可爱（原文候选）")
        self.assertEqual(ar.rule_rishi_muku(cA)["verdict"], "忧多乐少（原文候选）")
        self.assertEqual(ar.rule_rgan_wangruo(cA)["verdict"], "日干旺，灾咎寡 / 吉莫吉于刚强（原文吉候选）")
        self.assertEqual(ar.rule_benzhu_desheng(cA)["verdict"], "利名称遂（原文候选）")
        self.assertEqual(ar.rule_sanhe_liuhe(cA)["verdict"], "吉重祸轻 / 交关得利（原文候选）")
        self.assertEqual(ar.rule_hecai(cA)["verdict"], "广置根基（原文候选）")
        self.assertEqual(ar.rule_caiguan_juwang(cA)["verdict"], "显达于仕途（原文候选）")
        self.assertEqual(ar.rule_jieren(cA)["verdict"], "凶莫凶于劫刃 / 鄙吝机关（原文凶候选，性情）")
        self.assertEqual(ar.rule_anjing_xianjun(cA)["verdict"], "贤俊（原文候选）")
        cB = self._c(["丁亥", "辛亥", "丙申", "庚寅"])
        self.assertEqual(ar.rule_rizuo_changsheng_shuaipai(cB)["verdict"], "遇小人之憎嫌（原文凶候选）")
        self.assertEqual(ar.rule_rgan_wangruo(cB)["verdict"], "日干困弱（原文凶候选）")
        self.assertEqual(ar.rule_yueshuai_shiwang(cB)["verdict"], "早岁丰肥（原文候选）")
        self.assertEqual(ar.rule_juechu_fengcai(cB)["verdict"], "妻子应难谐老（原文候选）")
        self.assertEqual(ar.rule_sizhu_yujue_xingshang(cB)["verdict"], "徒绞黥面（原文凶候选）")
        self.assertEqual(ar.rule_pianguan_jieren_xingqing(cB)["verdict"], "恃势倚霸（原文性情）")
        self.assertEqual(ar.rule_renkui_moulue_bingding_weimeng(cB)["verdict"], "见丙丁（原文性情）")
        self.assertEqual(ar.rule_huosheng_zaobai_jinduo_yinren(cB)["verdict"], "金3见（原文候选）")
        self.assertEqual(ar.rule_zixing(cB)["verdict"], "危疑自刑（原文候选）")
        cC = self._c(["丁亥", "戊申", "壬申", "丙午"])
        self.assertEqual(ar.rule_qisha_huoshen(cC)["verdict"], "祸深福浅（原文凶候选）")
        self.assertEqual(ar.rule_lu_rusheng(cC)["verdict"], "富贵可知（原文候选）")
        self.assertEqual(ar.rule_caiguan_dailu_chaoyuan(cC)["verdict"], "安然获福（原文候选）")
        self.assertEqual(ar.rule_wangchu_fengcai(cC)["verdict"], "市廛之利（原文候选）")
        cD = self._c(["丁丑", "壬寅", "己巳", "丙寅"])
        self.assertEqual(ar.rule_muhuo_wenzhang(cD)["verdict"], "锦绣文章（原文候选）")
        self.assertEqual(ar.rule_yin_shou_xingchong(cD)["verdict"], "心乱身忘（原文候选）")
        self.assertEqual(ar.rule_xingchong_jiangui(cD)["verdict"], "显达成家（原文候选）")
        self.assertEqual(ar.rule_shengshi_wangqi(cD)["verdict"], "必有晚福（原文候选）")
        cE = self._c(["丁卯", "壬子", "乙巳", "丙子"])
        self.assertEqual(ar.rule_caiming_shuai(cE)["verdict"], "惆悵多（原文候选）")
        self.assertEqual(ar.rule_wangchu_zaoxing(cE)["verdict"], "衣食奔波（原文候选）")
        self.assertEqual(ar.rule_jiayi_renci_gengxin_guoduan(cE)["verdict"], "仁慈大量（原文性情）")
        self.assertEqual(ar.rule_caishi_jun(self._c(["丁未", "癸卯", "癸亥", "癸亥"]))["verdict"],
                         "岂淹留于白屋（原文候选）")
        self.assertEqual(ar.rule_muzhong_tuqing(self._c(["丙午", "甲午", "癸亥", "乙卯"]))["verdict"],
                         "终身漂荡（原文候选）")
        self.assertEqual(ar.rule_wuxing_xiangsheng(self._c(["壬子", "壬子", "壬子", "壬寅"]))["verdict"],
                         "为孝为忠（原文候选）")
        self.assertEqual(ar.rule_jiayi_renci_gengxin_guoduan(self._c(["丙子", "丁酉", "庚午", "丙子"]))["verdict"],
                         "果断气刚（原文性情）")
        self.assertEqual(ar.rule_huosheng_zaobai_jinduo_yinren(self._c(["丙戌", "戊戌", "甲午", "己巳"]))["verdict"],
                         "火3见无水（原文候选）")
        self.assertEqual(ar.rule_guandai_yeda(self._c(["丙子", "己亥", "戊辰", "庚申"]))["verdict"],
                         "业大财奇（原文候选）")
        self.assertEqual(ar.rule_jige_ganzhi_dui(self._c(["戊申", "辛酉", "丙申", "庚寅"]))["verdict"],
                         "俊秀荣华（原文吉候选）")
        self.assertEqual(ar.rule_jige_ganzhi_dui(self._c(["壬子", "壬子", "壬子", "丙午"]))["verdict"],
                         "光风儒雅（原文吉候选）")
        self.assertEqual(ar.rule_jige_ganzhi_dui(self._c(["丙辰", "甲午", "己未", "丁卯"]))["verdict"],
                         "祥（原文吉候选）")
        self.assertEqual(ar.rule_renkui_moulue_bingding_weimeng(self._c(["乙丑", "己丑", "癸丑", "乙卯"]))["verdict"],
                         "见壬癸（原文性情）")
        self.assertEqual(len(ar.evaluate_all(cA, gender="M")), 32)
        self.assertEqual(len(ar.evaluate_all(cB, gender="F")), 32)


if __name__ == "__main__":
    unittest.main()
