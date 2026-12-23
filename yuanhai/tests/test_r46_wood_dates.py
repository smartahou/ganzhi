"""A615 历表枚举与常规排盘交叉核验。"""
import json
import unittest

from yuanhai.engine import calendar as cal, canggan, dayun, experimental_r44, heju, paipan
from yuanhai.tools import r46_wood_dates as audit
from yuanhai.tools.r9_external_strength import calendar_consistent


class TestWoodDates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit.run()

    def test_charts(self):
        self.assertEqual(json.loads(json.dumps(self.data)), self.data)
        charts = set(audit.charts())
        self.assertEqual(len(charts), 719)
        for p in charts:
            self.assertTrue(calendar_consistent(p))
            self.assertIn(p[2][0], "壬癸")
            self.assertFalse({g[0] for g in p}.intersection("甲乙戊己"))
            self.assertIn("未", {g[1] for g in p})
            hidden = {h["stem"] for g in p for h in canggan.hidden_of(g[1])}
            self.assertTrue(hidden.issuperset("戊己"))

    def test_overlap_groups(self):
        self.assertEqual(self.data["筛选"], {"原局": 719, "假设生日时刻": 4771, "亥或卯运": 14994})
        groups = self.data["分组"]
        for name, n, seg, full in (
            ("全部", 719, 13758, 11260), ("亥运卯年", 719, 7491, 6168), ("卯运亥年", 719, 6267, 5092),
            ("无甲乙透", 703, 8855, 7212), ("木局三支受冲", 507, 9403, 7697),
            ("无甲乙透且木局三支无冲", 212, 2705, 2202), ("无甲乙透且六支无冲", 124, 1603, 1310),
            ("无甲乙戊己透且六支无冲", 121, 890, 716), ("再排天干五合地支六合", 3, 10, 6),
        ):
            r = groups[name]
            self.assertEqual((r["原局数"], r["相交段"], r["整年"]), (n, seg, full), name)

    def test_independent_calendar(self):
        witness = self.data["最严组最长交集"]
        self.assertEqual((witness["日期"], witness["时"], witness["立春年"]), ("1247-07-12", 8, 1287))
        for birth, hour, y in (((1247, 7, 12), 8, 1287), ((1040, 7, 17), 8, 1087)):
            v = cal.pillars_from_datetime(*birth, hour)
            step = dayun.dayun_full(v, *birth, hour, 0, "M")["steps"][3]
            part, = [r for r in experimental_r44.intersecting_years(v["jd_birth"], step) if r["公历年"] == y]
            actual, = audit._events(v["jd_birth"], step)
            self.assertEqual(actual[:2], (y, part["流年"]))
            self.assertAlmostEqual(actual[2], part["交集天数"])
            self.assertEqual(actual[3], y == 1287)
            if y == 1287:
                p = [v[k + "_gz"] for k in ("year", "month", "day", "hour")]
                self.assertEqual((witness["四柱"], witness["大运"], witness["流年"]), (p, step, "丁亥"))
                self.assertAlmostEqual(witness["天数"], actual[2], places=5)
                chart = paipan.build_chart_from_pillars(p)
                self.assertFalse(heju.detect_liuchong(chart, ["卯", "亥"]))
                self.assertTrue(heju.detect_sanhe(chart, ["卯", "亥"])[0]["旧无冲口径"])

    def test_chou_month_before_calendar_switch(self):
        p = ("辛巳", "辛丑", "壬辰", "丁未")
        b, h, ctx = next(row for row in audit._births(p) if row[0][0] == 1582)
        self.assertEqual((b, h), ((1582, 1, 6), 14))
        direct = cal.pillars_from_datetime(*b, h)
        self.assertEqual(tuple(direct[k + "_gz"] for k in ("year", "month", "day", "hour")), p)
        self.assertAlmostEqual(direct["jd_birth"], ctx["jd_birth"])
