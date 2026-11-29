# -*- coding: utf-8 -*-
"""对最终 events.sample.json 复核：85 条 ganzhi.month 与 sxtwl/五虎遁 两法一致；
EVT-0009 区间、EVT-0040 状态抽查。"""
import json
import sys

sys.path.insert(0, 'tools')
import adapter_sxwnl as A

GAN = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']
ZHI = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']

def wuhu(y, m, d):
    ygz = A.year_gz(y, m, d, liechun=True)
    ys = GAN.index(ygz[0])
    mgz = A.month_gz(y, m, d)
    off = (ZHI.index(mgz[1]) - 2) % 12
    return GAN[(2 * ys + 2 + off) % 10] + mgz[1]

d = json.load(open('events.sample.json', encoding='utf-8'))
bad = []
n = 0
for e in d['events']:
    g = e['ganzhi']
    if not g.get('month'):
        continue
    n += 1
    st = e['gregorian']['start']
    s = (st['year'], st['month'], st['day'])
    m_direct = A.month_gz(*s)
    m_wuhu = wuhu(*s)
    if not (g['month'] == m_direct == m_wuhu):
        bad.append((e['id'], s, g['month'], m_direct, m_wuhu))

print('月柱非空:', n, '| 两法复算全部一致:', not bad)
for b in bad:
    print('BAD', b)

for e in d['events']:
    if e['id'] == 'EVT-0009':
        print('EVT-0009:', e['gregorian']['display'], '| month:', e['ganzhi']['month'],
              e['ganzhi'].get('month_scope'))
    if e['id'] == 'EVT-0040':
        print('EVT-0040:', e['gregorian']['display'], '| month:', e['ganzhi']['month'],
              e['ganzhi'].get('month_certainty'), e['ganzhi'].get('month_candidates'),
              '| dispute_date:', e['disputes']['date'])
