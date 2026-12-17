# -*- coding: utf-8 -*-
"""M 卷三/卷五新增算法测试：三会/成局、从格(会局非必要)、专旺、化气（YH-A-025/028/029）。"""
import unittest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import paipan, heju, congrong, huagi


def ch(gzs):
    return paipan.build_chart_from_pillars(gzs, gender="M")


class TestSanhui(unittest.TestCase):
    def test_sanhui_full(self):
        hj = heju.heju_profile(ch(["戊辰", "甲寅", "甲辰", "丁卯"]))
        names = [x["局"] for x in hj["三会"]]
        self.assertTrue(any("寅卯辰" in n for n in names))
        self.assertTrue(all(x["成局"] for x in hj["三会"]))

    def test_chengju_broken_by_chong(self):
        # 申子辰水局，另见午冲子，应标受破
        hj = heju.heju_profile(ch(["庚午", "戊子", "庚辰", "壬申"]))
        sanhe = {x["局"]: x for x in hj["三合"]}
        self.assertTrue(sanhe, "申子辰应结成局")
        # 申子辰局内 子 被 午冲 -> 受破
        target = [v for k, v in sanhe.items() if "申子辰" in k]
        self.assertTrue(target and target[0]["成局"] is False, "见午冲子应使水局成局受破")

    def test_hui_broken_not_chengju(self):
        # 乙日 巳酉丑金局（会官杀），但亥冲巳 -> 会官杀『存在』而『未成局』
        hj = heju.heju_profile(ch(["乙亥", "己酉", "乙丑", "丁巳"]))
        self.assertTrue(hj["会官杀"], "巳酉丑应判会官杀（存在）")
        self.assertFalse(hj["会官杀_成局"], "巳被亥冲，会官杀不应判为成局")
        # 会局关系项须携带成局标记
        rels = [x for x in hj["会局关系"] if x["关系"] == "会官杀"]
        self.assertTrue(rels and rels[0]["成局"] is False)


class TestCong(unittest.TestCase):
    def test_cong_cai_not_needs_sanhe(self):
        # 乙日，辰戌丑未土财成势、无根，不以三合为必要
        r = congrong.cong_ge(ch(["丙戌", "戊戌", "乙丑", "丁丑"]))
        self.assertTrue(r["无根判定"]["无根"])
        cai = [c for c in r["从格候选"] if c["格"] == "弃命从财格"]
        self.assertTrue(cai, "财旺成势应成从财候选")
        self.assertEqual(cai[0]["会财"], "财计数线索（成势未证）")
        self.assertFalse(cai[0]["成立"])
        self.assertEqual(cai[0]["实际成从"], "欠定")

    def test_cong_sha_huiju_no_zhisha(self):
        # 乙日，巳酉丑金局(官杀)、无透干食伤/印、无根 -> 从杀
        r = congrong.cong_ge(ch(["戊巳", "己酉", "乙丑", "庚戌"]))
        self.assertTrue(r["无根判定"]["无根"])
        sha = [c for c in r["从格候选"] if c["格"] == "弃命从杀格"]
        self.assertTrue(sha and sha[0]["成立"])

    def test_you_gen_ordinary_no_popo(self):
        # F2 回归：戊日 寅巳藏戊为根，但官杀/财并不旺（无会局、成势不足），
        # 属普通有根命局 -> 不得输出「从格破格主凶」，也不得列入任何从格背景。
        r = congrong.cong_ge(ch(["庚子", "戊寅", "戊子", "丁巳"]))
        self.assertFalse(r["无根判定"]["无根"])
        self.assertFalse(r["从格候选"])
        self.assertFalse(any("命逢根气" in p["项"] for p in r["破格项"]),
                         "普通有根命盘不应输出从格破格主凶")
        self.assertEqual(r["从格三态"]["从杀"]["状态"], "不成立")

    def test_siha_cong_with_root_is_pending(self):
        # 似从而有根：乙日 巳酉丑会官杀成局、无冲，时支辰藏乙为日主根 ->
        # 静态根局并见不能证明先从后破。
        r = congrong.cong_ge(ch(["乙巳", "己酉", "乙丑", "庚辰"]))
        self.assertTrue(r["会局"]["会官杀_成局"], "巳酉丑应成会官杀局")
        self.assertFalse(r["无根判定"]["无根"], "辰藏乙应为日主之根")
        self.assertFalse(r["破格项"])
        self.assertTrue(any(p["格"] == "弃命从杀格" for p in r["根局并见"]))
        self.assertEqual(r["从格三态"]["从杀"]["状态"], "条件不足")
        self.assertEqual(r["从格三态"]["从杀"]["实际破格"], "欠定")

    def test_cong_sha_broken_huiju_labeled_chengshi(self):
        # 乙日 巳酉丑(会官杀)受亥冲(巳)未成局；官杀3见成势、无透食伤/印。强制无根后，
        # 从杀之力应标『官杀成势』而非『会局(成)』——受破之会局不被当作成局之力
        # （跨模块语义：heju 成局标记传入 congrong）。
        r = congrong.cong_ge(ch(["乙亥", "己巳", "乙酉", "己丑"]), day_root_counts=0)
        self.assertTrue(r["无根判定"]["无根"])
        self.assertFalse(r["会局"]["会官杀_成局"], "巳被亥冲，会官杀不应成局")
        self.assertTrue(r["会局"]["会官杀存在"])
        sha = [c for c in r["从格候选"] if c["格"] == "弃命从杀格"]
        self.assertTrue(sha)
        self.assertEqual(sha[0]["会杀"], "官杀计数线索（成势未证）")
        self.assertFalse(sha[0]["成立"])

    def test_zhuanwang_yan_shang(self):
        # 丙丁日寅午戌火局全无水
        r = congrong.cong_ge(ch(["丙寅", "甲午", "丙戌", "庚寅"]))
        self.assertTrue(any(z["格"] == "炎上格" for z in r["专旺候选"]))


class TestHuaqi(unittest.TestCase):
    def test_jia_ji_true_hua(self):
        # 甲日见己月干，月令巳(火)生化出土->得时近似真化候选
        r = huagi.huagi_profile(ch(["甲子", "己巳", "甲辰", "丙寅"]))
        cand = r["化气候选"]
        self.assertTrue(any(c["合"].startswith("甲己") for c in cand))
        self.assertTrue(any(c["近似真化基线"] for c in cand if c["合"].startswith("甲己")))
        self.assertTrue(all(c["化合状态"] == "竞争待辨" for c in cand))
        self.assertTrue(all(not c["真化候选"] and not c["假化候选"] for c in cand))

    def test_no_he(self):
        r = huagi.huagi_profile(ch(["甲子", "丙寅", "甲辰", "庚午"]))
        self.assertEqual(r["化气候选"], [])


class TestRuleIntegration(unittest.TestCase):
    def test_engine_has_huagi_and_heju(self):
        from engine import rules
        c = ch(["甲子", "己巳", "甲辰", "丙寅"])
        ids = {rules.rule_huagi(c)["rule_id"], rules.rule_heju(c)["rule_id"]}
        self.assertIn("R-HG-01", ids)
        self.assertIn("R-HJ-01", ids)

    def test_engine_has_tege(self):
        from engine import rules
        c = ch(["壬辰", "甲辰", "壬辰", "丙午"])
        self.assertEqual(rules.rule_tege(c)["rule_id"], "R-TG-01")

if __name__ == "__main__":
    unittest.main()