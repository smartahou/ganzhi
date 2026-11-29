# -*- coding: utf-8 -*-
"""反向验证：从史籍「年+月(+干支日)」出发 -> 朔日/月长 -> 定位干支日 -> 推算格里历。
输出统一口径：朔日与定位日同时给出「历史历」与「推算格里历」两列，并断言
    event_jdn - month_start_jdn + 1 == lunar_day
结果与 events.sample.json 现有日期对照。输出 tools/lunar_reverse_out.txt。"""
import io
import json
import sys

sys.path.insert(0, 'tools')
import adapter_sxwnl as A

out = []
def P(*a):
    out.append(' '.join(str(x) for x in a))

ev = {e['id']: e for e in json.load(open('events.sample.json', encoding='utf-8'))['events']}

def stored_gstart(eid):
    s = ev[eid]['gregorian']['start']
    return (s['year'], s['month'], s['day'])

cases = [
    ('EVT-0058', '初始元年十一月 戊辰（即真天子位）', 8, 11, False, '戊辰'),
    ('EVT-0060', '建武元年六月 己未（即皇帝位）', 25, 6, False, '己未'),
    ('EVT-0153', '泰始元年十二月 丙寅（即皇帝位）', 265, 12, False, '丙寅'),
    ('EVT-0014', '太元八年十月（淝水之战，史籍为月精度）', 383, 10, False, None),
]

P('== 一、干支日/月反向定位（统一口径：历史历 与 推算格里历 并列）==')
ok = True
for eid, label, y, m, leap, gz in cases:
    rows = A.lunar_month_days(y, m, leap)
    P(eid, label)
    P('  朔日: 历史历=', rows[0][3], ' 推算格里=', rows[0][4], ' 月长=', len(rows),
      ' 月末: 历史历=', rows[-1][3], ' 推算格里=', rows[-1][4])
    if gz is None:
        P('  史籍无日 -> 仅给月区间，不臆造日')
        continue
    hit = A.find_lunar_gz(y, m, leap, gz)
    if not hit:
        P('  未找到', gz); ok = False; continue
    d, jdn, hist, greg = hit
    assert_ok = (jdn - rows[0][2] + 1 == d)
    P('  定位: 日=', d, ' 历史历=', hist, ' 推算格里=', greg, ' JDN=', jdn,
      ' | 断言 event_jdn-month_start_jdn+1==lunar_day:', 'PASS' if assert_ok else 'FAIL')
    st = stored_gstart(eid)
    P('  库内存储(推算格里):', st, ' 一致=', greg == st)
    ok = ok and assert_ok and greg == st

P('')
P('== 二、仅记月的事件：给出月区间（不臆造日；农历月≠公历月）==')
month_cases = [
    ('EVT-0009', '黄巾之乱（光和七年二月起事）', 184, 2, False),
    ('EVT-0013', '永嘉之乱（永嘉五年六月，洛阳陷）', 311, 6, False),
    ('EVT-0017', '侯景之乱（太清二年八月起兵）', 548, 8, False),
]
for eid, label, y, m, leap in month_cases:
    rng = A.lunar_month_greg_range(y, m, leap)
    P(eid, label, '-> 推算格里', rng[0], '~', rng[1], '（月长', rng[2], '）')
    e = ev.get(eid)
    if e:
        P('  库内:', e['gregorian']['start'], e['gregorian'].get('end'), '精度', e['gregorian']['precision'])

P('')
P('== 三、1582 改历缺失日期处理 ==')
j4 = A.hist_to_jdn(1582, 10, 4)
j5 = A.hist_to_jdn(1582, 10, 5)
j15 = A.hist_to_jdn(1582, 10, 15)
P('历史历 1582-10-04（儒略）JDN=', j4, '-> 推算格里', A.greg_from_jdn(j4))
P('历史历 1582-10-05（儒略）JDN=', j5, '-> 推算格里', A.greg_from_jdn(j5))
P('历史历 1582-10-15（格里）JDN=', j15, '-> 推算格里', A.greg_from_jdn(j15))
P('注：儒略10-05与格里10-15是同一 JDN 的两种历标（同一日，非两个独立日期）')
gap_hits = [A.jdn_to_hist(j) for j in range(j4, j15 + 3)]
bad = [t for t in gap_hits if A.in_1582_gap(*t)]
P('历史历标签序列中不得出现 10-05..14：', 'PASS' if not bad else ('FAIL ' + str(bad)))

P('')
P('总判定（断言+基准与库内一致）:', ok and not bad)
io.open('tools/lunar_reverse_out.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
