# -*- coding: utf-8 -*-
import subprocess, sys, json, os
os.chdir(r'C:\projects\ganzhi')
p = subprocess.run([sys.executable, r'_tools\eval_gen.py'], capture_output=True, text=True, encoding='utf-8')
print("EXIT", p.returncode)
print(p.stdout)
if p.stderr: print("ERR", p.stderr[-2000:])
# review examples per score
d = json.load(open(r'events.sample.json', encoding='utf-8'))
byid = {e['id']: e for e in d['events']}
ov = json.load(open(r'tools\eval_overlay.json', encoding='utf-8'))['evaluations']
from collections import defaultdict
buckets = defaultdict(list)
for eid, it in ov.items():
    buckets[str(it['score'])].append((eid, byid[eid]['name'], byid[eid]['category']))
for k in ['2','1','0','null','-2']:
    print("\n### score", k, "n=", len(buckets.get(k,[])))
    for eid,name,cat in buckets.get(k,[])[:12]:
        print("  ", cat, eid, name)
