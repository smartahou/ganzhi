# -*- coding: utf-8 -*-
"""R39: 赋歌层·挈要捷驰玄妙诀规则层与映射表 audit checks."""
import json
import unittest


class TestR39(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import qieyao_rules as qyr
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(qyr.RULES), 27)
        for rid, meta in qyr.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_81(self):
        from yuanhai.tools import r39_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/qieyao_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 81)
        self.assertEqual(len(d["逐条"]), 81)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 81)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars)

    def test_rules_batch(self):
        from yuanhai.engine import qieyao_rules as qyr
        cA = self._c(["丙子", "甲午", "辛亥", "辛卯"])
        self.assertEqual(qyr.rule_guansha_hunza_shenruo(cA)["verdict"], "贫（原文凶候选）")
        self.assertEqual(qyr.rule_guanxing_nianyue_rishi(cA)["verdict"], "早年出仕（原文候选）")
        self.assertEqual(qyr.rule_shangguan_jianguan_ru_caiyin(cA)["verdict"], "妙入财印之地（原文候选）")
        cB = self._c(["丁丑", "壬子", "壬申", "辛丑"])
        self.assertEqual(qyr.rule_guanxing_nianyue_rishi(cB)["verdict"], "早年出仕；晚岁得名（原文候选）")
        self.assertEqual(qyr.rule_huoyan_tuzhong_pandu(cB)["verdict"], "难作身旺官轻（原文判读提示）")
        self.assertEqual(qyr.rule_caiqing_mofeng_jiedi(cB)["verdict"], "莫逢劫地（原文候选）")
        self.assertEqual(qyr.rule_zhengcai_pianjie_qizai(cB)["verdict"], "频见妻灾（原文凶候选）")
        self.assertEqual(qyr.rule_jieren_ru_guansha(cB)["verdict"], "臺阁之臣（原文候选）")
        self.assertEqual(qyr.rule_zhengguan_zhengyin_wushang(cB)["verdict"], "出仕（原文候选）")
        self.assertEqual(qyr.rule_yinwang_shenqiang_shijiu(cB)["verdict"], "多嗜酒（原文候选）")
        self.assertEqual(qyr.rule_dingren_duhe(cB)["verdict"], "犯淫讹（原文候选）")
        self.assertEqual(qyr.rule_shen_yin_juqiang_shaobing(cB)["verdict"], "平生少病（原文候选）")
        cC = self._c(["丙寅", "戊戌", "壬戌", "辛丑"])
        self.assertEqual(qyr.rule_guanxing_nianyue_rishi(cC)["verdict"], "晚岁得名（原文候选）")
        self.assertEqual(qyr.rule_shazhong_youyin_feng_shishang(cC)["verdict"], "荣而自有（原文候选）")
        self.assertEqual(qyr.rule_jinruo_huoqiang_tuduoshuiqian(cC)["verdict"], "行商针线之工（原文候选）")
        cD = self._c(["丁丑", "壬寅", "己巳", "丙寅"])
        self.assertEqual(qyr.rule_caiqi_yu_changsheng(cD)["verdict"], "田肥万顷（原文候选）")
        self.assertEqual(qyr.rule_jinruo_huoqiang_tuduoshuiqian(cD)["verdict"],
                         "土木消溶之匠；行商针线之工（原文候选）")
        self.assertEqual(qyr.rule_layue_shangguan_jian_guan(self._c(["乙亥", "己丑", "丁亥", "庚戌"]))["verdict"],
                         "喜见官（原文候选）")
        cF = self._c(["丁卯", "壬子", "乙巳", "丙子"])
        self.assertEqual(qyr.rule_po_yin_zhongshang(cF)["verdict"], "祸死（原文凶候选）")
        self.assertEqual(qyr.rule_jinruo_huoqiang_tuduoshuiqian(cF)["verdict"], "土木消溶之匠（原文候选）")
        self.assertEqual(qyr.rule_shishen_shengwang_sheng_caiguan(cF)["verdict"], "胜似财官（原文候选）")
        self.assertEqual(qyr.rule_huoyan_tuzhong_pandu(self._c(["乙酉", "辛巳", "乙卯", "辛巳"]))["verdict"],
                         "休作身旺官轻（原文判读提示）")
        cH = self._c(["丁亥", "戊申", "壬申", "丙午"])
        self.assertEqual(qyr.rule_shenwang_piancai_hengcai(cH)["verdict"], "必取横财（原文候选）")
        self.assertEqual(qyr.rule_shenwang_yousha_fengyin(cH)["verdict"], "权断之官（原文候选）")
        self.assertEqual(qyr.rule_zhu_ruo_fengyin_jiancai(self._c(["丁亥", "辛亥", "丙申", "庚寅"]))["verdict"],
                         "寻常之客（原文候选）")
        self.assertEqual(qyr.rule_yangren_shangguan_youzhi(self._c(["己亥", "癸酉", "庚午", "戊寅"]))["verdict"],
                         "掌兵刑（原文候选）")
        self.assertEqual(qyr.rule_ziwu_jizun(self._c(["丙午", "癸巳", "甲子", "丙寅"]))["verdict"],
                         "黄门之贵（原文候选，非吉凶）")
        self.assertEqual(qyr.rule_gui_ri_gui_shi_haichou_ren_ri_ren_shi_yinchen(
            self._c(["壬寅", "壬寅", "壬辰", "壬寅"]))["verdict"], "高爵承恩登御阁（原文候选）")
        cM = self._c(["丙子", "丁酉", "庚午", "丙子"])
        self.assertEqual(qyr.rule_nanming_renshangsha_dequan(cM, gender="M")["verdict"], "得权（原文候选）")
        self.assertEqual(qyr.rule_nanming_renshangsha_dequan(cM, gender="F")["status"], "not_applicable")
        self.assertEqual(qyr.rule_zhengguan_wuyin(cM)["verdict"], "居官不显（原文候选）")
        self.assertEqual(qyr.rule_nan_feng_yangren_shenruo(cM, gender="F")["status"], "not_applicable")
        cO = self._c(["己卯", "戊子", "戊戌", "庚午"])
        self.assertEqual(qyr.rule_nan_feng_yangren_shenruo(cO, gender="M")["status"], "indeterminate")
        self.assertEqual(qyr.rule_jueshi_juecai_jueguan(self._c(["壬申", "辛亥", "癸亥", "壬子"]))["verdict"],
                         "无限贫穷（原文凶候选）")
        self.assertEqual(len(qyr.evaluate_all(cB, gender="M")), 27)
        self.assertEqual(len(qyr.evaluate_all(cF, gender="F")), 27)


if __name__ == "__main__":
    unittest.main()
