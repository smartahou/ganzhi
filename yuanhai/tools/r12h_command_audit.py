# -*- coding: utf-8 -*-
"""R12h: compare old vs scanned command across the frozen development library."""
import json
from pathlib import Path
from collections import Counter
from yuanhai.engine import paipan,command_scan,month_family
from yuanhai.tools import r12a_joint_audit as old, r12d_quality_audit as quality, r12e_strength_audit as strength
from yuanhai.tools.r9_external_strength import calendar_consistent
ROOT=Path(__file__).resolve().parents[1]
def run():
    seen=set(); rows=[]
    for _,path in old.BASE+(("R11x",old.EXTRA),("R12d",quality.PATH),("R12e",strength.PATH)):
        for c in json.loads((ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or (path==quality.PATH and not calendar_consistent(p)):
                continue
            seen.add(tuple(p))
            chart=paipan.build_chart_from_pillars(p)
            new=command_scan.for_chart(chart)
            previous=month_family.inspect(chart)
            rows.append({"id":c["id"],"月支":new["月支"],"旧类别":previous["已列类别并集"],
                         "新类别":new["六格类别并集"],"旧唯一":previous["跨已列读法唯一类别"],
                         "新唯一":new["已列唯一六格"],"方向唯一":new["已列唯一五行方向"],
                         "时点候选":new["时点候选"],
                         "命名无实体":[r["命名干"] for r in new["命名与真实载体"]
                                      if not r["月藏同干"] and not r["其他同干载体"] and not r["日主自身同干"]],
                         "月藏外同干实见":[r["命名干"] for r in new["命名与真实载体"]
                                      if not r["月藏同干"] and r["其他同干载体"]]})
    return {"盘数":len(rows),"扩展类别盘":sum(bool(set(r["新类别"])-set(r["旧类别"])) for r in rows),
            "旧唯一六格":sum(bool(r["旧唯一"]) for r in rows),
            "新唯一六格":sum(bool(r["新唯一"]) for r in rows),
            "唯一五行方向":sum(bool(r["方向唯一"]) for r in rows),
            "命名无实体盘":sum(bool(r["命名无实体"]) for r in rows),
            "月藏外同干实见盘":sum(bool(r["月藏外同干实见"]) for r in rows),
            "有真实时点候选":sum(r["时点候选"] is not None for r in rows),
            "逐月":dict(Counter(r["月支"] for r in rows)),"逐盘":rows,
            "限制":"四柱开发库没有节后具体时刻，不补造时点；结构唯一不等于实际取格。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
