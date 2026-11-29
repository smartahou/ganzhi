# -*- coding: utf-8 -*-
import json, re, sys

d = json.load(open(r'C:\projects\ganzhi\events.sample.json', encoding='utf-8'))
evs = d['events']

print("TOTAL", len(evs))

# 1) year precision but contains explicit gregorian Y-M-D somewhere
ymd_re = re.compile(r'(公元)?(\d{3,4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日')
cand = []
for e in evs:
    if e['gregorian']['precision'] != 'year':
        continue
    blob = json.dumps(e, ensure_ascii=False)
    if ymd_re.search(blob):
        cand.append(e)
print("year-precision w/ explicit YMD text:", len(cand))
for e in cand[:20]:
    print("  ", e['id'], e['name'], "|", e['original_date']['text'][:40])

# 2) xinhua sources pointing to wikisource
xh = []
for e in evs:
    for s in e.get('sources', []):
        w = (s.get('work') or '')
        u = (s.get('url') or '')
        if ('新华社' in w or '新华' in w or 'xinhua' in w.lower()) and 'wikisource' in u:
            xh.append(e)
            break
print("\nXinhua->wikisource events:", len(xh))
for e in xh[:10]:
    print("  ", e['id'], e['name'], "|", [s.get('url') for s in e['sources']])

# count any source work mentioning xinhua regardless of url
xh2 = [e for e in evs if any('新华社' in (s.get('work') or '') for s in e.get('sources', []))]
print("events w/ 新华社 work:", len(xh2))

# 3) specific events
for eid in ['EVT-0899','EVT-0833','EVT-0614','EVT-0541']:
    e = next((x for x in evs if x['id']==eid), None)
    print("\n=====", eid, "=====")
    if e:
        print(e['name'])
        print("orig:", e['original_date']['text'])
        print("greg:", e['gregorian']['display'], e['gregorian']['precision'], e['gregorian']['start'], e['gregorian'].get('end'))
        print("ganzhi:", e['ganzhi'])
        print("notes:", e.get('notes','')[:300])
    else:
        print("NOT FOUND")

# 4) events mentioning 归去来兮 / 白马寺
for kw in ['归去来','白马寺','佛教传入']:
    print("\n--kw--", kw)
    for e in evs:
        if kw in e['name']:
            print("  ", e['id'], e['name'], e['gregorian']['precision'], e['gregorian']['display'])
