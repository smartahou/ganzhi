# -*- coding: utf-8 -*-
import json
p = r'C:\projects\ganzhi\tools\main_augment.json'
d = json.load(open(p, encoding='utf-8'))
print("top keys:", list(d.keys()))
for k in d:
    if isinstance(d[k], list):
        print(f"  {k}: {len(d[k])}")
    else:
        print(f"  {k}: {type(d[k])}")
nev = d.get('new_events', [])
print("new_events id range:", nev[0]['id'], nev[-1]['id'] if nev else None)
ids = [e['id'] for e in nev]
for t in ['EVT-0541','EVT-0614','EVT-0833','EVT-0899','EVT-0860','EVT-0728','EVT-0771','EVT-1025']:
    print(t, t in ids)
# show one new event
e = next((x for x in nev if x['id']=='EVT-0728'), None)
if e: print(json.dumps(e, ensure_ascii=False, indent=1))
