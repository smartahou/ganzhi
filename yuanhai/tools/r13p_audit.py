# -*- coding: utf-8 -*-
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13f_audit as prev,r13m_audit as m,r13n_audit as n
from yuanhai.tools.r9_external_strength import calendar_consistent
PATH="kb/supplemental/follow_challenge_r13p.json"
WORLDS=("H11","H13")
def predict(p,dy=None,yr=None):
    c,g,pr,w=prev.predict(p,dy,yr)
    combos=exp.combination_worlds(g)
    return {k:exp.following_experiment(c,g,w[k],exp.killer_goal_projection(c,g,pr,w[k],exp.scoped_killer_use(c,g,pr,w[k]),combos)) for k in WORLDS}
def run():
    seen=set(); stats={m:Counter() for m in WORLDS}; splits={}
    for _,path in (*base.SOURCES,("R13m",m.PATH),("R13n",n.PATH)):
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or path in (base.q.PATH,m.PATH,n.PATH) and not calendar_consistent(p):continue
            seen.add(tuple(p))
            split="准留出" if path=="holdout/r5/manifest.json" else "新增电子本" if path in (m.PATH,n.PATH) else "开发"
            for k,x in predict(p).items():
                rec={f"{a}:{v}":1 for a,v in x["模型"].items()}
                stats[k].update(rec);splits.setdefault(split,{m:Counter() for m in WORLDS})[k].update(rec)
    rows=[];score={m:Counter() for m in WORLDS}
    for c in json.loads((base.ROOT/PATH).read_text(encoding="utf8"))["cases"]:
        p=c["pillars"];valid=calendar_consistent(p)
        row={**c,"形式一致":valid,"旧102已见":tuple(p) in seen}
        if valid:
            row["模型"]=predict(p)
            for k,x in row["模型"].items():
                for a,v in x["模型"].items():
                    score[k][("明确从杀" if c["label"]=="从杀" else "机制对照")+":"+a+":"+("弃权" if v=="欠定" else "吻合" if v==c["label"] else "冲突")]+=1
        rows.append(row)
    return {"基线":len(seen),"统计":stats,"分组":splits,"评分":score,"逐例":rows,
            "限制":"三个明确从杀均是同源评注；其余为不同功能机制对照，不是明确否从；无独立盲测。"}
