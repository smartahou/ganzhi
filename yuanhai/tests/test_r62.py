"""R62 预定判据、时点、书载和史日分开核对。"""
import unittest

from yuanhai.engine import appointment as app
from yuanhai.tools import r62_check as audit, r62_freeze
from yuanhai.tools.r55_freeze import read


class AppointmentStudy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = audit.run()
        cls.panel = read("r62_panel.json")
        cls.frozen = read("r62_frozen.json")
        cls.p = cls.result["另按实录时支"]["康熙"]["四柱"]

    def test_artifacts(self):
        self.assertEqual(self.result, read("r62_results.json"))
        self.assertEqual(r62_freeze.scan(self.panel), self.frozen)
        self.assertEqual(len(self.panel), 14)
        self.assertEqual(self.frozen["邵五"], [])
        self.assertEqual(self.frozen["陆82"], [])

    def test_requires_year(self):
        for y in (None, "", "甲丑"):
            with self.assertRaises(ValueError):
                app.marks(self.p, y)

    def test_no_edge_within_year_or_fixed_only(self):
        # 戊日，甲午年甲为偏官，午本气丁印。不能让单柱自成一对。
        p = ["戊辰", "戊辰", "戊辰", "戊辰"]
        self.assertFalse(app.marks(p, "甲午")["官印"])
        self.assertTrue(app.marks(p, "甲午", "丁巳")["官印"])
        self.assertFalse(app.marks(self.p, "戊辰")["官印"])

    def test_no_double_vote_or_exclusion(self):
        marks = app.marks(self.p, "辛丑")
        self.assertEqual(marks["制杀"], [["流年透干辛伤官", "年透干甲偏官"]])
        self.assertIsNone(app.select({1: marks, 2: marks}, "制杀"))
        self.assertIsNone(app.select({1: marks, 2: marks}, "官印"))
        self.assertEqual(app.select({1: marks, 2: app.marks(self.p, "丁未")}, "官印"), 2)

    def test_all_hours_and_two_birth_readings(self):
        s = self.result["双年"]
        self.assertEqual(len(s), 5)
        self.assertEqual(len(s["光绪"]["逐时"]), 2)
        for case in s.values():
            for version in case["逐时"]:
                self.assertEqual("".join(x[1] for x in version["时柱"]), audit.cal.ZHI)
                self.assertEqual(len(version["主运"]), 12)
                self.assertEqual(len(version["加运邻年"]["名位"]), 12)
        self.assertEqual(s["光绪"]["一致性"]["加运"]["主事"], "不齐")
        self.assertEqual(s["顺治"]["一致性"]["加运邻年"]["主事"], "是")

    def test_kangxi_is_a_failure_even_with_known_hour(self):
        self.assertEqual(self.p, ["甲午", "戊辰", "戊申", "丁巳"])
        s = self.result["双年"]["康熙"]["逐时"][0]
        for job in ("名位", "主事"):
            for mode in ("加运", "不加运"):
                self.assertEqual(s[mode][job], "反"*12)
        k = self.result["另按实录时支"]["康熙"]["节点"]
        self.assertEqual([x["年"] for x in k], [1661, 1667, 1669])
        self.assertEqual(k[0]["信号"], k[2]["信号"])
        self.assertEqual(k[1]["整运重见原支"], k[2]["整运重见原支"])

    def test_echo_is_not_a_year_choice(self):
        first, second = self.result["康熙书载后半运"]
        self.assertEqual(first["重见"][0]["禄主"], ["月戊", "日戊"])
        self.assertEqual(second["重见"][0]["上坐"], "偏官")
        self.assertEqual(first["对应立春年"], list(range(1659, 1664)))
        self.assertEqual(second["对应立春年"], list(range(1669, 1674)))

    def test_dates_before_lichun_and_records(self):
        d = self.result["史日"]
        self.assertEqual((d["顺治亲政"]["日"], d["顺治亲政"]["年"]), ("庚申", "庚寅"))
        self.assertEqual(d["同治亲政"]["农历"], [1873, 1, 26])
        self.assertEqual(d["光绪入继"]["年"], "甲戌")
        self.assertEqual(d["光绪登极"]["年"], "乙亥")
        self.assertEqual(d["光绪亲政"]["日"], "癸卯")
        self.assertEqual(d["陆138辞职"]["年"], "丙寅")
        self.assertEqual(self.frozen["陆138"][-1]["流年"], "丁卯")
        self.assertEqual(self.result["邵三按阳男顺排虚61小运"], "己未")

    def test_xu_counterfactual(self):
        for p in self.result["李汉魂转录核查"]:
            rows = self.frozen["徐"+p[-1]]
            self.assertEqual(bool(rows[0]["不加运"]["制杀"]), p[-1] == "庚午")
            self.assertEqual(rows[1]["流年"], self.result["史日"]["徐注任命"]["年"])
            self.assertFalse(any(rows[1]["不加运"].values()))
