"""R61　区分书中题面、历算、检索重合和已有模型的覆盖范围。"""
import json
import unittest

from yuanhai.engine import calendar as cal, dayun
from yuanhai.tools import r61_yue as study


class YueStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = study.run()
        cls.p = ["癸未", "乙卯", "甲子", "己巳"]

    def test_full_replay(self):
        self.assertEqual(self.r, json.loads((study.DOCS / "r61_results.json").read_bytes()))

    def test_named_source_is_not_blind(self):
        self.assertEqual(study.named_overlap(self.p), [{"篇": "YH-P-026", "原文序": 12, "署名": "岳飞"}])
        self.assertFalse(study.named_overlap(self.p[:3] + ["庚午"]))

    def test_positions_are_not_independent_votes(self):
        pos = study.positions(self.p)
        self.assertEqual(pos["将星"], ["年取月"])
        self.assertEqual(pos["将刃同位"], ["月"])
        self.assertEqual(pos["驿马"], ["年取时"])
        self.assertFalse(pos["时马且剑锋金日"])
        self.assertFalse(pos["时马且寅"])
        short = study.positions(self.p[:3])
        self.assertEqual(short["将刃同位"], ["月"])
        self.assertIsNone(short["时马"])
        self.assertFalse(study.positions(self.p[:3]+["庚午"])["时马"])

    def test_same_rule_on_entire_section(self):
        rows = self.r["各盘位置"]
        self.assertEqual(len(rows), 8)
        self.assertEqual({i for i, x in rows.items() if x["时马"]}, {"首例", "官一", "官五"})
        self.assertEqual(rows["官五"]["驿马"], ["年取日", "年取时", "日取年"])
        self.assertFalse(rows["官四"]["驿马"])
        self.assertFalse(any(x["时马且剑锋金日"] for x in rows.values()))

    def test_cycle_pairing_is_arithmetic(self):
        years = dayun.dayun_sequence("壬午", True, 60)
        minors = dayun.dayun_sequence("己巳", False, 60)
        self.assertEqual(years[0], self.p[0])
        self.assertEqual(minors[0], "戊辰")
        self.assertEqual((years[38], minors[38]), ("辛酉", "庚寅"))
        self.assertTrue(all((a[0] == "辛") == (b[0] == "庚") for a, b in zip(years, minors)))
        ages = self.r["逐岁"]["虚岁"]
        self.assertEqual(ages["流年辛"], ages["流年辛且小运庚"])
        self.assertEqual(ages["运岁两辛"], ages["运岁两辛且小运庚"])

    def test_selectivity_and_split_years(self):
        ages = self.r["逐岁"]["虚岁"]
        self.assertEqual(ages["年支冲卯"], [3, 15, 27, 39, 51])
        self.assertEqual(ages["运补三合且年冲卯"], [39])
        self.assertEqual(ages["任一运段与流年两辛且小运庚"], [39, 49])
        self.assertEqual(ages["再限年酉时藏庚"], [39])
        self.assertEqual(len(ages["有大运"]), 52)
        self.assertEqual(len(ages["R17方向含凶"]), 44)

    def test_era_changes_luck(self):
        eras = {r["日期"][0]: r for r in self.r["同盘候选"]}
        self.assertEqual(len(eras), 10)
        self.assertEqual(sum(r["合冲取主运"] == [39] for r in eras.values()), 7)
        self.assertEqual(eras[1103]["虚39岁交集"], ["壬子", "辛亥"])
        self.assertEqual(eras[1583]["虚39岁交集"], ["壬子"])
        self.assertEqual(eras[1823]["合冲取任意交集"], [51])
        self.assertEqual(eras[1943]["合冲取主运"], [39])

    def test_history_alignment_is_conditional(self):
        self.assertEqual(self.r["家传年月日核算"]["农历"], [1103, 2, 15])
        h = self.r["史日与交运"]
        rows = h["史日复排"]
        self.assertEqual([r["年"] for r in rows], ["辛酉"] * 5)
        self.assertEqual(rows[-1]["农历月日"], [12, 29])
        self.assertEqual(rows[-1]["儒略历"], [1142, 1, 27])
        self.assertEqual(rows[-1]["推算格里历"], [1142, 2, 3])
        jd = [cal.jdn_from_gregorian(*r["推算格里历"]) for r in rows]
        self.assertEqual(jd[1]-jd[0], 3)
        for s in h["巳时三点"]:
            self.assertLess(s["第四步起日"], rows[0]["推算格里历"])
            self.assertEqual([x["大运"] for x in s["运段"]], ["壬子", "辛亥"])
