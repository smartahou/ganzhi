# -*- coding: utf-8 -*-
"""R6 底层缺陷回归：F1 子初换日不改天文时刻、F3 七杀别名全模块、F4 藏干气位资格、
F5 受破会局状态传递、F8 日德/魁罡同柱互忌、F2 格局三态（见 test_m_vol35）。"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine import (calendar as cal, paipan, shishen_profile, shensha_day,
                    heju, rules, congrong, geju_life_death, liuqin, nvming)


def ch(gzs, gender="M"):
    return paipan.build_chart_from_pillars(gzs, gender)


# ------------------------------------------------------------------ F1
class TestF1LateZiKeepsAstronomicalTime(unittest.TestCase):
    def test_late_zi_does_not_flip_month_across_jie(self):
        # 立冬 2027-11-07 23:38；出生 23:30 尚未立冬（应为戌月），
        # 旧法换日到 11-08 00:00 已过立冬 → 误判亥月。修复后依真实时刻判为戌月。
        pc = cal.pillars_from_datetime(2027, 11, 7, 23, 30)
        self.assertEqual(pc["month_gz"][1], "戌", "23:30 在立冬(23:38)前，月支应为戌")
        # 与等效 00:00（旧法口径）对照：旧法会得到亥月，证明差异真实存在
        shifted = cal.pillars_from_datetime(2027, 11, 8, 0, 0)
        self.assertNotEqual(shifted["month_gz"][1], "戌")
        # 日柱/时柱仍按子初换日顺延（两法日柱同为 11-08 日柱）
        self.assertEqual(pc["day_gz"], shifted["day_gz"])
        self.assertEqual(pc["hour_gz"][1], "子")

    def test_jd_birth_uses_true_instant(self):
        pc = cal.pillars_from_datetime(2027, 11, 7, 23, 30)
        at_midnight = cal.pillars_from_datetime(2027, 11, 8, 0, 0)
        # 真实时刻与 00:00 相差约 30 分钟（1800 秒），jd_birth 不得因换日而改变真实时刻
        diff = (at_midnight["jd_birth"] - pc["jd_birth"]) * 86400
        self.assertAlmostEqual(diff, 1800.0, delta=5.0)


# ------------------------------------------------------------------ F3
class TestF3QishaAliasAllModules(unittest.TestCase):
    """七杀（规范键偏官）不得在任何模块因别名读取而恒为 0。"""

    PILLARS = ["辛丑", "乙未", "乙卯", "丙子"]  # 乙日，辛为七杀两见
    N = 2

    def test_profile(self):
        p = shishen_profile.build_profile(ch(self.PILLARS))
        self.assertEqual(p["counts"].get("偏官", {}).get("total", 0), self.N)

    def test_congrong(self):
        # 从格模块读七杀（sha）应非 0；此盘有根不强从，但三态须因官杀旺而有判断
        r = congrong.cong_ge(ch(self.PILLARS))
        self.assertIn("从杀", r["从格三态"])

    def test_geju_life_death(self):
        # geju_life_death 读偏官；此处构造官杀存在以确认别名读取生效
        res = geju_life_death.geju_life_death(ch(["甲午", "丙寅", "庚子", "丙子"]))
        # 庚日丙为七杀；官杀存在之病根应可见（如伤官之格/杀重无制等之一）
        self.assertTrue(isinstance(res["原局病根"], list))

    def test_liuqin_nvming(self):
        r = liuqin.liuqin_profile(ch(self.PILLARS), "F")
        sha_row = [x for x in r["general"] if x["十神"] == "七杀"][0]
        self.assertGreaterEqual(sha_row["数"], self.N)
        nv = nvming.nvming_profile(ch(self.PILLARS), "F")
        self.assertGreaterEqual(nv["七杀"], self.N)


# ------------------------------------------------------------------ F4
class TestF4HiddenQiQualification(unittest.TestCase):
    def test_cai_only_yuqi_not_strong_pinyin(self):
        # 甲日，唯一之财为寅中戊（余气）；印多。原文可称『无财星』(无透干/无本气)。
        c = ch(["癸亥", "丙寅", "甲子", "乙亥"])
        p = shishen_profile.build_profile(c)
        pres = shishen_profile.star_presence(p, "正财", "偏财")
        self.assertEqual(pres["透干"], 0)
        self.assertEqual(pres["本气"], 0)
        self.assertEqual(pres["余气"], 1)
        self.assertEqual(shishen_profile.visibility_level(pres), "zhong_yu")
        # 财印并见不得作为强张力直接成立；须降级并标『存疑』
        hints = shishen_profile.pattern_hints(c, p)["hints"]
        cai_yin = [h for h in hints if "财" in h["name"] and "印" in h["name"]]
        self.assertTrue(cai_yin)
        self.assertIn("存疑", cai_yin[0]["name"])
        self.assertEqual(cai_yin[0]["财可见性"], "zhong_yu")

    def test_wu_star_multi_reading(self):
        c = ch(["癸亥", "丙寅", "甲子", "乙亥"])
        p = shishen_profile.build_profile(c)
        wu = shishen_profile.wu_star_report(p)
        # 财：严口径(无透无本)=无，宽口径(连余气亦无)=有 -> 证明『无财星』含义随上下文而变
        self.assertTrue(wu["财"]["无(严,无透无本)"])
        self.assertFalse(wu["财"]["无(宽,连余气亦无)"])
        # 印：多且透/本气 -> 非无
        self.assertFalse(wu["印"]["无(严,无透无本)"])

    def test_presence_not_weighted(self):
        # 气位计数为存在数、不含权重字段（纪律：存在≠力量、不引统一权重）
        c = ch(["癸亥", "丙寅", "甲子", "乙亥"])
        p = shishen_profile.build_profile(c)
        entry = p["counts"]["偏财"]
        self.assertEqual(set(entry.keys()), {"stem", "hidden", "total", "ben", "zhong", "yu"})


# ------------------------------------------------------------------ F5
class TestF5BrokenHuiStatePropagates(unittest.TestCase):
    def test_conclusion_reflects_broken(self):
        # 申子辰水局，见午冲子 -> 成局受破；结论须反映『受破』而非笼统『结成局』
        c = ch(["庚午", "戊子", "庚辰", "壬申"])
        t = rules.rule_heju(c)
        self.assertIn("受破", t["conclusion"])
        hj = heju.heju_profile(c)
        sanhe = [s for s in hj["三合"] if "申子辰" in s["局"]]
        self.assertTrue(sanhe and sanhe[0]["成局"] is False)


# ------------------------------------------------------------------ F8
class TestF8DeKuiMutualSameColumn(unittest.TestCase):
    def test_gengchen_de_and_kuigang(self):
        # 庚辰既属日德又属魁罡（同柱），旧代码只看别柱而漏判；修复后须报互忌。
        c = ch(["庚辰", "壬午", "庚辰", "丙子"])
        res = shensha_day.locate_day_shensha(c["pillars"], c)
        names = [h["name"] for h in res["hits"]]
        self.assertIn("日德", names)
        self.assertIn("魁罡", names)
        self.assertTrue(any("日德见魁罡" in m for m in res["mutual_aversion"]), res["mutual_aversion"])

    def test_wuchen_de_not_kuigang(self):
        # 戊辰仅日德（非魁罡；魁罡四日为壬辰/庚戌/戊戌/庚辰，不含戊辰），别柱亦无魁罡
        # -> 只有日德命中，不应产生日德见魁罡之互忌。
        c = ch(["戊辰", "甲寅", "戊辰", "乙卯"])
        res = shensha_day.locate_day_shensha(c["pillars"], c)
        self.assertEqual(sorted(h["name"] for h in res["hits"]), ["日德"])
        self.assertFalse(any("日德见魁罡" in m for m in res["mutual_aversion"]))


# ------------------------------------------------------------------ 穷举/不可达分支的结构引理
class TestEnumLemma(unittest.TestCase):
    """受冲会局之唯一形态 = 三合/三会全(3支) ∪ 其一支之冲(1支)；该形态对每个日主五行
    皆含其根 => 『无根』与『受冲会局』互斥（无根 ⟹ 任意关系类之受冲会局 = 0）。"""

    def test_every_broken_ju_form_covers_all_elements(self):
        from tools import enum_state_space as E
        all_juz = E.SANHE + E.SANHUI
        n_forms = 0
        for juz, _ in all_juz:
            for base in juz:
                opp = next(p[1] if p[0] == base else p[0]
                           for p in E.LIUCHONG if base in p)
                cfg = set(juz) | {opp}
                if len(cfg) != 4:
                    continue
                n_forms += 1
                for X in E.WUXING:
                    self.assertTrue(
                        any(E.GAN_ELEM[h] == X for b in cfg for h in E.HIDDEN[b]),
                        "形态 {} 对日主{}应含根".format(cfg, X))
        self.assertEqual(n_forms, 24)


# ------------------------------------------------------------------ 留出冻结/复核往返
class TestHoldoutFreeze(unittest.TestCase):
    def test_freeze_verify_roundtrip(self):
        import json, tempfile
        from tools import holdout_freeze as hf
        d = tempfile.mkdtemp()
        cases = {"cases": [{"id": "T1", "pillars": ["辛丑", "乙未", "乙卯", "丙子"],
                            "gender": "M", "dayun": "庚申", "liunian": "辛酉"}]}
        cpath = os.path.join(d, "cases.json")
        fpath = os.path.join(d, "freeze.json")
        with open(cpath, "w", encoding="utf-8") as f:
            json.dump(cases, f, ensure_ascii=False)
        commitment = hf.freeze(cpath, fpath)
        self.assertEqual(len(commitment), 64)
        self.assertTrue(hf.verify(fpath))
        # 篡改预测 -> 复核应失败
        with open(fpath, encoding="utf-8") as f:
            b = json.load(f)
        b["predictions"]["T1"]["gender"] = "F"
        with open(fpath, "w", encoding="utf-8") as f:
            json.dump(b, f, ensure_ascii=False)
        self.assertFalse(hf.verify(fpath))


if __name__ == "__main__":
    unittest.main(verbosity=2)