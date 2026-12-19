# -*- coding: utf-8 -*-
"""R13ag: risk model comparison and role-normalized feature collision."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13ab_audit as ab,r13af_audit as af
from yuanhai.tools.r9_external_strength import calendar_consistent
PATH="kb/supplemental/accumulation_challenge_r13ag.json"
MODELS=("N1","N2","N3","N4")
def predict(p,dy=None,yr=None):
    c,g=base.graph(p,dy,yr)
    return exp.accumulation_experiment(c,g)
def run():
    known=ab.known()
    previous=json.loads((base.ROOT/ab.PATH).read_text(encoding="utf8"))["cases"]
    known|={tuple(x["pillars"]) for x in previous if calendar_consistent(x["pillars"])}
    panel=json.loads((base.ROOT/PATH).read_text(encoding="utf8"))["cases"]
    added={tuple(x["pillars"]) for x in panel if calendar_consistent(x["pillars"])}-known
    allp=known|added
    stats=Counter();score=Counter();rows=[];collision=[]
    groups={}
    for p in sorted(allp):
        x=predict(p)
        vec=tuple(tuple(z) for z in x["角色锚向量"].values())
        groups.setdefault(vec,[]).append(p)
        for m in MODELS:
            stats[m+":有风险"]+=any(v["模型"][m] for v in x["逐病象"])
            stats[m+":印双风险"]+=x["印积聚双向风险"][m]
    for x in panel:
        p=x["pillars"]
        if not calendar_consistent(p):continue
        v=predict(p,x["dy"],x["yr"])
        lookup={a["病象"]:a for a in v["逐病象"]}
        for m in MODELS:
            for q in x["labels"]:
                score[m+":"+("命中" if lookup[q]["模型"][m] else "未命中")]+=1
        old=af.predict(p,x["dy"],x["yr"])
        trials={m:exp.overload_use_trial(v,z) for m,z in old.items()}
        rows.append({**x,"旧118":tuple(p) in known,"模型":v,"主用风险":trials})
    a=next(x for x in rows if x["id"]=="R12D-01")
    b=next(x for x in rows if x["id"]=="A661")
    same=a["模型"]["角色锚向量"]==b["模型"]["角色锚向量"]
    return {"旧盘":len(known),"新合法去重":len(added),"去重":len(allp),"统计":stats,"正病象评分":score,"端点":rows,
            "锚向量碰撞":{"相同":same,"两例":[a["pillars"],b["pillars"]],
                          "向量":a["模型"]["角色锚向量"],"全藏向量":[a["模型"]["角色全藏向量"],b["模型"]["角色全藏向量"]],
                          "同向量组规模":sum(len(v) for v in groups.values() if len(v)>1),
                          "限制":"角色锚分布完全相同不能区分两个文本语境；二者不是同粒度明示正反标签，不由此证明所有模型不可能。"},
            "限制":"病象8项来自6个命局/阶段，标签非独立；命中风险非充分损伤；L17硬否决对照用于反证；不把正向生扶标签当全部病象负例"}
