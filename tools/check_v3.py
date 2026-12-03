# -*- coding: utf-8 -*-
import json
d=json.load(open("research/oracle_cases/增删卜易_重切_v3_20260616.json",encoding="utf-8"))
c=d["cases"]
print("n=",len(c),"zhuang_ok=",sum(1 for r in c if r["装卦"]))
print("has_duan:",sum(1 for r in c if r.get("作者断语")),"has_result:",sum(1 for r in c if r.get("记载结果")))
