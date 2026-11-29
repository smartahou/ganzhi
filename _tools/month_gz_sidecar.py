# -*- coding: utf-8 -*-
"""月干支侧车报表：仅为「可确定」的事件计算月柱，写入 tools/month_gz_report.json，
不修改 events.sample.json（避免改动事件字段与评分）。规则见 month_gz_test_out.txt。"""
import io
import json
import sys

sys.path.insert(0, 'tools')
import adapter_sxwnl as A

events = json.load(open('events.sample.json', encoding='utf-8'))['events']
report = {}
stats = {'exact': 0, 'ambiguous': 0, 'undetermined': 0, 'skipped': 0}

def greg_tuple(s):
    if not s or not s.get('year') or not s.get('month') or not s.get('day'):
        return None
    return (s['year'], s['month'], s['day'])

for e in events:
    g = e['gregorian']
    st = greg_tuple(g.get('start'))
    en = greg_tuple(g.get('end')) if g.get('end') else st
    if st is None or en is None:
        stats['skipped'] += 1
        continue
    try:
        j0 = A.jdn_from_gregorian(*st)
        j1 = A.jdn_from_gregorian(*en)
        if j1 - j0 > 400:
            stats['undetermined'] += 1
            continue
        m0 = A.month_gz(*st)
        m1 = A.month_gz(*en)
        jieqi_in_range = False
        for j in range(j0, j1 + 1):
            y, m, d = A.greg_from_jdn(j)
            if A.is_jieqi_day(y, m, d)[0]:
                jieqi_in_range = True
                break
        if m0 == m1 and not jieqi_in_range:
            report[e['id']] = {'month_gz': m0, 'certainty': 'exact',
                               'basis': 'range wholly inside one solar-term month'}
            stats['exact'] += 1
        else:
            report[e['id']] = {'month_gz_start': m0, 'month_gz_end': m1,
                               'certainty': 'ambiguous',
                               'basis': 'range crosses jieqi boundary or on jieqi day'}
            stats['ambiguous'] += 1
    except Exception as ex:
        report[e['id']] = {'error': repr(ex)}
        stats['undetermined'] += 1

io.open('tools/month_gz_report.json', 'w', encoding='utf-8').write(
    json.dumps({'stats': stats, 'events': report}, ensure_ascii=False, indent=1))
print('stats:', stats)
