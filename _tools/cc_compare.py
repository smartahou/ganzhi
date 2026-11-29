# -*- coding: utf-8 -*-
"""廖育栋 ChineseCalendar 月朔日表 vs sxtwl 全范围对拍 (-105..2200)。
核对项：每条「年+月[闰]+朔日」的公历日期是否与 sxtwl 一致。
也反向核对：sxtwl 认定的农历朔日是否都出现在表中。"""
import json
import sys

sys.path.insert(0, 'tools')
import sxtwl  # noqa: E402
import adapter_sxwnl as A  # noqa: E402

rows = [json.loads(l) for l in open('_tools/cc_months.jsonl', encoding='utf-8')]

def sxt(start):
    y, m, d = start
    return A.hist_to_jdn(y, m, d)

exact = off1 = missing = 0
errs = []
mismatch_samples = []

def month_row_positions(row):
    """yield (月序, 是否闰, [y,m,d]) 按表中 chrono 顺序"""
    leap = row['leap']
    for p, st in enumerate(row['starts'], start=1):
        if leap > 0:
            if p <= leap:
                mn, isl = p, False
            elif p == leap + 1:
                mn, isl = leap, True
            else:
                mn, isl = p - 1, False
        else:
            mn, isl = p, False
        yield mn, isl, st

# 1) 表 -> sxtwl
for row in rows:
    Y = row['y']
    for mn, isl, st in month_row_positions(row):
        try:
            day = sxtwl.fromLunar(Y, mn, 1, isl)
        except Exception as ex:
            errs.append((Y, mn, isl, 'sxtwl_fromLunar_raise', str(ex)[:60]))
            continue
        sy, sm, sd = day.getSolarYear(), day.getSolarMonth(), day.getSolarDay()
        if (sy, sm, sd) == tuple(st):
            exact += 1
        elif abs(A.hist_to_jdn(sy, sm, sd) - A.hist_to_jdn(*st)) == 1:
            off1 += 1
            mismatch_samples.append(('off1', Y, mn, isl, st, (sy, sm, sd)))
        else:
            missing += 1
            mismatch_samples.append(('missing', Y, mn, isl, st, (sy, sm, sd)))

# 2) sxtwl -> 表：在表覆盖的年份范围内，用 sxtwl 逐月枚举（按公历日逐步跳太慢，改用年月枚举）
table_set = set()
for row in rows:
    Y = row['y']
    for mn, isl, st in month_row_positions(row):
        table_set.add((Y, mn, isl, tuple(st)))

reverse_missing = []
# 逐年枚举 sxtwl 农历月：从正月起，直到月序超过12且该月不在当年以内
for row in rows:
    Y = row['y']
    m = 1
    while True:
        tried = False
        for isl in (False, True):
            try:
                day = sxtwl.fromLunar(Y, m, 1, isl)
            except Exception:
                continue
            tried = True
            sy, sm, sd = day.getSolarYear(), day.getSolarMonth(), day.getSolarDay()
            if sy != Y and not (sy == Y + 1 and sm == 1):
                continue
            key = (Y, m, isl, (sy, sm, sd))
            if key not in table_set:
                reverse_missing.append(key)
        m += 1
        if m > 13:
            break

print('== 表->sxtwl 月朔日对拍 ==')
print('exact:', exact, '| off±1day:', off1, '| missing:', missing, '| sxtwl errors:', len(errs))
print('== 逆向（sxtwl有、表缺）样本 ==', reverse_missing[:20])
print('== 不一致样本（前30）==')
for x in mismatch_samples[:30]:
    print(x)
print('== sxtwl 报错样本 ==', errs[:10])
