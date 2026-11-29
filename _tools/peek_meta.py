# -*- coding: utf-8 -*-
import json
d=json.load(open(r'C:\projects\ganzhi\events.sample.json',encoding='utf-8'))
print(json.dumps(d['meta']['counts'],ensure_ascii=False,indent=1))
e=next(x for x in d['events'] if x['id']=='EVT-0860')
print("\nEVT-0860 notes:", e['notes'])
print("EVT-0860 orig:", e['original_date'])
