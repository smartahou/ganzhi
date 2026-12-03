# -*- coding: utf-8 -*-
import json
p="research/oracle_cases/增删卜易_新增占例_未阅留出_20260616.json"
d=json.load(open(p,encoding="utf-8"))
print("top type",type(d).__name__)
if isinstance(d,dict): print("keys",list(d.keys()))
cases=d["cases"] if isinstance(d,dict) and "cases" in d else d
print("n=",len(cases))
print("entry keys:",list(cases[0].keys()))
for c in cases[:4]:
    print("\n---",c.get("id"))
    for k,v in c.items():
        print("   %s: %s"%(k,str(v)[:110]))
for c in cases:
    cid=c.get("id")
    if cid in ("NU-002","NU-003","NU-004","NU-005"):
        print("\n==== %s ===="%cid)
        for k,v in c.items():
            print("  [%s] %s"%(k,str(v)[:500]))
