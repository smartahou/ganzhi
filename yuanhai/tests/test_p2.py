# -*- coding: utf-8 -*-
"""P2 批测试：十神结构诊断、官杀混杂、伤官见官、七杀制伏要素、日柱/时柱神煞、KB 完整性。"""
import json
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)

from yuanhai.engine import engine, shishen_profile, shensha_day  # noqa: E402


def _chart(pillars):
    return engine.paipan.build_chart_from_pillars(pillars)


def _rule(rep, rid):
    for t in rep["rules"]:
        if t["rule_id"] == rid:
            return t
    raise AssertionError("missing rule " + rid)


class TestOfficer(unittest.TestCase):
    def test_c009_pure_sha(self):
        p = shishen_profile.build_profile(_chart(["辛丑", "乙未", "乙卯", "丙子"]))
        mix = shishen_profile.officer_mix(p)
        # 乙日：辛为偏官(七杀)，无正官 → 纯杀
        self.assertEqual(mix["七杀"], 2)
        self.assertEqual(mix["正官"], 0)
        self.assertEqual(mix["分类"], "纯杀")
        self.assertFalse(mix["混杂"])

    def test_mixed(self):
        # 甲日见庚(偏官)与辛(正官)并见
        p = shishen_profile.build_profile(_chart(["庚午", "辛巳", "甲子", "庚午"]))
        mix = shishen_profile.officer_mix(p)
        self.assertTrue(mix["混杂"], mix)
        self.assertEqual(mix["分类"], "官杀混杂")

    def test_too_many(self):
        p = shishen_profile.build_profile(_chart(["庚午", "辛巳", "甲子", "庚午"]))
        mix = shishen_profile.officer_mix(p, too_many_thr=3)
        self.assertGreaterEqual(mix["官杀合计"], 3)
        self.assertTrue(mix["太过候选"])


class TestShang(unittest.TestCase):
    def test_c003_shang_jian_guan(self):
        rep = engine.analyze_pillars("乙亥", "己丑", "丁亥", "庚戌")
        t = _rule(rep, "R-SS-01")
        self.assertTrue(any(c["desc"] == "伤官见官" for c in t["checks"]), t["checks"])

    def test_shang_jin_clean(self):
        # 丁日伤官(戊)而全无正官（去掉亥中壬）——构造一个伤官无正官盘
        p = shishen_profile.build_profile(_chart(["戊午", "戊午", "丁巳", "戊午"]))
        s = shishen_profile.injure_officer(p, "火")
        self.assertTrue(s["伤官存在"])
        self.assertFalse(s["见正官"])


class TestSevenKillings(unittest.TestCase):
    def test_c009_he_sha(self):
        ch = _chart(["辛丑", "乙未", "乙卯", "丙子"])
        p = shishen_profile.build_profile(ch)
        sk = shishen_profile.seven_killings(ch, p)
        self.assertTrue(sk["七杀存在"])
        self.assertIn("合杀（贪合忘杀）", sk["制伏要素"], sk)

    def test_c010_multi_sha(self):
        ch = _chart(["甲午", "丙寅", "庚子", "丙子"])
        p = shishen_profile.build_profile(ch)
        sk = shishen_profile.seven_killings(ch, p)
        self.assertTrue(sk["七杀存在"])
        self.assertGreaterEqual(sk["制伏数"], 0)


class TestDayShensha(unittest.TestCase):
    def _locate(self, pillars):
        ch = _chart(pillars)
        return shensha_day.locate_day_shensha(ch["pillars"], ch)

    def test_c014_day_ren(self):
        res = self._locate(["壬申", "壬子", "戊午", "乙卯"])
        names = [h["name"] for h in res["hits"]]
        self.assertIn("日刃", names)

    def test_day_gui(self):
        res = self._locate(["乙丑", "己卯", "丁酉", "辛亥"])
        self.assertIn("日贵", [h["name"] for h in res["hits"]])

    def test_day_de(self):
        res = self._locate(["丙寅", "庚寅", "甲寅", "丙寅"])
        self.assertIn("日德", [h["name"] for h in res["hits"]])

    def test_kui_gang(self):
        res = self._locate(["戊辰", "己未", "壬辰", "庚子"])
        self.assertIn("魁罡", [h["name"] for h in res["hits"]])

    def test_jin_shen_time(self):
        res = self._locate(["丙寅", "丙寅", "甲子", "癸酉"])
        self.assertIn("金神", [h["name"] for h in res["hits"]])


class TestEngineIntegration(unittest.TestCase):
    def test_new_rules_present(self):
        rep = engine.analyze_pillars("辛丑", "乙未", "乙卯", "丙子")
        ids = [t["rule_id"] for t in rep["rules"]]
        self.assertIn("R-SS-01", ids)
        self.assertIn("R-SZ-01", ids)
        json.dumps(rep, ensure_ascii=False)

    def test_static_in_chart(self):
        rep = engine.analyze_pillars("辛丑", "乙未", "乙卯", "丙子")
        self.assertIn("static", rep["chart"])
        self.assertIn("profile", rep["chart"]["static"])

    def test_full_analyze_has_static(self):
        rep = engine.analyze(1990, 5, 20, 14, 30, liunian_year=2026)
        self.assertIn("static", rep["chart"])
        ids = [t["rule_id"] for t in rep["rules"]]
        self.assertIn("R-SS-01", ids)
        self.assertIn("R-SZ-01", ids)


class TestP2KB(unittest.TestCase):
    def _load(self, rel):
        with open(os.path.join(ROOT, "yuanhai", rel), encoding="utf-8") as f:
            return json.load(f)

    def test_passages(self):
        data = self._load("kb/passages/p2_tenshen.json")
        ids = [r["id"] for r in data["records"]]
        self.assertEqual(len(ids), len(set(ids)))
        for r in data["records"]:
            for k in ["id", "chapter_id", "title", "locator", "original_text", "status"]:
                self.assertIn(k, r, r.get("id"))
            for para in r["original_text"]:
                self.assertIsInstance(para, str, r["id"])

    def test_algorithms(self):
        data = self._load("kb/algorithms/p2.json")
        ids = [a["id"] for a in data["algorithms"]]
        self.assertEqual(len(ids), len(set(ids)))
        for a in data["algorithms"]:
            for k in ["id", "name", "chapter_ids", "statement_original",
                      "formalization_level", "inputs", "outputs", "procedure", "status"]:
                self.assertIn(k, a, a.get("id"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
