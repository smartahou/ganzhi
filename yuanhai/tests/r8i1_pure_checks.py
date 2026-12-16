import itertools
import unittest
from qi_tendency import seasonal_hypothesis, month_depth

GAN = '甲乙丙丁戊己庚辛壬癸'
ZHI = '子丑寅卯辰巳午未申酉戌亥'
DEATH = dict(zip(GAN, '午亥酉寅酉寅子巳卯申'))


def stage(stem, branch):
    return ('死' if DEATH[stem] == branch else '其他', 0)


def ctx(birth):
    return {'birth_jd': birth, 'prev_jie': {'jd': 100.0}, 'next_jie': {'jd': 131.0}, 'zhongqi': {'jd': 115.2}}


class TestTendency(unittest.TestCase):
    def test_death_can_differ(self):
        a = seasonal_hypothesis('甲', '午', stage)
        b = seasonal_hypothesis('乙', '亥', stage)
        self.assertEqual(a['长生'], b['长生'])
        self.assertEqual(a['四季趋势'], '退气假说')
        self.assertEqual(b['四季趋势'], '进气假说')

    def test_all_stem_months(self):
        for stem, branch in itertools.product(GAN, ZHI):
            r = seasonal_hypothesis(stem, branch, stage)
            self.assertEqual(r['层级'], '假说')
            self.assertEqual(r['长生'], stage(stem, branch)[0])
        for stem in '戊己':
            self.assertTrue(all(seasonal_hypothesis(stem, b, stage)['四季趋势'] == '土的四季口径待辨' for b in ZHI))

    def test_boundaries(self):
        self.assertEqual(month_depth(ctx(100))['月内进度'], 0)
        self.assertEqual(month_depth(ctx(115.19999))['中气位置'], '前')
        self.assertEqual(month_depth(ctx(115.2))['中气位置'], '后')
        self.assertEqual(month_depth(ctx(131))['状态'], '欠定')
        self.assertEqual(month_depth(ctx(99.9))['状态'], '欠定')

    def test_monotonic_and_conservation(self):
        old = -1
        for i in range(310):
            r = month_depth(ctx(100 + i / 10))
            self.assertGreater(r['月内进度'], old)
            self.assertAlmostEqual(r['节后日数'] + r['距下节日数'], 31)
            old = r['月内进度']

    def test_missing_or_bad_data(self):
        for c in (None, {}, {'prev_jie': None}, ctx(float('nan')), ctx(True)):
            self.assertEqual(month_depth(c)['状态'], '欠定')
        c = ctx(115); c['zhongqi'] = {'jd': 140, 'after': True}
        self.assertEqual(month_depth(c)['中气位置'], '欠定')


if __name__ == '__main__':
    unittest.main()
