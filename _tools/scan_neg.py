# -*- coding: utf-8 -*-
import json, re
d = json.load(open(r'C:\projects\ganzhi\events.sample.json', encoding='utf-8'))
U = [e for e in d['events'] if e['evaluation'].get('score') is None]
neg = ('焚','坑','狱','禁','毁','屠','灭佛','灭法','圈地','夺','废','罢','钳','党锢','株','流','贬','卖国','割地','赔','苛','暴','诛','夷','徙','掠','盗','掠')
print("=== NEGATIVE-looking names ===")
for e in U:
    if any(k in e['name'] for k in neg):
        print("%s | %s | %s | %s" % (e['category'], e['id'], e['name'], (e.get('notes') or '')[:50]))
print("\n=== 灾害 ===")
for e in U:
    if e['category']=='灾害':
        print("%s | %s" % (e['id'], e['name']))
print("\n=== 政治 (all) ===")
for e in U:
    if e['category']=='政治':
        print("%s | %s | %s" % (e['id'], e['name'], (e.get('notes') or '')[:40]))
