# -*- coding: utf-8 -*-
"""廖育栋 ChineseCalendar 月朔日表 vs sxtwl 全范围对拍 (-105..2200)。
表结构: [year, 月1..月12朔日偏移, 闰月朔日偏移(0=无闰), 闰月号(0=无闰), 天数]
偏移以 y-1 年 12 月 31 日为第 0 天（历史历）。"""
import json
import sys

sys.path.insert(0, 'tools')
import sxtwl  # noqa: E402
import adapter_sxwnl as A  # noqa: E402

raw = [l for l in open('_tools/cc_months.jsonl', encoding='utf-8')]
rows = [json.loads(l) for l in raw]

def load_table():
    import subprocess
    # starts 由 cc_emit 生成：12 个月 + 闰月起点 + 闰号，闰号/天数在 json 里不完整，重算
    out = []
    for r in rows:
        starts = r['starts']
        leap = r.get('leap', 0)
        # cc_emit 输出: starts = 月1..月12 + [闰月起点或 y-1/12/31]
        months = [(p + 1, False, tuple(starts[p])) for p in range(12)]
        if leap > 0:
            months.insert(leap, (leap, True, tuple(starts[12])))
        out.append((r['y'], leap, months))
    return out

tbl = load_table()

exact = off1 = miss = 0
off1_list, miss_list = [], []
for Y, leap, months in tbl:
    for mn, isl, st in months:
        try:
            day = sxtwl.fromLunar(Y, mn, 1, isl)
        except Exception as ex:
            miss_list.append(('raise', Y, mn, isl, st, str(ex)[:40])); miss += 1; continue
        s = (day.getSolarYear(), day.getSolarMonth(), day.getSolarDay())
        if s == st:
            exact += 1
        elif abs(A.hist_to_jdn(*s) - A.hist_to_jdn(*st)) == 1:
            off1 += 1; off1_list.append((Y, mn, isl, st, s))
        else:
            miss += 1; miss_list.append(('diff', Y, mn, isl, st, s))

print('== 表->sxtwl 月朔日对拍 (-105..2200, %d 个农历月) ==' % (exact + off1 + miss))
print('exact:', exact, '| off±1day:', off1, '| >1day:', miss)
print('== off±1 全量 (%d) ==' % len(off1_list))
for x in off1_list:
    print('  ', x)
print('== >1day 全量 (%d) ==' % len(miss_list))
for x in miss_list[:80]:
    print('  ', x)
