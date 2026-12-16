# -*- coding: utf-8 -*-
import itertools
import unittest
from effect_paths import analyze_paths, RULES


def pos(stem, position='年', where='stem', qi=None):
    return {'stem': stem, 'position': position, 'where': where, 'qi': qi}


class TestEffectPaths(unittest.TestCase):
    def test_explicit_classical_chain(self):
        r = analyze_paths({'偏印': [pos('壬','时')], '食神': [pos('丙','月')],
                           '偏官': [pos('庚','时','hidden','本气')], '偏财':[pos('戊','日','hidden','本气')]})
        types = {c['类型'] for c in r['竞争路径']}
        self.assertIn('夺食与制杀竞争', types)
        self.assertIn('夺食与生财竞争', types)
        self.assertTrue(all(e['作用']=='待辨' for e in r['潜在关系']))

    def test_distinct_occurrences(self):
        r = analyze_paths({'偏印':[pos('壬')], '食神':[pos('丙','月'),pos('丙','时')],
                           '偏官':[pos('庚','日','hidden','本气')]})
        chains = [c for c in r['竞争路径'] if c['类型']=='夺食与制杀竞争']
        self.assertEqual(len(chains), 2)
        self.assertEqual(len({c['路径'][1] for c in chains}), 2)

    def test_wealth_competing_paths(self):
        r = analyze_paths({'偏财':[pos('戊')], '偏官':[pos('庚','月')],
                           '偏印':[pos('壬','时')], '食神':[pos('丙','日','hidden','余气')]})
        self.assertTrue({'财生杀与杀生印并见','克偏印与夺食竞争'} <= {c['类型'] for c in r['竞争路径']})

    def test_only_visible_he(self):
        for where in ('stem','hidden'):
            r=analyze_paths({'劫财':[pos('乙')], '偏官':[pos('庚','时',where)]})
            self.assertEqual(any(e['关系']=='合杀' for e in r['潜在关系']),where=='stem')

    def test_not_confuse_officer_or_print(self):
        r=analyze_paths({'正印':[pos('癸')], '食神':[pos('丙')], '正官':[pos('辛')]})
        nodes = r['载体']
        actual = {(nodes[e['源']]['十神'], nodes[e['目标']]['十神'], e['关系'])
                  for e in r['潜在关系']}
        # R8n adds the explicitly attested 官生印 relation; neither 正印
        # nor 正官 is interchangeable with 偏印 or 偏官.
        self.assertEqual(actual, {('正官', '正印', '官生印')})
        self.assertFalse(r['竞争路径'])
        self.assertFalse(r['传递路径'])

    def test_all_presence_subsets(self):
        # 10 ten-god presence bits. Arbitrary stem labels prevent five-combination edges.
        gods = ['比肩','劫财','食神','伤官','正财','偏财','正官','偏官','正印','偏印']
        for flags in itertools.product((0,1),repeat=10):
            active = {g for g,f in zip(gods,flags) if f}
            r = analyze_paths({g:[pos('甲',where='hidden')] for g in gods if g in active})
            expected = {(s,d,name) for name,src,dst,_ in RULES for s in src for d in dst if s in active and d in active}
            actual = {(r['载体'][e['源']]['十神'],r['载体'][e['目标']]['十神'],e['关系']) for e in r['潜在关系']}
            self.assertEqual(actual,expected)
            for c in r['竞争路径']:
                self.assertEqual(len(set(c['路径'])),3)
                self.assertEqual(c['作用'],'欠定')


if __name__=='__main__':
    unittest.main()
