# -*- coding: utf-8 -*-
import subprocess, sys, json, os
os.chdir(r'C:\projects\ganzhi')
p = subprocess.run([sys.executable, r'_tools\eval_gen.py'], capture_output=True, text=True, encoding='utf-8')
print("EXIT", p.returncode); print(p.stdout)
if p.stderr: print("ERR", p.stderr[-1500:])
ov = json.load(open(r'tools\eval_overlay.json', encoding='utf-8'))
print("counts:", ov['counts'])
d = json.load(open(r'events.sample.json', encoding='utf-8'))
byid = {e['id']: e for e in d['events']}
from collections import defaultdict
bk = defaultdict(list)
for eid, it in ov['evaluations'].items():
    bk[str(it['score'])].append((byid[eid]['category'], eid, byid[eid]['name']))
for k in ['0','null']:
    print("\n### score", k, "n=", len(bk.get(k, [])))
    for cat,eid,name in bk.get(k, [])[:20]:
        print("  ", cat, eid, name)
