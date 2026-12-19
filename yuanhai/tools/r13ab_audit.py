# -*- coding: utf-8 -*-
"""R13ab: new evidence applied to *unchanged* L1–L7.
The evidence is neither an input to the models nor a true blind holdout."""
import json
from collections import Counter
from yuanhai.tools import r13b_audit as base,r13s_audit as s,r13y_audit as y,r13aa_audit as aa
from yuanhai.tools.r9_external_strength import calendar_consistent
PATH="kb/supplemental/guard_challenge_r13ab.json"
WORLDS=("H11","H13")
def known():
    seen=set()
    for _,path in s.SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if all(p) and (path not in (base.q.PATH,s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) or calendar_consistent(p)):
                seen.add(tuple(p))
    return seen
def run():
    seen=known()
    panel=json.loads((base.ROOT/PATH).read_text(encoding="utf8"))
    rows=[];score={m:Counter() for m in WORLDS}
    added=set()
    for case in panel["cases"]:
        p=case["pillars"];dy=case["dayun"];yr=case["year"]
        valid=calendar_consistent(p)
        row={**case,"形式一致":valid,"旧107已见":tuple(p) in seen}
        if valid:
            if tuple(p) not in seen:added.add(tuple(p))
            guard=y.predict(p,dy,yr);reserve=aa.predict(p,dy,yr)
            c,g,pr,w,u,cap=y.snapshot(p,dy,yr)
            row["模型"]={}
            for m in WORLDS:
                a,b=guard[m],reserve[m]
                models={**a["模型"],**b["模型"]}
                target=case["target"]
                fam=lambda z: set(("印","官")) if z=="印官" else set() if z=="欠定" else {z}
                if target:
                    for k,v in models.items():
                        verdict="弃权" if v=="欠定" else "范围相容" if target in fam(v) else "目标不同"
                        score[m][case["kind"]+":"+k+":"+verdict]+=1
                    for k,v in (("P3",u[m]["目标"]["P3"]),("P5",a["目标"])):
                        score[m][case["kind"]+":"+k+":"+("范围相容" if target in v else "弃权" if not v else "目标不同")]+=1
                row["模型"][m]={"P3":u[m]["目标"]["P3"],"P5":a["目标"],"C4":cap[m]["结果"],"L":models,
                                  "风险":b["支持损伤双轴"],"正路径":a["正路径数"],"有限护用":a["有限护用路径数"],
                                  "原局十神":sorted({n["十神"] for n in g["载体"] if n["position"] in ("年","月","日","时")}),
                                  "月本气":u[m]["月令本气族"],"月干":u[m]["月干族"]}
        rows.append(row)
    return {"冻结引擎":panel["frozen_engine_ref"],"旧盘":len(seen),"新增合法去重":len(added),
            "扩展":len(seen|added),"端点":rows,"分层评分":score,"异文":panel["variants"],
            "限制":"正官/食神专篇范围不是唯一用神或明确成格标签；原典正反端点不同语义；先冻结算法再取证，但非真正独立盲测；不将失配覆盖直接算错误"}
