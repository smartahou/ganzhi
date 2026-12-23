"""检查两批预测保持原样，计分按盘，不按运数。"""
import json
import unittest

from yuanhai.tools import r50_audit as audit, r50_freeze as first, r50_retest as second


class TestPairedPeriods(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = audit.run()

    def test_replay(self):
        self.assertEqual(self.result, json.loads(audit.OUT.read_bytes()))
        all_p = set()
        for key, path in (("运序检验", first.OUT), ("复试", second.OUT)):
            group = self.result[key]
            examples = json.loads(path.read_bytes())["预判"]
            n = group["总体"]["盘"]
            self.assertEqual(len(group["排除"]) + n, len(examples))
            for row in examples:
                p = tuple(row["四柱"])
                self.assertNotIn(p, all_p)
                all_p.add(p)
                self.assertEqual(len(row["预判"]), 24)
            for triple in group["总体"]["同冲弃"].values():
                self.assertEqual(sum(triple), n)
            self.assertEqual(group["优运在前"]["盘"] + group["优运在后"]["盘"], n)

    def test_first_failure_must_remain_visible(self):
        group = self.result["运序检验"]
        self.assertEqual(group["总体"]["同冲弃"]["程序主线"], [0,6,6])
        self.assertEqual(group["总体"]["同冲弃"]["程序异解"], [8,2,2])
        self.assertEqual(group["剔除跨事项"]["盘"], 10)
        self.assertEqual(self.result["旧盘扫描不计分"]["比较"]["运次"], 2832)

    def test_no_unknown_or_ambiguous_winner(self):
        self.assertEqual(audit._score(None, -1), "弃")
        self.assertEqual(audit._score(1, 1), "弃")
        self.assertEqual(audit._score(1, 0), "同")
        self.assertEqual(audit._score(0, 1), "冲")
        self.assertIsNone(audit._sequence(["甲子"]*4, ["乙丑"]))
        self.assertIsNone(audit._sequence(["甲子"]*4, ["乙丑","丁卯"]))

    def test_second_group_is_separate_and_overturns_first_ranking(self):
        group = self.result["复试"]
        self.assertEqual(group["总体"]["同冲弃"]["程序主线"], [5,4,1])
        self.assertEqual(group["总体"]["同冲弃"]["程序异解"], [2,7,1])
        self.assertEqual(group["优运在后"]["同冲弃"]["顺势"], [0,0,3])
        self.assertEqual(group["调候改变裁定"], ["U08"])

    def test_duplicate_and_order_checked_before_scoring(self):
        d = json.loads(first.OUT.read_bytes())
        refs = audit._read("kb/supplemental/periods_r50.json")
        with self.assertRaises(ValueError):
            audit._challenge(d, refs[::-1], set())
        other = audit._challenge(d, refs, {tuple(refs[0]["pillars"])})
        self.assertEqual(other["总体"]["盘"], 11)
        self.assertEqual(len(other["排除"]), 1)
