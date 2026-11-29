# -*- coding: utf-8 -*-
import json, re
d = json.load(open(r'C:\projects\ganzhi\events.sample.json', encoding='utf-8'))
evs = d['events']
md_ar = re.compile(r'(\d{3,4})\s*年\s*(\d{1,2})\s*月\s*(\d{1,2})\s*日')
for e in evs:
    if e['gregorian']['precision']=='year' and e['original_date'].get('calendar')=='公历' and md_ar.search(e['original_date']['text']):
        print("%s | %s | %s" % (e['id'], e['name'], e['original_date']['text']))
