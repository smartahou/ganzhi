# -*- coding: utf-8 -*-
import json
d=json.load(open("research/六爻独立验证集_输入_20261203.json",encoding="utf-8"))
print("meta:",json.dumps(d.get("meta",{}),ensure_ascii=False)[:400])
for c in d["cases"]:
    print("\n##",c["id"])
    for k in ["source","url","question","month","day","hex","changed","moving","yongshen","unknown"]:
        v=c.get(k)
        if k=="h1_input": continue
        print("  %s=%s"%(k,json.dumps(v,ensure_ascii=False) if not isinstance(v,str) else v))
