# -*- coding: utf-8 -*-
import json, io
d = json.load(open('events.sample.json', encoding='utf-8'))
ids = ['EVT-0065','EVT-0067','EVT-0074','EVT-0077','EVT-0080','EVT-0082','EVT-0085','EVT-0199',
       'EVT-0166','EVT-0168','EVT-0171','EVT-0172','EVT-0173','EVT-0179','EVT-0183','EVT-0184',
       'EVT-0185','EVT-0190','EVT-0192','EVT-0193','EVT-0196','EVT-0240','EVT-0243','EVT-0247',
       'EVT-0225','EVT-0198','EVT-0242','EVT-0248','EVT-0252','EVT-0256']
m = {e['id']: e for e in d['events']}
rows = []
for i in ids:
    e = m[i]
    g = e['gregorian']
    rows.append((i, e['name'], e['original_date']['text'], g['display'], g['precision']))
for r in rows:
    print('| %s | %s | %s | %s | %s |' % r)
print('count', len(rows))
