"""A602 原局与 A547 入运后逐参数等值检验。"""
import json
import unittest

from yuanhai.tools import r45_match as audit


class TestMatchedControl(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit.run()

    def test_funnel(self):
        self.assertEqual(json.loads(json.dumps(self.data)), self.data)
        self.assertEqual(self.data["单柱替换十二运"],
                         {"可达": 458, "双旺": 285, "全同": 57, "原两制运后三制": 46})
        self.assertEqual(self.data["筛选"], {"A双旺": 98, "B双旺且有合格运": 422,
                                        "B合格阶段": 881, "存在同分A的阶段": 147})
        for key, pairs, same in (("全体", 859, 303), ("仅B及运无明印无合杀", 170, 76),
                                 ("双方无明印无合杀", 82, 49)):
            self.assertEqual(self.data["配对"][key], {
                "对数": pairs, "同日干": same, "同年月日柱": 10, "同年月日柱且全判太过": 5})

    def test_same_day(self):
        row = self.data["见证"]
        pa, pb = (tuple(row[k]["四柱"]) for k in ("A", "B"))
        self.assertEqual(pa, ("癸酉", "庚申", "庚戌", "丙子"))
        self.assertEqual(pb, pa[:3] + ("丙戌",))
        self.assertIn(pa, audit.a.eligible())
        self.assertIn("壬戌", next(seq for p, seq in audit._candidates() if p == pb))
        step = row["B假设女顺排第二运"]
        self.assertEqual((step["index"], step["ganzhi"], step["start_age"]), (2, "壬戌", 15.953))
        self.assertEqual([len(row[k]["制杀"]) for k in ("A", "B", "B加运")], [3, 2, 3])
        self.assertIn(["大运透干壬", "时透干丙"], row["B加运"]["制杀"])

    def test_split_visible_and_hidden(self):
        rows = self.data["可见度消融"]
        self.assertEqual(rows["运干明制"]["全体"]["加明制数仍同"], 4)
        self.assertEqual(rows["运干明制"]["双方无明印无合杀"]["加明制数仍同"], 0)
        hidden = rows["仅运支藏制"]
        self.assertEqual(hidden["双方无明印无合杀且全部相同的运制位置"], {"本气": 12, "中气": 16, "余气": 16})
        row = hidden["本气见证"]
        self.assertEqual(row["A"][1:], row["B"][1:])
        self.assertEqual(row["A"][0], row["B大运"]["ganzhi"])
        self.assertEqual(row["相同载体"].count(["伤官", "丙", "本气"]), 2)

    def test_equal_grid(self):
        row = self.data["见证"]
        self.assertEqual(row["逐参数核验数"], 36)
        self.assertEqual(row["比例范围"], [2.25, 4.5])
        for world in ("H11", "H13"):
            self.assertEqual(row["B"][world], {"Q1": "得宜", "Q2": "得宜", "Q3": "欠定"})
            self.assertEqual(row["A"][world], row["B加运"][world])
            self.assertEqual(set(row["A"][world].values()), {"太过"})
