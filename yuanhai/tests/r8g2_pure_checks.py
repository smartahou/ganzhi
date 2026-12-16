import itertools
import unittest
from hua_competition import PARTNER, inspect


class TestCompetition(unittest.TestCase):
    def test_clear(self):
        r = inspect('丙己甲丁', '辰', 1)
        self.assertTrue(r['示例范围'])
        self.assertFalse(r['原文排除线索'])

    def test_zheng(self):
        r = inspect('甲己甲丁', '戌', 1)
        self.assertEqual(r['另见日干'], ['年干'])
        self.assertIn('争合：另见甲干', r['原文排除线索'])

    def test_du(self):
        self.assertIn('妒合：另见乙干', inspect('乙己甲丁', '丑', 1)['原文排除线索'])

    def test_not_generalized(self):
        for stems, month in [('甲己甲丁','巳'), ('乙庚乙丙','辰'), ('己甲己乙','辰'), ('丙己甲己','未')]:
            r = inspect(stems, month, 1)
            self.assertFalse(r['原文排除线索'])
            self.assertTrue(r['其他竞争待辨'])

    def test_exhaustive(self):
        for day, index, a, b, month in itertools.product(PARTNER, (1,3), PARTNER, PARTNER, '子丑寅卯辰巳午未申酉戌亥'):
            stems = [None]*4
            stems[2], stems[index] = day, PARTNER[day]
            for i, s in zip([i for i in range(4) if stems[i] is None], (a,b)):
                stems[i] = s
            r = inspect(stems, month, index)
            scope = day == '甲' and month in '辰戌丑未'
            self.assertEqual(bool(r['原文排除线索']), scope and any(x in '甲乙' for x in (a,b)))
            self.assertEqual(len(r['另见日干']), (a,b).count(day))
            self.assertEqual(len(r['另见合干']), (a,b).count(PARTNER[day]))


if __name__ == '__main__':
    unittest.main()
