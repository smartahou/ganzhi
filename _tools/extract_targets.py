# -*- coding: utf-8 -*-
import re, io
s = open('tools/build_sample.py', encoding='utf-8').read()
ids = ['EVT-0065','EVT-0067','EVT-0074','EVT-0077','EVT-0080','EVT-0082','EVT-0085','EVT-0199',
       'EVT-0166','EVT-0168','EVT-0171','EVT-0172','EVT-0173','EVT-0179','EVT-0183','EVT-0184',
       'EVT-0185','EVT-0190','EVT-0192','EVT-0193','EVT-0196','EVT-0240','EVT-0243','EVT-0247',
       'EVT-0225','EVT-0198','EVT-0242','EVT-0248','EVT-0252','EVT-0256']
lines = s.splitlines()
out, cur, buf = [], None, []
for ln in lines:
    m = re.search(r'ev\(id="(EVT-\d+)"', ln)
    if m and m.group(1) in ids:
        cur = m.group(1); buf = [ln]; continue
    if cur:
        buf.append(ln)
        if ln.rstrip().endswith('),') and not ln.strip().startswith('ev('):
            out.append('\n'.join(buf)); cur = None; buf = []
io.open('_tools/target_defs.txt', 'w', encoding='utf-8').write('\n\n'.join(out))
print('printed', len(out), 'of', len(ids))
