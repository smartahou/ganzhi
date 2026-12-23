"""交运年、运限边界与严格规则共用同一立春年。"""
import unittest

from yuanhai.engine import analyze, analyze_pillars, calendar, experimental_r44, paipan, rules


class TestAnnualSelection(unittest.TestCase):
    birth = (2000, 1, 1, 12)

    def test_split_year_uses_longest_intersection_in_all_rules(self):
        report = analyze(*self.birth, liunian_year=2018)
        periods = report["dayun"]
        self.assertEqual(periods["current_step"], periods["steps"][1])
        split = periods["annual_segments"]
        self.assertEqual([(s["大运"], s["交集天数"]) for s in split["运段"]],
                         [("乙亥", 37.584), ("甲戌", 327.656)])
        self.assertEqual(split["已排运限外天数"], 0)
        p = [s["ganzhi"] for s in report["chart"]["pillars"]]
        view = experimental_r44.annual_segments(p, report["input"]["solar"], periods["steps"], 2018)
        for a, b in zip(split["运段"], view["运段"]):
            self.assertEqual(a, {k: b[k] for k in a})
            self.assertNotIn("规则对照", a)
            self.assertIn("规则对照", b)
        traces = {t["rule_id"]: t for t in report["rules"]}
        self.assertEqual(traces["R-ZT-01"]["inputs"]["大运"], "甲戌")
        self.assertIn("运干甲剋岁干戊", str(traces["R-TS-01"]["checks"]))
        self.assertIn("运干甲剋岁干戊", str(traces["R-DY-01"]["checks"]))
        chart = paipan.build_chart(*self.birth)
        raw = {key: periods[key] for key in ("start", "steps")}
        self.assertEqual(rules.rule_dayun(chart, raw, "戊戌", 2018, 2000), traces["R-DY-01"])

    def test_first_and_last_year_do_not_extend_the_schedule(self):
        for year, days in ((2007, 0), (2008, 328), (2017, 365), (2018, 38), (2019, 0)):
            with self.subTest(year=year):
                rep = analyze(*self.birth, liunian_year=year, dayun_count=1)
                d = rep["dayun"]
                split = d["annual_segments"]
                covered = sum(s["交集天数"] for s in split["运段"])
                self.assertEqual(round(covered), days)
                duration = calendar._lichun_jd_of_year(year + 1) - calendar._lichun_jd_of_year(year)
                self.assertAlmostEqual(covered + split["已排运限外天数"], duration, delta=0.006)
                self.assertEqual(d["current_step"], d["steps"][0] if days else None)
                traces = {t["rule_id"]: t for t in rep["rules"]}
                self.assertEqual(traces["R-ZT-01"]["inputs"]["大运"], "乙亥" if days else None)
                if days < 365:
                    self.assertIn("运限外", str(traces["R-DY-01"]["checks"]))

    def test_reused_schedule_recomputes_next_cycle(self):
        old = analyze(*self.birth, liunian_year=2018)["dayun"]
        chart = paipan.build_chart(*self.birth)
        result = rules.rule_dayun(chart, old, "戊戌", 2078, 2000)
        report = analyze(*self.birth, liunian_year=2078)
        self.assertEqual(result, next(t for t in report["rules"] if t["rule_id"] == "R-DY-01"))
        self.assertNotEqual(old["current_step"], report["dayun"]["current_step"])

    def test_no_year_or_no_birth_instant(self):
        d = analyze(*self.birth)["dayun"]
        self.assertIsNone(d["current_step"])
        self.assertIsNone(d.get("annual_segments"))
        report = analyze_pillars("己卯", "丙子", "戊午", "戊午",
                                 liunian_ganzhi="戊戌", dayun_ganzhi="乙亥")
        zheng = next(t for t in report["rules"] if t["rule_id"] == "R-ZT-01")
        self.assertEqual(zheng["inputs"]["大运"], "乙亥")
