# -*- coding: utf-8 -*-
"""P1+P3 批测试：疾病/性情映射、六亲配属与受克、引擎集成、KB 完整性。"""
import json
import os
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)

from yuanhai.engine import engine, body_nature, liuqin  # noqa: E402


def _chart(pillars):
    return engine.paipan.build_chart_from_pillars(pillars)


def _rule(rep, rid):
    for t in rep["rules"]:
        if t["rule_id"] == rid:
            return t
    raise AssertionError("missing " + rid)


class TestBodyNature(unittest.TestCase):
    def test_disease_candidates(self):
        ch = _chart(["庚午", "辛巳", "甲子", "庚午"])
        dz = body_nature.disease_candidates(ch)
        self.assertTrue(dz["candidates"])
        self.assertIn(dz["candidates"][0]["五行"], ["木", "火", "土", "金", "水"])

    def test_nature_virtue(self):
        ch = _chart(["庚午", "辛巳", "甲子", "庚午"])  # 甲日木
        nx = body_nature.nature_candidates(ch)
        self.assertEqual(nx["主德"], {"木": "仁"})

    def test_rule_present(self):
        rep = engine.analyze_pillars("庚午", "辛巳", "甲子", "庚午")
        self.assertIn("R-BN-01", [t["rule_id"] for t in rep["rules"]])


class TestLiuqin(unittest.TestCase):
    def test_general_mapping(self):
        ch = _chart(["辛丑", "乙未", "乙卯", "丙子"])
        res = liuqin.liuqin_profile(ch, "M")
        self.assertTrue(res["general"])
        self.assertTrue(res["配属口径"].startswith("YH-P-032"))

    def test_female_alt(self):
        ch = _chart(["辛丑", "乙未", "乙卯", "丙子"])
        res = liuqin.liuqin_profile(ch, "F")
        self.assertTrue(res["female_alt"])
        stars = {r["十神"] for r in res["female_alt"]}
        self.assertIn("正官", stars)

    def test_yin_cai_ke_mu(self):
        # 乙日：偏印(癸)与偏财(己)并见 → 印见财克母候选
        ch = _chart(["辛丑", "乙未", "乙卯", "丙子"])
        res = liuqin.liuqin_profile(ch, "M")
        rules = [k["rule"] for k in res["受克候选"]]
        self.assertTrue(any("克母" in r for r in rules), rules)

    def test_rule_present_and_gender(self):
        rep_m = engine.analyze_pillars("辛丑", "乙未", "乙卯", "丙子", gender="M")
        rep_f = engine.analyze_pillars("辛丑", "乙未", "乙卯", "丙子", gender="F")
        self.assertIn("R-LQ-01", [t["rule_id"] for t in rep_m["rules"]])
        t_f = _rule(rep_f, "R-LQ-01")
        self.assertTrue(any("妇人" in c["result"] for c in t_f["checks"]))


class TestIntegration(unittest.TestCase):
    def test_full_analyze_has_p3_rules(self):
        rep = engine.analyze(1990, 5, 20, 14, 30, liunian_year=2026)
        ids = [t["rule_id"] for t in rep["rules"]]
        self.assertIn("R-BN-01", ids)
        self.assertIn("R-LQ-01", ids)
        json.dumps(rep, ensure_ascii=False)


class TestP3KB(unittest.TestCase):
    def _load(self, rel):
        with open(os.path.join(ROOT, "yuanhai", rel), encoding="utf-8") as f:
            return json.load(f)

    def test_passages(self):
        data = self._load("kb/passages/p1_p3.json")
        ids = [r["id"] for r in data["records"]]
        self.assertEqual(len(ids), len(set(ids)))
        for r in data["records"]:
            for p in r["original_text"]:
                self.assertIsInstance(p, str, r["id"])

    def test_algorithms(self):
        data = self._load("kb/algorithms/p3.json")
        ids = [a["id"] for a in data["algorithms"]]
        self.assertEqual(len(ids), len(set(ids)))


if __name__ == "__main__":
    unittest.main(verbosity=2)