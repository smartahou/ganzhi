# -*- coding: utf-8 -*-
"""廖育栋表 vs sxtwl：按「朔日日期序列」链式对拍（28–31 天步长，兼容异常短月）。"""
import json
import sys

sys.path.insert(0, 'tools')
import sxtwl  # noqa: E402
import adapter_sxwnl as A  # noqa: E402

rows = [json.loads(l) for l in open('_tools/cc_months.jsonl', encoding='utf-8')]

table = set()
for r in rows:
    starts = r['starts']
    for p in range(12):
        table.add(A.hist_to_jdn(*starts[p]))
    if r.get('leap', 0) > 0:
        table.add(A.hist_to_jdn(*starts[12]))

lo, hi = min(table), max(table)

def is_su(jdn):
    hy, hm, hd = A.jdn_to_hist(jdn)
    day = sxtwl.fromSolar(hy, hm, hd)
    return day.getLunarDay() == 1

chain = [lo]
j = lo
done = False
while not done:
    advanced = False
    for step in (28, 29, 30, 31):
        jj = j + step
        if jj > hi + 2:
            done = True
            break
        if is_su(jj):
            j = jj
            chain.append(j)
            advanced = True
            break
    if not advanced and not done:
        print('STOP: 无 28–31 天内朔日，从', A.jdn_to_hist(j)); sys.exit(1)

chain_set = set(chain)
both = table & chain_set

# ±1 配对（剩余部分）
t_remain = sorted(table - both)
s_remain = set(chain) - both
off1 = []
for d in list(t_remain):
    if (d + 1) in s_remain:
        off1.append((d, d + 1)); t_remain.remove(d); s_remain.discard(d + 1)
    elif (d - 1) in s_remain:
        off1.append((d, d - 1)); t_remain.remove(d); s_remain.discard(d - 1)

print('== 朔日序列对拍 (-105..2200) ==')
print('表:', len(table), '| sxtwl链:', len(chain), '| 直接吻合:', len(both),
      '| ±1天:', len(off1), '| 仅表:', len(t_remain), '| 仅sxtwl:', len(s_remain))
print('== ±1 全量 ==')
for a, b in off1:
    print('  表', A.jdn_to_hist(a), ' <-> sxtwl', A.jdn_to_hist(b))
if t_remain:
    print('== 仅表 样本(前40) ==')
    for d in t_remain[:40]:
        print('  表', A.jdn_to_hist(d))
if s_remain:
    print('== 仅sxtwl 样本(前40) ==')
    for d in sorted(s_remain)[:40]:
        print('  sxtwl', A.jdn_to_hist(d))
