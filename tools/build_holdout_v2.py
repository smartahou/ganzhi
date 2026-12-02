# -*- coding: utf-8 -*-
import json,hashlib
v2=json.load(open("research/oracle_cases/原典六爻案例库_v2_20260616.json",encoding="utf-8"))
out={"meta":{"note":"盲测输入v2：仅客观输入；不含原文断/结果/机制/研究者推演/用神择法。用神由推演方按原典规则自取。","frozen_date":"2026-06-16",
 "source_guard":"与DeepSeek OC集去重后剩余；ZX-015日辰缺干，旬空不可定，标注unknown。"},
 "cases":[]}
for c in v2["cases"]:
    if c.get("split")!="holdout": continue
    item={"id":c["id"],"source":c.get("source"),"q":c["q"],"ben":c["ben"],"bian":c["bian"],
          "dong":c["dong"],"shi":c["shi"],"ying":c["ying"],"liuyao":c["liuyao"],
          "month":c["month"],"day":c["day"]}
    note=c.get("audit",{}).get("待核")
    if note: item["unknown"]=note
    out["cases"].append(item)
p="research/oracle_cases/原典六爻案例库_留出输入_v2_20260616.json"
open(p,"w",encoding="utf-8").write(json.dumps(out,ensure_ascii=False,indent=1))
print("holdout v2 n=",len(out["cases"]),[x["id"] for x in out["cases"]])
print("sha256:",hashlib.sha256(open(p,'rb').read()).hexdigest())
