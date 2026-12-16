import itertools
import unittest
from rescue_paths import inspect


def chart(stems, hidden=()):
    return [{'position': p, 'stem': s, 'hidden': [{'stem': a, 'qi': q} for idx,a,q in hidden if idx==i]}
            for i,(p,s) in enumerate(zip('年月日时',stems))]


class TestRescue(unittest.TestCase):
    def test_day_attack(self):
        r = inspect('甲','戊',chart('庚丙甲丁'))[0]
        self.assertEqual(r['方向'],'日犯岁君')
        self.assertEqual(r['原局透干'], [{'柱位':'年','干':'庚','载体':'透干'}])
        self.assertEqual(r['效力'],'待辨')

    def test_reverse(self):
        r=inspect('甲','庚',chart('丙己甲丁'))[0]
        self.assertEqual(r['方向'],'岁犯日主')
        self.assertEqual([x['干'] for x in r['原局透干']],['丙','丁'])

    def test_exact_polarity(self):
        r=inspect('壬','丙',chart('己戊壬庚'))[0]
        self.assertEqual([x['干'] for x in r['原局透干']],['戊'])
        self.assertEqual(inspect('壬','丁',chart('己戊壬庚')),[])
        r=inspect('癸','丁',chart('己戊癸庚'))[0]
        self.assertEqual([x['干'] for x in r['原局透干']],['己'])

    def test_hidden_not_visible(self):
        r=inspect('甲','戊',chart('乙丙甲丁',[(1,'庚','余气')]))[0]
        self.assertEqual(r['原局透干'],[])
        self.assertEqual(r['原局藏干'][0]['载体'],'余气')

    def test_natal_he_not_annual(self):
        r=inspect('甲','戊',chart('己丙甲丁'))[-1]
        self.assertEqual(r['机制'],'合施克干')
        self.assertEqual(r['原局透干'][0]['干'],'己')
        self.assertFalse(inspect('甲','己',chart('己丙甲丁'))[-1].get('机制'))

    def test_direction_exhaustive(self):
        gan='甲乙丙丁戊己庚辛壬癸'
        elem=dict(zip(gan,'木木火火土土金金水水'))
        ke=dict(zip('木火土金水','土金水木火'))
        for day,year in itertools.product(gan,repeat=2):
            for r in inspect(day,year,chart('庚戊'+day+'丙')):
                self.assertEqual(ke[elem[r['施克干']]],elem[r['受克干']])
                if r.get('机制')!='合施克干':
                    for med in r['原文制敌干']:
                        self.assertEqual(ke[elem[med]],elem[r['施克干']])
                self.assertEqual(r['效力'],'待辨')

if __name__=='__main__': unittest.main()
