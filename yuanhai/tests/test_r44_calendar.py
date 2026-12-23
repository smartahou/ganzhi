"""A460 时序相交和两种岁首的回归。"""
import json
import unittest

from yuanhai.tools import r44_calendar as audit


class TestA460Calendar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit.run()

    def test_anchor(self):
        self.assertEqual(self.data["source_id"], "YH-007-P038")
        self.assertEqual(self.data["pillars"], ["戊子", "丁巳", "甲辰", "丙寅"])
        self.assertEqual(json.loads(json.dumps(self.data)), self.data)
        if not self.data["available"]:
            self.assertEqual(self.data["by_time"], {})

    def test_partial_years_must_not_be_dropped(self):
        if not self.data["available"]:
            self.skipTest("具体时刻依赖 sxtwl")
        from yuanhai.engine import calendar as cal, dayun, experimental_r44
        ctx = cal.pillars_from_datetime(928, 5, 26, 4)
        step = dayun.dayun_full(ctx, 928, 5, 26, 4, 0, "M", 6)["steps"][-1]
        seq = experimental_r44.intersecting_years(ctx["jd_birth"], step)
        self.assertEqual(len(seq), 11)
        self.assertEqual([r["流年"] for r in seq if r["流年"][0] == "壬"], ["壬午", "壬辰"])
        self.assertAlmostEqual(sum(r["交集天数"] for r in seq), 3652.422, places=6)
        self.assertTrue(all(a["终点"] == b["起点"] for a, b in zip(seq, seq[1:])))
        self.assertAlmostEqual(seq[-1]["交集天数"], 41.703, places=3)

    def test_exact_boundary_is_half_open(self):
        if not self.data["available"]:
            self.skipTest("具体时刻依赖 sxtwl")
        from yuanhai.engine import calendar as cal, experimental_r44
        start = cal._lichun_jd_of_year(1999)
        end = cal._lichun_jd_of_year(2000)
        rows = experimental_r44.intersecting_years(start, {"start_age": 0, "end_age": 1}, end - start)
        self.assertEqual([r["公历年"] for r in rows], [1999])

    def test_year_intersection_recomputes_each_luck_period(self):
        if not self.data["available"]:
            self.skipTest("具体时刻依赖 sxtwl")
        from yuanhai.server import present_payload
        p = present_payload({"date": "0928-05-26", "time": "04:00", "liunian_year": 992})
        self.assertNotIn("annual_segments", p["report"])
        split = p["presentation"]["annual_segments"]
        first, second = split["运段"]
        self.assertEqual([first["大运"], second["大运"]], ["癸亥", "甲子"])
        self.assertEqual(first["交集天数"], second["距立春天数"])
        self.assertEqual(first["交集天数"], 41.703)
        self.assertIn("藏枭岁透遇明食", first["岁干机制"])
        self.assertNotIn("藏枭岁透遇明食", second["岁干机制"])
        self.assertEqual(split["已排运限外天数"], 0)
        self.assertEqual(p["presentation"]["dayun_gz"], "甲子")
        override = present_payload({"date": "0928-05-26", "time": "04:00", "liunian_year": 992,
                                    "dayun_index": 5})
        self.assertEqual(override["presentation"]["dayun_gz"], "癸亥")

    def test_before_first_step_does_not_assign_a_fictitious_luck_period(self):
        if not self.data["available"]:
            self.skipTest("具体时刻依赖 sxtwl")
        from yuanhai.server import present_payload
        p = present_payload({"date": "1990-05-20", "time": "12:00", "liunian_year": 1991})
        split = p["presentation"]["annual_segments"]
        self.assertFalse(split["运段"])
        self.assertGreater(split["已排运限外天数"], 365)
        self.assertIsNone(p["presentation"]["dayun_gz"])

    def test_readings(self):
        if not self.data["available"]:
            self.skipTest("具体时刻依赖 sxtwl")
        self.assertEqual(len(self.data["rows"]), 6)
        for clock in ("03:00", "04:00", "04:59"):
            result = self.data["by_time"][clock]
            self.assertEqual(result["enter_59"], ["0988-05-11", "1228-05-13"])
            self.assertEqual(len(result["present_59"]), 6)
            self.assertEqual(result["joint_65"], ["0928-05-26", "0988-05-11", "1228-05-13", "1468-05-15"])
            self.assertEqual(result["lunar"]["late"], ["0928-05-26", "1408-05-30"])
            for key in ("lunar", "solar_civil", "solar_elapsed"):
                self.assertEqual(result[key]["enter_59"], [])
                self.assertEqual(result[key]["present_59"], [] if key == "solar_elapsed" else ["0928-05-26"])

    def test_new_year_and_hour(self):
        if not self.data["available"]:
            self.skipTest("具体时刻依赖 sxtwl")
        from yuanhai.engine import calendar as cal
        # 1047 元旦后但正月初一前入运，按年号相减会错一岁。
        rows = {r["birth"]: r for r in self.data["rows"]}
        entry = rows["0988-05-11"]["samples"]["04:00"]
        self.assertEqual(entry["entry"], "1047-01-02")
        self.assertTrue(entry["enter_59"])
        self.assertEqual(audit._new_year(1047), cal.jdn_from_gregorian(1047, 2, 4) - 0.5)
        early = rows["0928-05-26"]
        self.assertEqual((early["lunar_day"], early["solar_day"]), (29, 21))
        samples = early["samples"]
        self.assertTrue(19.99 < samples["04:59"]["since_lixia"] < 20)
        self.assertAlmostEqual(samples["04:00"]["renchen_days"], 41.703, places=2)
        for clock, days in zip(audit.TIMES, (38.978, 33.906, 29.199)):
            self.assertAlmostEqual(samples[clock]["joint_days"], days, places=2)
