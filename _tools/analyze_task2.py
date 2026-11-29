# -*- coding: utf-8 -*-
import json, re

d = json.load(open(r'C:\projects\ganzhi\events.sample.json', encoding='utf-8'))
evs = d['events']

# Group A: original_date.calendar == 公历, text has explicit Y年M月D日, precision==year
md_re = re.compile(r'(\d{3,4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日')
cn = {'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10}
def has_md(text):
    if md_re.search(text):
        return True
    # chinese numeral month day e.g. 九月十五日
    if re.search(r'[正一二三四五六七八九十]{1,3}月[初]?[一二三四五六七八九十]{1,3}日', text):
        return True
    return False

A = []
for e in evs:
    od = e['original_date']
    if e['gregorian']['precision'] != 'year':
        continue
    if od.get('calendar') == '公历' and has_md(od.get('text','')):
        A.append(e)
print("Group A (公历 text has M月D日, precision=year):", len(A))
idsA = [e['id'] for e in A]
print("id range:", idsA[0], "...", idsA[-1])
# show those NOT containing 新华社
nonxh = [e for e in A if not any('新华社' in (s.get('work') or '') for s in e.get('sources',[]))]
print("A without 新华社:", len(nonxh), [e['id'] for e in nonxh])
xhA = [e for e in A if any('新华社' in (s.get('work') or '') for s in e.get('sources',[]))]
print("A with 新华社:", len(xhA))

# Group B: 新华社 work events
B = [e for e in evs if any('新华社' in (s.get('work') or '') for s in e.get('sources',[]))]
print("\nGroup B (新华社 work):", len(B))
# of which url wikisource
Bws = [e for e in B if any('wikisource' in (s.get('url') or '') for s in e.get('sources',[]))]
print("B with wikisource url:", len(Bws))
Bnotws = [e for e in B if not any('wikisource' in (s.get('url') or '') for s in e.get('sources',[]))]
print("B NOT wikisource:", len(Bnotws))
for e in Bnotws[:10]:
    print("   ", e['id'], e['name'], [s.get('url') for s in e['sources']])

# distribution of ids in A and B
def rng(ids):
    return f"{ids[0]}..{ids[-1]}"
print("\nA ids:", rng(idsA))
print("B ids:", rng([e['id'] for e in B]))

# Are A and B identical sets?
setA=set(idsA); setB=set(e['id'] for e in B)
print("\nA==B?", setA==setB, " A-B:", sorted(setA-setB), " B-A:", sorted(setB-setA))
