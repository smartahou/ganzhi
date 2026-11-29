# -*- coding: utf-8 -*-
import json
d = json.load(open('events.sample.json', encoding='utf-8'))
for e in d['events']:
    if e['id'] in ('EVT-0009', 'EVT-0040'):
        print(json.dumps({k: e[k] for k in ('id', 'name', 'original_date', 'gregorian', 'ganzhi', 'disputes', 'notes')},
                         ensure_ascii=False, indent=1))
        print('-----')

# 月柱统计
from collections import Counter
c = Counter()
for e in d['events']:
    cz = e['ganzhi'].get('month_certainty')
    c[cz] += 1
print('month_certainty 分布:', dict(c))
filled = [e['id'] for e in d['events'] if e['ganzhi'].get('month')]
print('ganzhi.month 非空:', len(filled))
print(filled)
