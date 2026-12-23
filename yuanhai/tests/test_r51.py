"""R51 的数学定义与证据位置。原断不进入程序。"""
from itertools import combinations
import unittest
from yuanhai.engine import continuity as m


class TestContinuity(unittest.TestCase):
    def test_minimal_loss_matches_all_subsets_including_shared_branch(self):
        # 显和根可以来自同一支，应撤一次。以全部子集独立核验闭式解。
        for chart in ["壬申 甲辰 丙寅 丙申", "乙亥 己卯 甲寅 甲子", "乙亥 戊寅 丙子 甲午"]:
            p = chart.split()
            seats = m._seats(p)
            loss = {}
            for size in range(len(seats)+1):
                for cut in combinations(seats, size):
                    active = [v for k,v in seats.items() if k not in cut]
                    visible = {v for v,_ in active}
                    rooted = {e for _,values in active for e in values}
                    for link in m.LINKS:
                        if not set(link) <= (visible & rooted):
                            loss.setdefault(link, size)
            values = m.capacities(m.inspect(p))
            self.assertEqual(loss, {link: values[link][0] for link in m.LINKS})

    def test_tie_alone_is_not_a_reversal(self):
        a, b = {"木火":[0,2,1,1]}, {"木火":[0,1,1,0]}
        self.assertEqual(m.order(a,b,["木火"]), 1)
        self.assertEqual(m.order(b,a,["木火"]), -1)
        a["木火"][2] = 0
        self.assertEqual(m.order(a,b,["木火"]), 0)
        self.assertEqual(m.order(a,b,[]), 0)

    def test_same_lucks_opposite_uses(self):
        for chart, link, sign in [("乙亥 己卯 甲寅 甲子","水木",1),("乙亥 戊寅 丙子 甲午","火土",-1)]:
            a,b = [m.capacities(m.inspect(chart.split(),gz)) for gz in ("丙子","丁丑")]
            self.assertEqual(m.order(a,b,[link]), sign)

    def test_bindings_do_not_automatically_count_as_loss(self):
        p = "壬申 甲辰 丙寅 丙申".split()
        before = m.assess(p, link="水木")
        current = m.assess(p,"丁未",link="水木")
        self.assertEqual(before["阶段"], current["阶段"][:1])
        step = current["阶段"][-1]
        self.assertIn(["年干壬", "运干丁"], step["干合"])
        self.assertEqual(step["各段"]["水木"]["当前"], [1,0,1,0])
        self.assertEqual(m.assess(p,"丁未","甲辰",link="水木")["阶段"][:2], current["阶段"])
        self.assertIsNone(m.assess(p, year="甲辰")["阶段"][-1]["运"])

    def test_unwitnessed_is_unknown_and_invalid_link_rejected(self):
        self.assertEqual(m.assess("辛卯 辛卯 甲辰 丁卯".split())["观察对象"], [])
        with self.assertRaises(ValueError):
            m.assess(["甲子"]*4,link="金木")
        with self.assertRaises(ValueError):
            m.assess(["甲子"]*4,"甲丑")
