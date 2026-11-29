# -*- coding: utf-8 -*-
import json, re
d = json.load(open(r'C:\projects\ganzhi\events.sample.json', encoding='utf-8'))
evs = d['events']
md_ar = re.compile(r'(\d{3,4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日')
cn_md = re.compile(r'[正一二三四五六七八九十]{1,3}月[初]?[一二三四五六七八九十]{1,3}日')
def has_ar(t): return bool(md_ar.search(t))
def has_cn(t): return bool(cn_md.search(t))
A=[e for e in evs if e['gregorian']['precision']=='year' and e['original_date'].get('calendar')=='公历' and (has_ar(e['original_date']['text']) or has_cn(e['original_date']['text']))]
ar=[e for e in A if has_ar(e['original_date']['text'])]
cn_only=[e for e in A if not has_ar(e['original_date']['text']) and has_cn(e['original_date']['text'])]
print("A total",len(A),"arabic",len(ar),"cn-only",len(cn_only))
print("cn-only ids:")
for e in cn_only: print("  ",e['id'],e['name'],'|',e['original_date']['text'][:40])
# also count events whose text has full arabic but maybe also month-only like "1983年" excluded already
# check events with year precision, calendar 公历, text containing 月 but no 日
mon_ar = re.compile(r'(\d{3,4})\s*年\s*(\d{1,2})\s*月')
m_only=[e for e in evs if e['gregorian']['precision']=='year' and e['original_date'].get('calendar')=='公历' and mon_ar.search(e['original_date']['text']) and not md_ar.search(e['original_date']['text'])]
print("month-only (arabic) year-prec:",len(m_only))
for e in m_only: print("  M",e['id'],e['name'],'|',e['original_date']['text'][:40])
