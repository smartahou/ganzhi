# -*- coding: utf-8 -*-
import json
from collections import Counter
d = json.load(open(r'C:\projects\ganzhi\events.sample.json', encoding='utf-8'))
U = [e for e in d['events'] if e['evaluation'].get('score') is None]
print("total unevaluated", len(U))
print("by category:", dict(Counter(e['category'] for e in U)))
print("by period:", dict(Counter(e['period'] for e in U)))
print("by kind:", dict(Counter(e['kind'] for e in U)))
print("date_kind approx:", sum(1 for e in U if e['date_kind']=='approx'))
print("grade:", dict(Counter(e['evidence_grade'] for e in U)))
# wars/disasters
print("wars:", sum(1 for e in U if e['category']=='战争'))
print("disasters:", sum(1 for e in U if e['category']=='灾害'))
