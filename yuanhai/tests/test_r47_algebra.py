"""十干合克、阴日自合排除及明干位置上限。"""
import json
import unittest

from yuanhai.engine import shishen
from yuanhai.tools import r47_algebra as audit
from yuanhai.tools.r9_external_strength import calendar_consistent


class TestAlgebra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = audit.run()
        cls.scan = cls.data["明干穷举"]

    def test_ten_stems(self):
        self.assertEqual(json.loads(json.dumps(self.data)), self.data)
        self.assertEqual(set(self.data["十干"]), set(shishen.GAN))
        for dm, row in self.data["十干"].items():
            yang = dm in shishen.YANG
            self.assertEqual(row["合官干十神"], "食神" if yang else "比肩")
            self.assertEqual(row["合杀干十神"], "劫财" if yang else "伤官")
            self.assertEqual(row["食神合干十神"], "正官" if yang else "正印")
            self.assertEqual(row["日主合官"], not yang)
            self.assertEqual(row["合官亦克官"], yang)
            self.assertEqual(row["合杀亦克杀"], not yang)
            self.assertFalse(row["合杀干与食神同字"])
            self.assertEqual(set(row["克官干"]), {row["食神"], row["伤官"]})
            self.assertEqual(row["克官干"], row["克杀干"])

    def test_mixed(self):
        total = self.scan["全体"]
        self.assertEqual((total["组合"], total["官杀明混"]), (518400, 28080))
        self.assertEqual(total["第三干合"], {"仅合官": 3132, "仅合杀": 3132, "两者": 0, "皆无": 21816})
        self.assertEqual(total["第三干五行克"], {"仅克官": 0, "仅克杀": 0, "两者": 6264, "皆无": 21816})
        self.assertEqual(total["第三干可合亦克"], 3132)
        self.assertEqual(total["第三干重见官杀"], 3024)
        self.assertEqual(self.scan["阳"]["第三干合"], self.scan["阳"]["若误并日主"])
        self.assertEqual(self.scan["阴"]["第三干合"], {"仅合官": 1548, "仅合杀": 1548, "两者": 0, "皆无": 10944})
        self.assertEqual(self.scan["阴"]["若误并日主"]["两者"], 1548)

    def test_separate_occurrences(self):
        ex = self.scan["合成见证"]
        self.assertTrue(all(calendar_consistent(p) for p in ex.values()))
        for key, extra in (("阴仅合官", True), ("阴皆无", False)):
            p = ex[key]
            self.assertEqual(sum(g[0] == p[2][0] for g in p), 2 if extra else 1)
        for sign in ("阴", "阳"):
            p = ex["三者同透" + sign]
            t = self.data["十干"][p[2][0]]
            self.assertEqual({p[i][0] for i in (0, 1, 3)}, {t["七杀"], t["食神"], t["合杀干"]})

    def test_source_scope(self):
        anchors = self.data["原文"]
        for line in ("A586", "A608", "A612", "A752", "A3015", "A3017"):
            self.assertIs(anchors[line]["结构核对"], True)
        self.assertEqual(anchors["A3029"]["结构核对"]["同一干兼食神及合杀的日干数"], 0)
        self.assertEqual(self.scan["全体"]["杀合杀干食神同透"], 3168)
        self.assertEqual(self.scan["全体"]["三者同透且明混"], 0)
