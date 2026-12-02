# -*- coding: utf-8 -*-
import json
p=r"research/oracle_cases/原典六爻案例库_v2_20260616.json"
d=json.load(open(p,encoding="utf-8"))
cases=d if isinstance(d,list) else (d.get("cases") or d.get("案例"))
if cases is None and isinstance(d,dict):
    print("top keys:",list(d.keys()))
    for k,v in d.items():
        if isinstance(v,list): cases=v; print("list key:",k,len(v)); break
print("n=",len(cases))
print("fields:",list(cases[0].keys()))
for cid in ["ZX-001","ZX-008","ZX-030","ZX-026","ZX-029","ZX-015","ZX-006"]:
    for c in cases:
        if c.get("id")==cid:
            print("\n===",cid,"===")
            print(json.dumps(c,ensure_ascii=False,indent=1)[:1800])
            break
