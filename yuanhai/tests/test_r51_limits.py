"""按旧题核对分组表达界、相消证明和不择优的留出复算。"""
import json
import unittest

from yuanhai.tools import r51_limits as limits


class TestRouteLimits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = limits.run()
        cls.rows = cls.report["逐盘"]

    def test_same_events_opposite_order(self):
        pair = self.report["同运反例"]
        self.assertEqual((pair["T03偏取"], pair["U04偏取"]), ("丙子", "丁丑"))
        self.assertEqual(pair["两盘共同事件"]["丁丑"][-1], ["新齐亥子丑", "水", 1])
        self.assertNotEqual(self.rows["T03"]["组"], self.rows["U04"]["组"])

    def test_upper_bound_requires_disjoint_certificates(self):
        self.assertEqual(self.report["封存同冲弃"], [5, 10, 7])
        self.assertEqual(self.rows["U02"]["差分"], [0, 0, 1, 0, -1])
        self.assertEqual(self.rows["U07"]["差分"], [0, 0, -1, 0, 1])
        used = set()
        for proof in self.report["相消证书"]:
            terms = proof["系数"]
            self.assertFalse(used.intersection(terms))
            used.update(terms)
            for j in range(5):
                self.assertEqual(sum(n * self.rows[k]["差分"][j] for k, n in terms.items()), 0)
        self.assertEqual(self.report["实数上界"], 19)
        for invalid in ([{"U01": 1}, {"U01": 1}], [{"U02": 1, "T01": 1}],
                        [{"U02": 1, "U07": 2}], [{"U01": 0}]):
            with self.assertRaises(ValueError):
                limits._certify(self.rows, invalid)

    def test_witness_reaches_upper_bound(self):
        self.assertEqual(self.report["每组穷举数"], 243)
        members, good = [], []
        for name, proof in self.report["分组见证"].items():
            w = proof["权重"]
            self.assertTrue(set(w) <= {-1, 0, 1})
            for cid in proof["组内盘"]:
                members.append(cid)
                self.assertEqual(name, self.rows[cid]["组"])
                if sum(a * b for a, b in zip(w, self.rows[cid]["差分"])) > 0:
                    good.append(cid)
        self.assertCountEqual(members, list(self.rows))
        self.assertEqual(len(good), self.report["三值下界"])
        self.assertEqual(len(good), self.report["实数上界"])

    def test_all_training_optima_must_agree(self):
        self.assertEqual(self.report["逐盘留一"]["同冲弃"], [2, 4, 16])
        self.assertEqual(self.report["两批互留"]["同冲弃"], [0, 2, 20])
        singleton = self.report["逐盘留一"]["逐盘"]["T04"]
        self.assertEqual(singleton["同组训练数"], 0)
        self.assertEqual(singleton["最优权重数"], 243)
        self.assertEqual(singleton["裁定"], 0)
        self.assertEqual(json.loads(json.dumps(self.report)), limits.run())
