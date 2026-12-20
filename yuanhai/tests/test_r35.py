# -*- coding: utf-8 -*-
"""R35: 论说层·群兴论规则层与映射表 audit checks."""
import json
import unittest


class TestR35(unittest.TestCase):
    def test_quotes_in_corpus(self):
        from yuanhai.engine import qunxing_rules as qr
        from yuanhai.tools import r13b_audit as base
        corpus = json.loads((base.ROOT / "data/corpus.json").read_text(encoding="utf8"))
        texts = {p["id"]: p["text"] for ch in corpus["chapters"] for p in ch["paragraphs"]}
        self.assertEqual(len(qr.RULES), 41)
        for rid, meta in qr.RULES.items():
            self.assertIn(meta["quote"], texts[meta["paragraph_id"]], rid)

    def test_map_covers_85(self):
        from yuanhai.tools import r35_audit as m
        m.run()
        d = json.loads((m.base.ROOT / "docs/qunxing_rule_map.json").read_text(encoding="utf8"))
        self.assertEqual(d["总数"], 85)
        self.assertEqual(len(d["逐条"]), 85)
        self.assertEqual(sum(d["覆盖状态统计"].values()), 85)
        for row in d["逐条"]:
            self.assertIn(row["覆盖状态"], m.STATUSES)

    def _c(self, pillars):
        from yuanhai.engine import paipan
        return paipan.build_chart_from_pillars(pillars)

    def test_rules_batch(self):
        from yuanhai.engine import qunxing_rules as qr
        cA = self._c(["丁亥", "戊申", "壬申", "丙午"])
        self.assertEqual(qr.rule_dangxing(cA)["verdict"], "当兴富贵（原文候选）")
        self.assertEqual(qr.rule_tingjun_fugui(cA)["verdict"], "停均富贵（原文候选）")
        self.assertEqual(qr.rule_caiwang_xingfa(cA)["verdict"], "财旺兴发（原文候选）")
        self.assertEqual(qr.rule_caisheng_sha_pinjian(cA)["verdict"], "财生杀旺，贫贱之格（原文凶候选）")
        self.assertEqual(qr.rule_qisha_dai_xiaoshen(cA)["verdict"], "妻主虚胎小产多，血气不调（原文候选）")
        cB = self._c(["丁亥", "辛亥", "丙申", "庚寅"])
        self.assertEqual(qr.rule_jueqi(cB)["verdict"], "待运扶崛起（原文候选）")
        self.assertEqual(qr.rule_chunsha_wuzhi(cB)["verdict"], "杀无制 / 杀刃（原文凶候选）")
        self.assertEqual(qr.rule_rizuo_caiguan_yueling(cB)["verdict"], "贵不难（原文候选）")
        self.assertEqual(qr.rule_rizhu_jiri(cB)["verdict"], "坐下财官/印綬，富贵（原文吉候选）")
        self.assertEqual(qr.rule_juxing(self._c(["丁巳", "戊申", "壬子", "戊申"]))["verdict"],
                         "聚兴·待制伏运（原文候选）")
        self.assertEqual(qr.rule_zhongxing_moxing(self._c(["丙寅", "壬辰", "甲子", "甲子"]))["verdict"],
                         "待杀运中兴（原文候选）")
        self.assertEqual(qr.rule_guanhua_weigui(self._c(["甲午", "丁卯", "戊子", "戊午"]))["verdict"],
                         "官化为鬼（原文凶候选）")
        self.assertEqual(qr.rule_guanlu_fengshang(self._c(["丁卯", "己酉", "甲寅", "丁卯"]))["verdict"],
                         "官禄逢伤（原文凶候选）")
        cG = self._c(["丁丑", "壬子", "壬申", "辛丑"])
        self.assertEqual(qr.rule_caiwang_yangren(cG)["verdict"], "财旺少贵 / 财逢阳刃（原文候选）")
        self.assertEqual(qr.rule_liuge_peishen(cG)["verdict"], "六格配神（原文取格法，非吉凶）")
        self.assertEqual(qr.rule_shenwang_caiguan_fugui(cG)["verdict"], "身旺财官多富贵（原文候选）")
        self.assertEqual(qr.rule_shenwang_yinwang_pochai(cG)["verdict"], "破财不聚（原文候选）")
        self.assertEqual(qr.rule_shaguan_gongyin(cG)["verdict"], "杀官拱印，贵非轻（原文候选）")
        self.assertEqual(qr.rule_dongxia_tiaohou(cG)["verdict"], "得火相扶（原文候选）")
        self.assertEqual(qr.rule_sifang_fayun(cG)["verdict"], "利入南方火运（原文，岁运未联判）")
        self.assertEqual(qr.rule_sanqiu_chongjian(cG)["verdict"], "三丘重见（骨肉刑悲等，原文候选）")
        self.assertEqual(qr.rule_caixing_ruku(cG)["verdict"], "主聚财 / 妻慳吝（原文候选）")
        self.assertEqual(qr.rule_yinwang_shenwang(cG)["verdict"], "官显财显，超群拔萃（原文候选）")
        self.assertEqual(qr.rule_shuihuo_xiangke(cG)["verdict"], "惹是招非 / 目昏眼暗（原文候选）")
        cH = self._c(["丁丑", "壬寅", "己巳", "丙寅"])
        self.assertEqual(qr.rule_yueling_zhengguan_fengcai(cH)["verdict"], "财生官，富贵之格（原文候选）")
        self.assertEqual(qr.rule_sifang_fayun(cH)["verdict"], "宜入西方金运（原文，岁运未联判）")
        self.assertEqual(qr.rule_rizhu_xiongri(cH)["verdict"], "虚名虚利任飘蓬（原文凶候选）")
        self.assertEqual(qr.rule_yueshi_caiguan_yin(cH)["verdict"], "福绵绵（原文候选）")
        cI = self._c(["丁卯", "壬子", "乙巳", "丙子"])
        self.assertEqual(qr.rule_shenwang_caiguan_sun(cI)["verdict"], "朝求暮讨（原文候选）")
        self.assertEqual(qr.rule_nanzi_xiaoshi(cI, gender="M")["verdict"], "身弱多癆病（原文候选）")
        self.assertEqual(qr.rule_nanzi_xiaoshi(cI, gender="F")["status"], "not_applicable")
        self.assertEqual(qr.rule_nvren_xiaoshi(cI, gender="F")["verdict"], "产难惊人病亦危（原文候选）")
        self.assertEqual(qr.rule_nvren_xiaoshi(cI, gender="M")["status"], "not_applicable")
        self.assertEqual(qr.rule_nvming_guanwang_caiwang(cI, gender="F")["verdict"], "伤夫剋子守空帷（原文凶候选）")
        self.assertEqual(qr.rule_nvming_guanwang_caiwang(cG, gender="F")["verdict"], "招得贤夫更好儿（原文候选）")
        self.assertEqual(qr.rule_nvming_guanwang_caiwang(cG, gender="M")["status"], "not_applicable")
        self.assertEqual(qr.rule_nvming_shangguan_wang(cI, gender="F")["verdict"], "坐下伤官会骂夫，带刑孤（原文候选）")
        self.assertEqual(qr.rule_nvming_shangguan_wang(cI, gender="M")["status"], "not_applicable")
        self.assertEqual(qr.rule_yinwang_shenwang(cI)["verdict"], "为人刑剋主孤贫（原文候选）")
        self.assertEqual(qr.rule_rizhu_xiongri(cI)["verdict"], "重重壬子主孤穷（原文凶候选）")
        cJ = self._c(["丁未", "丁未", "己亥", "丁卯"])
        self.assertEqual(qr.rule_guanlu_caicang(cJ)["verdict"], "官露清高 / 财藏丰厚（原文候选）")
        self.assertEqual(qr.rule_dongxia_tiaohou(cJ)["verdict"], "水火既济，贵中和（原文候选）")
        self.assertEqual(qr.rule_sifang_fayun(cJ)["verdict"], "利入北方水运（原文，岁运未联判）")
        self.assertEqual(qr.rule_shacang_guanlu(self._c(["丙子", "甲午", "辛亥", "辛卯"]))["verdict"],
                         "恶隐善扬，名振乡邦（原文候选）")
        cL = self._c(["丙子", "丁酉", "庚午", "丙子"])
        self.assertEqual(qr.rule_guansha_zhong_zhifu(cL)["verdict"], "作贤良（原文候选）")
        self.assertEqual(qr.rule_guansha_zhong_budaicai(cL)["verdict"], "妻能内助不和谐，夺却夫权（原文候选）")
        self.assertEqual(qr.rule_huoyan_shuiwang_daiyun(self._c(["丙戌", "丙申", "甲午", "丙寅"]))["verdict"],
                         "运行水乡美（原文候选，岁运未联判）")
        self.assertEqual(qr.rule_huoyan_shuiwang_daiyun(self._c(["乙卯", "癸未", "辛酉", "戊子"]))["verdict"],
                         "运入火乡奇（原文候选，岁运未联判）")
        self.assertEqual(qr.rule_sifang_fayun(cA)["verdict"], "宜入东方木运（原文，岁运未联判）")
        self.assertEqual(qr.rule_chongpo_tigang(self._c(["丙子", "甲午", "壬辰", "甲辰"]))["verdict"],
                         "多亏父母（原文候选）")
        self.assertEqual(qr.rule_guanxing_changsheng_zai_shi(self._c(["己亥", "癸酉", "庚午", "戊寅"]))["verdict"],
                         "子息聪明多俊秀（原文候选）")
        self.assertEqual(qr.rule_bijie_shangguan_wang(self._c(["乙酉", "壬午", "壬午", "癸卯"]))["verdict"],
                         "伤妻更损儿（原文候选）")
        cR = self._c(["甲寅", "乙卯", "甲寅", "乙卯"])
        self.assertEqual(qr.rule_shenwang_wuyi(cR)["verdict"], "身旺无依（迁祖 / 损财伤妻 / 过房，原文候选）")
        self.assertEqual(qr.rule_rizhu_xiongri(self._c(["乙酉", "辛巳", "乙卯", "辛巳"]))["verdict"],
                         "支干同类子不足（原文凶候选）")
        self.assertEqual(qr.rule_rizhu_xiongri(self._c(["丙戌", "丙申", "甲午", "丙寅"]))["verdict"],
                         "女剋丈夫男剋子（原文凶候选）")
        self.assertEqual(qr.rule_rizhu_xiongri(self._c(["丁未", "癸卯", "癸亥", "癸亥"]))["verdict"],
                         "月令更旺成祸害（原文凶候选）")
        self.assertEqual(len(qr.evaluate_all(cA, gender="M")), 41)
        self.assertEqual(len(qr.evaluate_all(cI, gender="F")), 41)


if __name__ == "__main__":
    unittest.main()
