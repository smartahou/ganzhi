"""数字锚点与不定读法隔离。"""
import json
import unittest

from yuanhai.tools import r46_count


class TestCountReadings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = r46_count.run()

    def test_named_stems(self):
        data = self.result
        self.assertEqual(json.loads(json.dumps(data)), data)
        rows = {r["行"]: r for r in data["干名"]}
        self.assertEqual({k: r["明数"] for k, r in rows.items()},
                         {"A401": 3, "A612": 2, "A710": 3, "A758": 2})
        self.assertEqual(rows["A612"]["实算"], {
            "只计明干": 2, "明干本气逐枚": 2, "明干本气按柱": 2,
            "透藏逐枚": 5, "透藏按柱": 3, "同干归一": 1})
        self.assertEqual(rows["A710"]["项目十神"], "偏印")
        self.assertEqual(rows["A758"]["柱"][-2:], ["辛亥", "辛酉"])
        self.assertEqual(rows["A758"]["实算"]["透藏逐枚"], 3)
        for key, n in (("原局干名两例吻合", 2), ("扩至四例吻合", 4)):
            self.assertEqual({k for k, v in data[key].items() if v == n}, {"只计明干", "明干本气按柱"})
            self.assertEqual(data[key]["透藏逐枚"], 0)

    def test_named_branches(self):
        a, b = self.result["支名"]
        self.assertEqual(a["明数"], {"申": 3, "酉": 1})
        self.assertEqual(b["明数"], {"子": 2})
        self.assertEqual(self.result["支名两例吻合"], {"支按位置": 2, "同支归一": 0})

    def test_non_numeric_scopes(self):
        rows = {r["例"]: r["实算"] for r in self.result["未计分"]}
        self.assertEqual(rows["A712"]["只计明干"], 0)
        self.assertEqual(rows["A712"]["透藏逐枚"], 1)
        self.assertEqual(rows["R12D-01"]["透藏逐枚"], 2)
        panel = self.result["一位专篇未计分"]
        self.assertEqual(len(panel["逐例"]), 6)
        keep = panel["只一杀的模型入选数"]
        self.assertEqual((keep["只计明干"], keep["明干本气按柱"], keep["透藏逐枚"]), (5, 3, 2))
