"""用干支合法性、独立计数和历日复排核查甲日乙木局的边界。"""
import json
import unittest
from datetime import date

from yuanhai.engine import calendar, dayun, experimental_r44
from yuanhai.tools import r46_kin as kin
from yuanhai.tools.r9_external_strength import calendar_consistent


class TestKin(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = kin.run()

    def test_text_and_complete_space(self):
        self.assertEqual(json.loads(json.dumps(self.data)), self.data)
        self.assertEqual(set(self.data["文本"]), {"A586", "A752", "A758", "A896", "A933", "A943", "A954"})
        self.assertIn("亥卯未", self.data["文本"]["A954"][1])
        rows = set(kin._charts())
        self.assertEqual(len(rows), 51840)
        self.assertTrue(all(p[2][0] == "甲" and calendar_consistent(p) for p in rows))
        full = [p for p in rows if kin.WOOD <= {g[1] for g in p}]
        self.assertEqual(len(full), 180)
        for p in full:
            self.assertEqual({p[i][1] for i in (0, 1, 3)}, kin.WOOD)
            n, cols, visible, yi, fire = kin._geng(p)
            self.assertEqual((n, cols, visible), (int(p[2] == "甲申"), int(p[2] == "甲申"), 0))
            self.assertTrue(yi >= 2 and fire >= 1)

    def test_relaxations_are_separate(self):
        rows = self.data["原局"]
        self.assertEqual(rows["亥卯未全"]["一庚"], 30)
        self.assertEqual(rows["亥卯未全"]["至少两庚"], 0)
        self.assertEqual(rows["寅卯辰全"]["至少两庚"], 43)
        self.assertEqual(rows["带卯且仅两支"]["至少两庚"], 220)
        self.assertEqual(rows["卯月"]["至少两庚"], 585)
        self.assertEqual(self.data["亥卯未全且混计庚辛至少两枚"], 50)

    def test_one_luck_upper_bounds(self):
        d = self.data["原局加一运"]
        self.assertEqual(self.data["顺逆各十二运阶段"], 1244160)
        self.assertEqual(d["亥卯未全阶段"], 180*24 + 2*sum(
            len(kin.WOOD - {g[1] for g in p}) == 1 for p in kin._charts()))
        self.assertEqual((d["至少两庚"], d["至少两柱有庚"], d["至少两透庚"]), (900, 720, 0))
        self.assertEqual((d["庚数上限"], d["庚多于乙"], d["庚多于乙丙丁合计"]), (3, 19, 0))
        self.assertEqual(self.data["甲日亥卯未全所需最少新增柱数"], {"至少两庚": 1, "至少两柱有庚": 1, "至少两透庚": 2})

    def test_partial_hour_and_dates(self):
        v = self.data["A752缺时"]
        self.assertEqual(len(v["逐时"]), 12)
        self.assertTrue(all(x["庚"] >= 2 and x["缺支"] for x in v["逐时"]))
        self.assertEqual(sum(x["含庚柱"] >= 2 for x in v["逐时"]), 3)
        self.assertEqual({x["时柱"] for x in v["逐时"] if x["明庚"] == 2}, {"庚午"})
        self.assertEqual(len(v["一运补局"]), 4)
        self.assertEqual({x["四柱"][3] for x in v["一运补局"] if x["运支南方"]}, {"乙亥"})
        self.assertTrue(all(x["含庚柱"] == 1 for x in v["一运补局"]))
        y = v["原局两透庚又逢南方运且流年补齐见证"]
        self.assertEqual([(r["方向"], r["运柱"], r["流年"]) for r in y], [("顺", "癸未", "己亥"), ("逆", "辛未", "丁亥")])
        for r in list(self.data["首运见证"].values()) + v["一运补局"] + y:
            b = date.fromisoformat(r["假设生日"])
            args = (b.year, b.month, b.day, r["时"], 0)
            c = calendar.pillars_from_datetime(*args)
            p = [c[k + "_gz"] for k in ("year", "month", "day", "hour")]
            self.assertEqual(p, r["四柱"])
            sex = "M" if r["性别假设"] == "男" else "F"
            step = dayun.dayun_full(c, *args, sex, r["运步"])["steps"][-1]
            self.assertEqual(step["ganzhi"], r["运柱"])
            if "流年" in r:
                part, = [a for a in experimental_r44.intersecting_years(c["jd_birth"], step)
                         if a["公历年"] == r["年"]]
                self.assertEqual(part["流年"], r["流年"])
                self.assertEqual(round(part["交集天数"], 3), r["相交天数"])
            all_gz = p + [r["运柱"]] + ([r["流年"]] if "流年" in r else [])
            self.assertTrue(kin.WOOD <= {g[1] for g in all_gz})
            self.assertGreaterEqual(kin._geng(all_gz)[0], 2)
