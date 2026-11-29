# -*- coding: utf-8 -*-
import json, re, io

d = json.load(open(r'C:\projects\ganzhi\events.sample.json', encoding='utf-8'))
evs = d['events']
byid = {e['id']: e for e in evs}

def dump(name, items, fields):
    with open(r'C:\projects\ganzhi\_tools\%s.txt' % name, 'w', encoding='utf-8') as f:
        for e in items:
            row = " | ".join(str(fn(e)) for fn in fields)
            f.write(row + "\n")
    print(name, len(items))

# 75 Xinhua->wikisource
B = [e for e in evs if any('新华社' in (s.get('work') or '') for s in e.get('sources', []))]
dump('xinhua75', B, [
    lambda e: e['id'],
    lambda e: e['name'],
    lambda e: e['gregorian']['start']['year'],
    lambda e: e['original_date']['text'][:60],
])

# precision candidates: 公历, text has M月D日 (arabic or chinese), precision year
md_re = re.compile(r'(\d{3,4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日')
cn_re = re.compile(r'[正一二三四五六七八九十]{1,3}月[初]?[一二三四五六七八九十]{1,3}日')
def has_md(t):
    return bool(md_re.search(t) or cn_re.search(t))
A = [e for e in evs if e['gregorian']['precision']=='year' and e['original_date'].get('calendar')=='公历' and has_md(e['original_date'].get('text',''))]
dump('precision_cand', A, [
    lambda e: e['id'],
    lambda e: e['name'],
    lambda e: e['gregorian']['start']['year'],
    lambda e: e['original_date']['text'],
])

# 703 unevaluated
U = [e for e in evs if e['evaluation'].get('score') is None]
with open(r'C:\projects\ganzhi\_tools\unevaluated.txt','w',encoding='utf-8') as f:
    for e in U:
        f.write("%s | %s | %s | %s | %s\n" % (e['id'], e['name'], e['period'], e['category'], (e.get('notes') or '')[:70]))
print('unevaluated', len(U))

# overlap A vs B
sA=set(e['id'] for e in A); sB=set(e['id'] for e in B)
print('A',len(A),'B',len(B),'A&B',len(sA&sB),'A only',len(sA-sB),'B only',len(sB-sA))
