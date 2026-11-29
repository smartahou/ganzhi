# -*- coding: utf-8 -*-
import json, re
d = json.load(open(r'C:\projects\ganzhi\events.sample.json', encoding='utf-8'))
evs = d['events']; byid = {e['id']: e for e in evs}

print("=== 6 处修订核对 ===")
for eid in ['EVT-0899','EVT-0833','EVT-0614','EVT-0541','EVT-0860','EVT-0251']:
    e = byid[eid]; g=e['gregorian']
    print("\n%s %s" % (eid, e['name']))
    print("  precision=%s start=%s end=%s semantics=%s" % (g['precision'], g['start'], g.get('end'), e.get('date_semantics')))
    print("  gz.year=%s(%s) gz.day=%s  grade=%s" % (e['ganzhi'].get('year'), e['ganzhi'].get('year_basis'), e['ganzhi'].get('day'), e['evidence_grade']))
    if eid in ('EVT-0251','EVT-0541','EVT-0614','EVT-0899'):
        print("  notes:", (e.get('notes') or '')[:160])

# 104 -> precision now
md_ar = re.compile(r'(\d{3,4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日')
from collections import Counter
grp = [e for e in evs if e['original_date'].get('calendar')=='公历' and md_ar.search(e['original_date'].get('text',''))]
print("\n=== 原104条(公历阿拉伯完整日期)现已提升的精度分布 ===", len(grp), dict(Counter(e['gregorian']['precision'] for e in grp)))
still_year = [e['id'] for e in grp if e['gregorian']['precision']=='year']
print("仍为年精度:", len(still_year), still_year[:20])

# modern wikisource remaining
rem = [e['id'] for e in evs if e['original_date'].get('calendar')=='公历' and any('zh.wikisource.org' in (s.get('url') or '') for s in e['sources'])]
print("\n现代(公历)事件仍指向维基文库:", len(rem))
# how many sources have 新华社 work with wikisource url now
xw = [e['id'] for e in evs if any('新华社' in (s.get('work') or '') and 'wikisource' in (s.get('url') or '') for s in e['sources'])]
print("新华社work+wikisource url 残留:", len(xw), xw[:5])

# evaluation distribution and null
sc = Counter(e['evaluation']['score'] for e in evs)
print("\n评分分布(含null):", dict(sc))
print("null数:", sum(1 for e in evs if e['evaluation']['score'] is None))
# precision overall
print("总精度:", dict(Counter(e['gregorian']['precision'] for e in evs)))
print("总等级:", dict(Counter(e['evidence_grade'] for e in evs)))
