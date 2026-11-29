# -*- coding: utf-8 -*-
"""月柱/年柱/节气测试（2024 全年十二节 + 闰月 + 跨年 + 古代 + 交节当天规则）。
输出 tools/month_gz_test_out.txt。"""
import datetime
import io
import sys

sys.path.insert(0, 'tools')
import adapter_sxwnl as A
import sxtwl

out = []
def P(*a):
    out.append(' '.join(str(x) for x in a))

JIE_IDX = {1, 3, 5, 7, 9, 11, 13, 15, 17, 19, 21, 23}  # 小寒/立春/惊蛰/清明/立夏/芒种/小暑/立秋/白露/寒露/立冬/大雪

P('== 一、2024 年十二节交界（节当天/前一天/后一天：月柱与立春年柱）==')
cur = datetime.date(2024, 1, 1)
end = datetime.date(2025, 1, 1)
jie_days = []
while cur < end:
    day = sxtwl.fromSolar(cur.year, cur.month, cur.day)
    if day.hasJieQi() and day.getJieQi() in JIE_IDX:
        jie_days.append((cur.year, cur.month, cur.day, day.getJieQi(), day.getJieQiJD()))
    cur += datetime.timedelta(days=1)

for y, m, dd, jq, jd in jie_days:
    prev = A.greg_from_jdn(A.hist_to_jdn(y, m, dd) - 1)
    cur_ = (y, m, dd)
    nxt = A.greg_from_jdn(A.hist_to_jdn(y, m, dd) + 1)
    P('节', jq, '日', cur_, 'JD=', round(jd, 4),
      '| 前日', prev, A.month_gz(*prev),
      '| 当日', cur_, A.month_gz(*cur_),
      '| 后日', nxt, A.month_gz(*nxt),
      '| 年柱(立春界)', A.year_gz(*cur_, True))

P('')
P('== 二、闰月（2023 闰二月）==')
for greg in [(2023, 3, 21), (2023, 3, 22), (2023, 4, 4), (2023, 4, 5), (2023, 4, 20), (2023, 5, 5), (2023, 5, 6)]:
    P(greg, 'monthGZ=', A.month_gz(*greg), 'yearGZ=', A.year_gz(*greg, True),
      'jieqi=', A.is_jieqi_day(*greg)[1])

P('')
P('== 三、跨年（立春 vs 春节）==')
for greg in [(2023, 12, 31), (2024, 1, 1), (2024, 2, 3), (2024, 2, 4), (2024, 2, 5), (2024, 2, 10)]:
    P(greg, 'yearGZ(立春界)=', A.year_gz(*greg, True), 'monthGZ=', A.month_gz(*greg))

P('')
P('== 四、古代日期（经 JDN 转换后的月柱）==')
for greg in [(25, 8, 3), (25, 8, 5), (266, 2, 8), (9, 1, 8), (548, 9, 15), (-500, 3, 1)]:
    P(greg, 'monthGZ=', A.month_gz(*greg), 'yearGZ(立春)=', A.year_gz(*greg, True))

P('')
P('== 五、规则 ==')
P('1) sxtwl 月柱按节气月切换，且以「日」为粒度：节当天即切新月柱，当日无时刻则月柱存在两属可能。')
P('2) 历史事件若日期落在交节当天（且史籍无时刻），不认定唯一月柱；若日期范围完整落在一个节气月内，月柱可确定。')
P('3) 农历月份（史籍「某月」）≠ 节气月（月柱）≠ 公历年；三者分别标注，不混用。')

io.open('tools/month_gz_test_out.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\n'.join(out))
