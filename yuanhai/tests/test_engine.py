# -*- coding: utf-8 -*-
"""P0 批测试：原文表格逐条核对、排盘交叉校验、原典命例复推、知识库完整性。"""
import json
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)

import sxtwl  # noqa: E402

from yuanhai.engine import calendar as cal  # noqa: E402
from yuanhai.engine import canggan, engine, relations, shishen  # noqa: E402

GAN = cal.GAN
ZHI = cal.ZHI


class TestShishen(unittest.TestCase):
    """YH-P-000 表 20 行逐条 + 别名 + 组合覆盖。"""

    TABLE = {
        ("甲", "甲"): "比肩", ("甲", "乙"): "劫财", ("甲", "丙"): "食神", ("甲", "丁"): "伤官",
        ("甲", "戊"): "偏财", ("甲", "己"): "正财", ("甲", "庚"): "偏官", ("甲", "辛"): "正官",
        ("甲", "壬"): "偏印", ("甲", "癸"): "正印",
        ("乙", "甲"): "劫财", ("乙", "乙"): "比肩", ("乙", "丙"): "伤官", ("乙", "丁"): "食神",
        ("乙", "戊"): "正财", ("乙", "己"): "偏财", ("乙", "庚"): "正官", ("乙", "辛"): "偏官",
        ("乙", "壬"): "正印", ("乙", "癸"): "偏印",
    }

    def test_20_rows(self):
        for (d, o), expect in self.TABLE.items():
            got = shishen.ten_god(d, o)["name"]
            self.assertEqual(got, expect, "{}{}".format(d, o))

    def test_aliases(self):
        a = shishen.ten_god("甲", "庚")["aliases"]
        for x in ["七杀", "官鬼", "将星"]:
            self.assertIn(x, a)
        self.assertIn("倒食", shishen.ten_god("甲", "壬")["aliases"])
        self.assertIn("梟神", shishen.ten_god("甲", "壬")["aliases"])
        self.assertIn("逐马", shishen.ten_god("乙", "甲")["aliases"])

    def test_coverage(self):
        names = ["比肩", "劫财", "食神", "伤官", "偏财", "正财", "偏官", "正官", "偏印", "正印"]
        for d in GAN:
            got = sorted({shishen.ten_god(d, o)["name"] for o in GAN})
            self.assertEqual(got, sorted(names), d)


class TestCanggan(unittest.TestCase):
    SONG = {
        "子": set("癸"), "丑": set("癸辛己"), "寅": set("甲丙戊"), "卯": set("乙"),
        "辰": set("乙戊癸"), "巳": set("庚丙戊"), "午": set("丁己"), "未": set("乙己丁"),
        "申": set("庚壬戊"), "酉": set("辛"), "戌": set("辛丁戊"), "亥": set("壬甲"),
    }

    def test_members(self):
        for z, expect in self.SONG.items():
            self.assertEqual(set(canggan.members_of(z)), expect, z)

    def test_single_hidden(self):
        for z in ["子", "卯", "酉"]:
            self.assertEqual(len(canggan.hidden_of(z)), 1, z)


class TestRelations(unittest.TestCase):
    def test_shengke(self):
        self.assertEqual(relations.relation("木", "火"), "生")
        self.assertEqual(relations.relation("水", "火"), "克")
        self.assertEqual(relations.relation("火", "水"), "被克")
        self.assertEqual(relations.relation("火", "木"), "被生")
        self.assertEqual(relations.relation("土", "土"), "同")

    def test_zhihua_wang(self):
        counts = {"木": 0.0, "火": 1.0, "土": 0.0, "金": 4.0, "水": 0.0}
        cands = relations.zhihua_candidates(counts)
        hit = [c for c in cands if c["template"] == "T1_WANG_DE_ZHI"
               and c["center"] == "金" and c["agent"] == "火"]
        self.assertTrue(hit, "应触发 金旺得火 候选")

    def test_zhihua_shuai(self):
        counts = {"木": 2.0, "火": 0.5, "土": 0.0, "金": 2.0, "水": 2.0}
        cands = relations.zhihua_candidates(counts)
        hit = [c for c in cands if c["template"] == "T5_SHUAI_FENG_KE" and c["center"] == "火"]
        self.assertTrue(hit, "应触发 火衰遇水 候选")


class TestPaipan(unittest.TestCase):
    """与 sxtwl 独立实现交叉校验（选择远离节气日的日期）。"""

    CASES = [
        (1984, 2, 10, 10, 30),
        (2000, 1, 1, 12, 0),
        (2026, 12, 10, 8, 30),
        (1949, 10, 1, 15, 0),
        (2026, 6, 15, 0, 30),
    ]

    def _sxtwl_gz(self, y, m, d, hour):
        day = sxtwl.fromSolar(y, m, d)
        out = {
            "year": GAN[day.getYearGZ().tg] + ZHI[day.getYearGZ().dz],
            "month": GAN[day.getMonthGZ().tg] + ZHI[day.getMonthGZ().dz],
            "day": GAN[day.getDayGZ().tg] + ZHI[day.getDayGZ().dz],
        }
        if hour < 23:
            hg = day.getHourGZ(hour)
            out["hour"] = GAN[hg.tg] + ZHI[hg.dz]
        return out

    def test_full_pillars_crosscheck(self):
        for (y, m, d, h, mi) in self.CASES:
            pc = cal.pillars_from_datetime(y, m, d, h, mi)
            ref = self._sxtwl_gz(y, m, d, h)
            self.assertEqual(pc["year_gz"], ref["year"], (y, m, d))
            self.assertEqual(pc["month_gz"], ref["month"], (y, m, d))
            self.assertEqual(pc["day_gz"], ref["day"], (y, m, d))
            if "hour" in ref:
                self.assertEqual(pc["hour_gz"], ref["hour"], (y, m, d, h))

    def test_lichun_boundary(self):
        # 2026 立春 04:01（北京时间）前后
        before = cal.pillars_from_datetime(2026, 2, 4, 3, 0)
        after = cal.pillars_from_datetime(2026, 2, 4, 5, 0)
        self.assertEqual(before["year_gz"], "乙巳")
        self.assertEqual(after["year_gz"], "丙午")
        self.assertEqual(before["month_gz"][1], "丑")
        self.assertEqual(after["month_gz"][1], "寅")

    def test_late_zi_shift(self):
        # 23:30 出生按子初换日为翌日
        a = cal.pillars_from_datetime(2026, 12, 10, 23, 30)
        b = cal.pillars_from_datetime(2026, 12, 11, 0, 0)
        self.assertEqual(a["day_gz"], b["day_gz"])
        self.assertEqual(a["hour_gz"], b["hour_gz"])


class TestCases(unittest.TestCase):
    """原典命例：复现推理要素（不复现结论）。"""

    def _trace(self, rep, rule_id):
        for t in rep["rules"]:
            if t["rule_id"] == rule_id:
                return t
        self.fail("missing trace " + rule_id)

    def test_c001_zheng_taisui(self):
        rep = engine.analyze_pillars("乙丑", "乙亥", "壬申", "乙巳",
                                     liunian_ganzhi="丙寅", dayun_ganzhi="辛未")
        t = self._trace(rep, "R-ZT-01")
        text = "；".join(c["result"] for c in t["checks"])
        self.assertIn("日干壬剋岁干丙", text)
        self.assertIn("日支申冲岁支寅", text)
        self.assertIn("寅巳申三刑俱见", text)
        self.assertEqual(t["status"], "triggered")

    def test_c002_yangren(self):
        rep = engine.analyze_pillars("癸未", "乙卯", "甲子", "己巳")
        t = self._trace(rep, "R-YR-01")
        self.assertEqual(t["status"], "triggered")
        self.assertTrue(any("卯" in c["result"] for c in t["checks"]))

    def test_c014_dayren(self):
        rep = engine.analyze_pillars("壬申", "壬子", "戊午", "乙卯")
        t = self._trace(rep, "R-YR-01")
        self.assertEqual(t["status"], "triggered")
        self.assertTrue(any("日刃" in c["desc"] for c in t["checks"]))
        self.assertTrue(any("日柱属日刃" in c["result"] for c in t["checks"]))

    def test_c016_exception(self):
        rep = engine.analyze_pillars("戊午", "戊午", "戊午", "甲寅")
        t = self._trace(rep, "R-YR-01")
        self.assertEqual(t["status"], "indeterminate")

    def test_yueling_blocked(self):
        rep = engine.analyze_pillars("乙丑", "乙亥", "壬申", "乙巳")
        t = self._trace(rep, "R-AD-01")
        self.assertEqual(t["status"], "blocked")


class TestAnalyzeFull(unittest.TestCase):
    def test_full_report(self):
        rep = engine.analyze(1990, 5, 20, 14, 30, gender="M", liunian_year=2026)
        self.assertIn("chart", rep)
        self.assertEqual(len(rep["chart"]["pillars"]), 4)
        self.assertEqual(len(rep["dayun"]["steps"]), 10)
        self.assertGreaterEqual(len(rep["rules"]), 5)
        # JSON 可序列化
        json.dumps(rep, ensure_ascii=False)


class TestKBIntegrity(unittest.TestCase):
    def _load(self, rel):
        with open(os.path.join(ROOT, "yuanhai", rel), encoding="utf-8") as f:
            return json.load(f)

    def test_chapters(self):
        data = self._load("kb/chapters.json")
        ids = [c["id"] for c in data["chapters"]]
        self.assertEqual(len(ids), len(set(ids)))
        valid = set(data["meta"]["status_vocabulary"])
        for c in data["chapters"]:
            self.assertIn(c["status"], valid, c["id"])

    def test_passages(self):
        data = self._load("kb/passages/vol00_foundation.json")
        valid = set(self._load("kb/chapters.json")["meta"]["status_vocabulary"])
        for r in data["records"]:
            for k in ["id", "chapter_id", "title", "locator", "original_text", "status"]:
                self.assertIn(k, r, r.get("id"))
            self.assertIn(r["status"], valid)

    def test_algorithms(self):
        data = self._load("kb/algorithms/vol00.json")
        ids = [a["id"] for a in data["algorithms"]]
        self.assertEqual(len(ids), len(set(ids)))
        for a in data["algorithms"]:
            for k in ["id", "name", "chapter_ids", "statement_original",
                      "formalization_level", "inputs", "outputs", "procedure", "status"]:
                self.assertIn(k, a, a.get("id"))

    def test_cases(self):
        data = self._load("kb/cases/cases.json")
        ids = [c["id"] for c in data["cases"]]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
