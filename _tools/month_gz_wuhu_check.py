# -*- coding: utf-8 -*-
"""五虎遁交叉校验：对 85 条「exact」月柱，用立春年柱干 + 月支推导月干支，
应与 sxtwl（经 JDN 节气月）输出一致；全部通过后，方可写入 build_sample。"""
import json
import sys

sys.path.insert(0, 'tools')
import adapter_sxwnl as A

report = json.load(open('tools/month_gz_report.json', encoding='utf-8'))
events = {e['id']: e for e in json.load(open('events.sample.json', encoding='utf-8'))['events']}

GAN = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']
ZHI = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']

def zhi_idx(z): return ZHI.index(z)

def wuhu(y, m, d):
    """立春年柱 + 五虎遁推导该日期所在节气月的月柱"""
    ygz = A.year_gz(y, m, d, liechun=True)
    ys = GAN.index(ygz[0])
    # 月支索引：正月(寅)为 0
    mgz = A.month_gz(y, m, d)
    mb = zhi_idx(mgz[1])
    off = (mb - 2) % 12  # 正月(寅) 为 0
    stem = (2 * ys + 2 + off) % 10
    return GAN[stem] + mgz[1]

fails = []
checked = 0
for eid, rec in report['events'].items():
    if rec.get('certainty') != 'exact':
        continue
    checked += 1
    g = events[eid]['gregorian']
    st = g['start']
    try:
        expect = wuhu(st['year'], st['month'], st['day'])
    except Exception as ex:
        print('ERR', eid, st, repr(ex))
        fails.append((eid, st, 'ERR', repr(ex)[:40]))
        continue
    actual = rec['month_gz']
    if expect != actual:
        fails.append((eid, st, expect, actual))

print('checked:', checked, '| fails:', len(fails))
for f in fails:
    print('FAIL', f)
