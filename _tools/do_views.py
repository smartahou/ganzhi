# -*- coding: utf-8 -*-
import subprocess, sys, os
root = r'C:\projects\ganzhi'; t = os.path.join(root,'tools')
for script in ['build_viewer.py','build_dial.py']:
    p = subprocess.run([sys.executable, os.path.join(t,script)], cwd=t, capture_output=True, text=True, encoding='utf-8')
    print("=== %s EXIT %d ===" % (script, p.returncode))
    print((p.stdout or '')[-800:])
    if p.stderr: print("[ERR]", p.stderr[-1500:])
# check meta counts in rebuilt file
import json
d=json.load(open(os.path.join(root,'events.sample.json'),encoding='utf-8'))
print("\nevaluated:", d['meta']['counts'].get('evaluated'), "unevaluated:", d['meta']['counts'].get('unevaluated'))
import os as _o
for f in ['index.html','dial.html']:
    print(f, _o.path.getsize(os.path.join(root,f)), "bytes")
