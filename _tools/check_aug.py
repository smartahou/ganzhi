# -*- coding: utf-8 -*-
import json
d = json.load(open(r'C:\projects\ganzhi\tools\main_augment.json', encoding='utf-8'))
nev = {e['id']: e for e in d['new_events']}
print("patches:", len(d['patches']), "new_events:", len(d['new_events']))

def show(eid):
    e = nev.get(eid)
    if not e:
        print(eid, "NOT FOUND"); return
    g = e['gregorian']
    print("\n==", eid, e['name'])
    print("  precision:", g['precision'], "start:", g['start'], "end:", g['end'])
    print("  display:", g['display'])
    print("  date_semantics:", e.get('date_semantics'), " grade:", e['evidence_grade'])
    print("  gz.year:", e['ganzhi'].get('year'), e['ganzhi'].get('year_basis'), "| day:", e['ganzhi'].get('day'), e['ganzhi'].get('day_basis'))
    print("  src[0]:", {k: e['sources'][0].get(k) for k in ('work','url','verified')})

# the 6 fixes (5 new + check)
for eid in ['EVT-0899','EVT-0833','EVT-0614','EVT-0541','EVT-0860']:
    show(eid)

# sample of the 104 now upgraded
for eid in ['EVT-0754','EVT-0763','EVT-0771','EVT-0773','EVT-0797','EVT-1024','EVT-0822']:
    show(eid)

# count precision distribution among new_events
from collections import Counter
c = Counter(e['gregorian']['precision'] for e in d['new_events'])
print("\nnew_events precision:", dict(c))
# count modern wikisource remaining
rem = [e['id'] for e in d['new_events'] if any('zh.wikisource.org' in (s.get('url') or '') for s in e['sources']) and e['original_date'].get('calendar')=='公历']
print("modern wikisource remaining:", len(rem), rem[:10])
