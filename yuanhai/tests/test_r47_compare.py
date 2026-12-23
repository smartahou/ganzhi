"""R47 分开检查兼合、组内存在与制伏程度。"""
import json
import unittest

from yuanhai.tools import r47_compare


class TestR47Compare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = r47_compare.run()

    def test_one_to_many(self):
        row = self.data["S8"]
        self.assertEqual(row["R47双透单源容量下限"], 2)
        self.assertEqual(len(row["R45遍制目标"]), 3)
        self.assertEqual(row["R45合杀"], row["R47合克同对"])
        for m, w in row["R13合杀"].items():
            self.assertEqual(w["至少一丁被合"], "蕴含")
            self.assertEqual(w["逐边未决"], 0 if m == "J1" else 2)
            self.assertEqual(w["同时合两透丁强读"], "相容" if m == "J1" else "冲突")

    def test_degree_and_bound(self):
        a, b = (self.data["程度"][k] for k in ("R11U-05", "R47-02"))
        self.assertEqual(self.data["阈值反证"]["每世界参数组"], 36)
        self.assertEqual(self.data["阈值反证"]["最小阈值倍数"], 2)
        for w in ("H11", "H13"):
            self.assertEqual(a["R13"][w]["Q3范围"], [1.5, 6.0])
            self.assertEqual(a["R13"][w]["评价"]["Q3"], "欠定")
            self.assertEqual(a["R13"][w]["逐参数"]["太过"], 28)
            self.assertEqual(b["R13"][w]["Q3范围"], [2.125, 5.0])
            self.assertEqual(b["R13"][w]["逐参数"], {"太过": 36})
            self.assertEqual(set(b["R13"][w]["评价"].values()), {"冲突"})

    def test_group_criteria(self):
        a, b = (self.data["程度"][k] for k in ("R11U-05", "R47-02"))
        for row in (a, b):
            self.assertEqual(len(row["明制"]), 3)
            self.assertEqual(row["杀"], ["月本气庚"])
            self.assertEqual(row["受冲支"], ["寅"])
        self.assertEqual(set(b["R45评价"].values()), {"欠定"})
        self.assertEqual([k for k, v in a["R46火局条件"].items() if v != b["R46火局条件"][k]], ["三支齐"])
        self.assertEqual((a["R47试判"], b["R47试判"]), ("过制候选", "不敌月杀候选"))

    def test_old_panel(self):
        self.assertEqual(self.data, json.loads(json.dumps(self.data)))
        panel = self.data["旧盘"]
        self.assertEqual(panel["去重盘数"], 118)
        self.assertEqual(panel["双透一对一不足"], 0)
        self.assertEqual(panel["试判分布"], {"欠定": 117, "过制候选": 1})
        self.assertEqual(panel["原局同盘"], {"S8": False, "R11U-05": True, "R47-02": False})
