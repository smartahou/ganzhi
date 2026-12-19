# -*- coding: utf-8 -*-
"""R14a/b: compare new matching mechanisms to frozen numeric baselines."""
import json
from collections import Counter
from yuanhai.engine import experimental_r14 as new,experimental_r13 as old
from yuanhai.tools import r13b_audit as base,r13ab_audit as ab,r13ag_audit as ag,r13f_audit as f,r12e_strength_audit as labels
from yuanhai.tools.r9_external_strength import calendar_consistent
WORLDS=("H11","H13")
def predict(p,dy=None,yr=None):
    c,g,pr,w=f.predict(p,dy,yr)
    out={}
    for m in WORLDS:
        a=new.strength(c,g,w[m])
        b=old.burden_experiment(c,g,w[m])["模型"]
        out[m]={"模型":{**{k:v["旺衰"] for k,v in b.items()},**a["模型"]},
                "匹配":a}
    return out,new.concentration(c,g)
def run():
    known=ab.known()
    for path in (ab.PATH,ag.PATH):
        known|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"] if calendar_consistent(x["pillars"])}
    stats={m:Counter() for m in WORLDS};risks=Counter()
    command_sensitive=Counter()
    for p in sorted(known):
        x,q=predict(p)
        for m,v in x.items():
            stats[m].update({k+":"+z:1 for k,z in v["模型"].items()})
            command_sensitive[m]+=len(set(v["匹配"]["候选司权逐结果"].values()))>1
        for k in ("N5","N6"):risks[k]+=any(a["模型"][k] for a in q["逐病象"])
    score={m:Counter() for m in WORLDS};rows=[]
    labels_=[r for r in labels.run()["逐例"] if r["分组"] in ("A明确全局","A明确全局（旧R5补标签）","异本明确（暂校读）","新增明确（评注）")]
    for r in labels_:
        x,_=predict(r["四柱"])
        for m,v in x.items():
            for k,z in v["模型"].items():
                score[m][k+":"+("吻合" if z==r["标签"] else "冲突" if z in ("旺","弱") else "弃权")]+=1
        rows.append({**r,"模型":x})
    panel=json.loads((base.ROOT/ag.PATH).read_text(encoding="utf8"))["cases"]
    endpoints=[];risk_score=Counter()
    for r in panel:
        x,q=predict(r["pillars"],r["dy"],r["yr"])
        for a in q["逐病象"]:
            if a["病象"] in r["labels"]:
                for k,z in a["模型"].items():risk_score[k+":"+("命中" if z else "未命中")]+=1
        endpoints.append({**r,"匹配":x,"积聚":q})
    return {"去重":len(known),"统计":stats,"司权敏感":command_sensitive,"明确旺衰数":len(rows),"旺衰评分":score,"旺衰逐例":rows,
            "风险盘":risks,"病象评分":risk_score,"病象端点":endpoints,
            "限制":"旧明确14标签及8病象均已见；N5/6非充分损伤；V5有限情景一致而非实际司权，未修改L16或严格默认。"}
