# -*- coding: utf-8 -*-
import sys, json
sys.path.insert(0, 'tools')
import sxtwl  # noqa
rows = [json.loads(l) for l in open('_tools/cc_months.jsonl', encoding='utf-8')]
by = {r['y']: r for r in rows}
for Y in (-105, -104, -103, -98, -101):
    r = by[Y]
    print('ROW', Y, 'leap=', r['leap'], 'npos=', len(r['starts']))
    for p, st in enumerate(r['starts'], 1):
        print('  pos', p, st)
    print('  sxtwl months:')
    for m in range(1, 14):
        for isl in (False, True):
            try:
                day = sxtwl.fromLunar(Y, m, 1, isl)
            except Exception as e:
                continue
            print('   ', m, 'leap' if isl else '', day.getSolarYear(), day.getSolarMonth(), day.getSolarDay())
    print()
