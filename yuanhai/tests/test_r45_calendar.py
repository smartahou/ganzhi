"""评注的运支歧义、同名流年跨甲子及交运年边界。"""
import json
import unittest

from yuanhai.tools import r45_calendar


class TestControlCalendar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = r45_calendar.run()

    def test_sources_do_not_invent_a_year(self):
        cases = self.data["cases"]
        self.assertEqual(set(cases), {"R11U-05", "R10S-02", "R10S-04"})
        self.assertEqual(cases["R11U-05"]["luck"], "寅")
        self.assertEqual(cases["R11U-05"]["year"], "丙戌")
        self.assertEqual(json.loads(json.dumps(self.data)), self.data)

    def _worlds(self, case):
        if not self.data["available"]:
            self.skipTest("具体历日依赖 sxtwl")
        return self.data["cases"][case]["worlds"]

    def test_branch_only_keeps_two_distinct_luck_pillars(self):
        worlds = self._worlds("R11U-05")
        self.assertEqual(set(worlds), {"顺", "逆"})
        for direction, pillar in (("顺", "壬寅"), ("逆", "庚寅")):
            w = worlds[direction]
            self.assertEqual((w["pillar"], w["step"]), (pillar, 6))
            self.assertEqual([r["event_year"] - int(r["birth"][:4]) for r in w["rows"]], [60] * 7)
            self.assertEqual(sum(r["full_year"] for r in w["rows"]), 6)

    def test_same_birth_year_can_overlap_different_parts_of_the_target_year(self):
        worlds = self._worlds("R11U-05")
        # 0866 年生，顺排 60.013 岁入寅运，逆排 60.267 岁出寅运。
        for direction, days in (("顺", 174), ("逆", 284)):
            row, = [r for r in worlds[direction]["rows"] if not r["full_year"]]
            self.assertEqual((row["birth"], row["event_year"]), ("0866-08-09", 926))
            self.assertAlmostEqual(row["days"], days, delta=1)

    def test_exact_pillars_limit_direction_and_keep_partial_transition(self):
        two = self._worlds("R10S-02")
        four = self._worlds("R10S-04")
        self.assertEqual(list(two), ["逆"])
        self.assertEqual(list(four), ["顺"])
        for world, luck, step, birth, year in (
            (two["逆"], "丁丑", 4, "1345-05-11", 1382),
            (four["顺"], "甲戌", 2, "1364-08-20", 1384),
        ):
            self.assertEqual((world["pillar"], world["step"]), (luck, step))
            row, = [r for r in world["rows"] if r["birth"] == birth]
            self.assertEqual(row["event_year"], year)
            self.assertTrue(row["full_year"])
        row, = [r for r in two["逆"]["rows"] if r["birth"] == "1525-05-28"]
        self.assertFalse(row["full_year"])
        self.assertAlmostEqual(row["days"], 155, delta=1)

    def test_incompatible_year_leaves_zero_overlap_witnesses(self):
        if not self.data["available"]:
            self.skipTest("具体历日依赖 sxtwl")
        # 甲辰后30年甲戌，与第二运同名，却在甲子流年之后十年，已出第二运。
        case = dict(self.data["cases"]["R10S-04"], year="甲戌")
        rows = r45_calendar._windows(case)["顺"]["rows"]
        self.assertEqual([(r["event_year"], r["days"], r["full_year"]) for r in rows],
                         [(None, 0, False)] * 7)
