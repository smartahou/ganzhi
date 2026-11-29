# -*- coding: utf-8 -*-
"""节气日期抽样对拍：廖氏 solarTerms 解压结果 vs sxtwl 逐年扫描 hasJieQi。"""
import json
import sys

sys.path.insert(0, 'tools')
import sxtwl  # noqa
import adapter_sxwnl as A  # noqa

rows = [json.loads(l) for l in open('_tools/cc_jieqi.jsonl', encoding='utf-8')]

def sxtwl_terms(y):
    res = []
    j0 = A.hist_to_jdn(y - 1, 12, 20)
    j1 = A.hist_to_jdn(y + 1, 1, 10)
    for j in range(j0, j1 + 1):
        hy, hm, hd = A.jdn_to_hist(j)
        try:
            day = sxtwl.fromSolar(hy, hm, hd)
        except Exception:
            continue
        if day.hasJieQi():
            res.append(j)
    return res

tot = ok0 = ok1 = bad = 0
bad_list = []
for r in rows:
    y = r['y']
    lib = sorted(A.hist_to_jdn(*dt) for dt in r['dates'])
    sx = sxtwl_terms(y)
    # 贪心匹配：库节气日找最近 sxtwl 节气日（窗口 y-1.12.20 ~ y+1.1.10）
    used = set()
    for d in lib:
        cands = [t for t in sx if t not in used and abs(t - d) <= 2]
        if not cands:
            bad += 1; bad_list.append((y, A.jdn_to_hist(d), 'unmatched')); continue
        t = min(cands, key=lambda t: abs(t - d))
        used.add(t)
        tot += 1
        if t == d:
            ok0 += 1
        elif abs(t - d) == 1:
            ok1 += 1
        else:
            bad += 1; bad_list.append((y, A.jdn_to_hist(d), A.jdn_to_hist(t)))

print('节气抽样对拍: 匹配', tot, '| 同日', ok0, '| ±1天', ok1, '| 未配对/超1天', bad)
for b in bad_list[:20]:
    print('BAD', b)
