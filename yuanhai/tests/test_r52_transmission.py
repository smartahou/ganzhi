"""R52 全局约束、消融和封存。"""
from itertools import permutations, combinations
import unittest

from yuanhai.engine import transmission as m
from yuanhai.tools import r52_freeze as f


class TestTransmission(unittest.TestCase):
    p = "辛未 辛卯 壬辰 己酉".split()

    def test_walk_stops_before_return_and_at_closed_intermediate(self):
        self.assertEqual(m.walk(0, "生"*5), [(i,1) for i in range(5)])
        self.assertEqual(m.walk(0, "克"*5), [(0,1),(2,-1),(4,1),(1,-1),(3,1)])
        self.assertEqual(m.walk(0, "生"*5, (0,2)), [(0,1),(1,1)])
        with self.assertRaises(ValueError):
            m.walk(0, "生克")

    def test_opposite_routes_have_independent_brute_force_oracle(self):
        # 与引擎无关的简单路径全排列，验证任意子图、任意不同起终点。
        for size in range(2,6):
            for active in combinations(range(5),size):
                for s,t in permutations(active,2):
                    directions = set()
                    for n in range(size-1):
                        for mids in permutations(set(active)-{s,t},n):
                            route = (s,*mids,t)
                            distances = [(b-a)%5 for a,b in zip(route,route[1:])]
                            if max(distances) <= 2:
                                directions.add((-1)**distances.count(2))
                    actual = {dict(m.walk(s, rule, active)).get(t) for rule in m.RULES}
                    self.assertEqual(directions, actual-{None})
                    if size==5:
                        self.assertEqual(directions, {1,-1})

    def test_changes_reconcile_across_rules_and_targets(self):
        start, mid, end = (m.board(self.p), m.board(self.p,"丁亥"), m.board(self.p,"丁亥","戊子"))
        for a,b in ((start,mid),(mid,end),(start,end)):
            parts = m.contrast(a,b)
            self.assertEqual(m.delta(parts["合计"],parts["新到"]), parts["旧位改道"])
            self.assertEqual(m.delta(m.totals(*b),m.totals(*a)), parts["合计"])
        self.assertEqual(m.assess(self.p)["阶段"], [])
        self.assertEqual(len(m.assess(self.p,year="戊子")["阶段"]),1)
        self.assertEqual(len(m.assess(self.p,"丁亥","戊子")["阶段"]),2)

    def test_hidden_root_enables_old_stem(self):
        p = "癸未 丁巳 甲午 庚午".split()
        self.assertNotIn(4,m.board(p)[1])
        self.assertNotIn(4,m.partial(p,"癸")[1])
        self.assertIn(4,m.partial(p,"丑")[1])
        self.assertIn(4,m.board(p,"癸丑")[1])
        with self.assertRaises(ValueError):
            m.context(p,"癸丑","甲")

    def test_same_period_marginal_identity_for_every_target(self):
        for gz in ("癸丑","丁亥","乙酉","庚申"):
            a,b = [m.contrast(*m.context(self.p,gz,v))["合计"] for v in gz]
            ah,bh = [m.totals(*m.partial(self.p,v)) for v in gz]
            self.assertEqual(m.delta(a,b),m.delta(ah,bh))

    def test_full_only_is_symmetric_and_seal_recomputes(self):
        data = f.verify()
        for r in data["题目"]:
            self.assertEqual(sum(r["等权分子"].values()),sum(r["各法差"]))
            if len(set(r["periods"])) == 1:
                self.assertEqual(r["偏取"]["忽略分段"],"未定")
            v = f.choices(r["pillars"],r["pair"][::-1],r["periods"][::-1],
                          r["issue"],data["训练"]["最优"])
            self.assertEqual(v["各法差"],[-x for x in r["各法差"]])
            for k,val in v["偏取"].items():
                self.assertEqual(r["偏取"][k],val)
