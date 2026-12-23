"""A602 组合枚举、逐位置制杀与跨模型对照。"""
import json
import unittest

from yuanhai.engine import experimental_r44 as r44
from yuanhai.tools import r45_worlds as audit
from yuanhai.tools.r9_external_strength import calendar_consistent


class TestA602Worlds(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit.run()

    def test_funnel_and_positions(self):
        self.assertEqual(self.data["枚举"], {
            "遁法组合": 518400, "时干七杀": 51840, "杀仅见于时柱": 19155,
            "时干独杀": 15344, "年月时各有食伤": 3353, "三处且同类透引": 1942,
            "三处且恰三食伤": 701, "恰三且同类透引": 270,
        })
        seen = set()
        for p in audit.eligible():
            self.assertNotIn(p, seen)
            seen.add(p)
            self.assertTrue(calendar_consistent(p))
            edges = r44.inspect(p)["制杀接入"]
            self.assertEqual(len(edges["同类透引"]), 3)
            self.assertEqual({src[0] for src, _ in edges["同类透引"]}, set("年月时"))
            self.assertEqual({dst for _, dst in edges["同类透引"]}, {"时透干" + p[3][0]})
            self.assertFalse(any(src.startswith("时") for src, _ in edges["整组分层"]))
        self.assertEqual(len(seen), 270)

    def test_worlds(self):
        self.assertEqual(json.loads(json.dumps(self.data)), self.data)
        self.assertEqual(self.data["分歧"], {"G17": 0, "Q1": 0, "Q2": 162, "Q3": 0})
        groups = self.data["分组"]
        for group in groups.values():
            self.assertEqual(group["G17"], {"旺": 98, "弱": 22, "欠定": 150})
            self.assertEqual(group["旺盘程度"]["Q1"], {"太过": 98})
            self.assertEqual(group["旺盘程度"]["Q3"], {"太过": 48, "欠定": 50})
        self.assertEqual(groups["H11"]["旺盘程度"]["Q2"], {"太过": 56, "得宜": 42})
        self.assertEqual(groups["H13"]["旺盘程度"]["Q2"], {"太过": 48, "得宜": 2, "欠定": 48})

    def test_witness(self):
        row = self.data["见证"]
        self.assertEqual(row["四柱"], ["癸酉", "壬戌", "庚戌", "丙子"])
        self.assertFalse(row["组内枭印压力"] or row["合杀另路"])
        self.assertEqual((len(row["整组分层"]), len(row["同类透引"])), (2, 3))
        for model in row["模型"].values():
            self.assertEqual((model["G17"], model["Q3"], model["Q3区间"]), ("旺", "太过", [3, 3]))
