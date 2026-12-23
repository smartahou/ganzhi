"""原典条件强弱读、证据范围和反例检验。"""
import unittest

from yuanhai.tools import r46_audit as a


class TestText(unittest.TestCase):
    def test_local_formation(self):
        _, charts = a._sources()
        v = a._claims(charts)
        self.assertEqual(len(v["逐例"]), 10)
        self.assertEqual([v["保留数"]["固定A"][k] for k in a.NAMES], [0, 4, 6, 7, 7])
        self.assertEqual([v["保留数"]["评注"][k] for k in a.NAMES], [1, 3, 3, 3, 3])

    def test_scope_is_not_interchangeable(self):
        v = a.r46_scope.run()
        x, y = (v["A615"]["分组"][n] for n in ("4", "3"))
        self.assertEqual((x["原局"]["原无明木"], x["原局"]["有未"]), (1424, 719))
        self.assertEqual(x["顺逆各八运"]["木局齐支"], 0)
        self.assertEqual(y["顺逆各八运"]["木局齐支"], 1134)
        self.assertEqual(y["顺逆各八运"]["木局齐支且支水"], 528)
        self.assertEqual(v["A624"]["试读时辛"], {"合条件": 36, "透伤官": 36, "透庚": 0,
                                                   "庚申整柱": 0, "藏庚": 11, "支有申": 6})

    def test_counterexample_to_unconditional_location(self):
        d = a.r46_position.run()
        self.assertEqual(d["二三制"]["再限透本按柱"], 4208)
        self.assertEqual(d["二三制"]["前八运阶段"], 944)
        self.assertEqual(d["二三制"]["月干与本气同为食伤"], 31)
        witness = d["见证"]["月干本气"]
        p, luck = witness["四柱"], witness["大运"]
        x = a.model.assess(p, luck)
        self.assertTrue(all(v["一杀二三制再制候选"] for v in x["再制计数"].values()))
        self.assertEqual(d["配对"]["再限原局双旺"], 28)
        self.assertFalse(d["配对"]["再限时柱财官十神多重集相同"])
        self.assertEqual((d["二三制"]["前八运再无合杀"], d["二三制"]["十二运再无合杀"]), (0, 2))

    def test_recheck_old_pairs(self):
        v = a.r46_position.matched()
        x, y = v["运干明制"], v["仅运支藏制"]
        self.assertEqual((x["计数"]["旧同分"], y["计数"]["旧同分"]), (859, 5220))
        self.assertEqual(x["计数"]["再排明印合杀"], 1)
        self.assertEqual(y["计数"]["再锁日干月支及财杀食伤干和气位"], 12)
        witness, = x["明制同日柱例"]
        self.assertEqual(len(witness["共同可行日"]), 6)
        self.assertEqual(witness["甲"][:3], witness["乙"][:3])
