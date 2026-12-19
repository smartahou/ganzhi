# -*- coding: utf-8 -*-
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13f_audit as prev,r13m_audit as m,r13n_audit as n,r13p_audit as p
from yuanhai.tools.r9_external_strength import calendar_consistent
PATH="kb/supplemental/wealth_mode_challenge_r13s.json"
WORLDS=("H11","H13")
SOURCES=(*base.SOURCES,("R13m",m.PATH),("R13n",n.PATH),("R13p",p.PATH),("R13s",PATH))
def snapshot(pillars,dy=None,yr=None):
    c,g,pr,w=prev.predict(pillars,dy,yr)
    combos=exp.combination_worlds(g)
    out={}
    for k in WORLDS:
        kill=exp.killer_goal_projection(c,g,pr,w[k],exp.scoped_killer_use(c,g,pr,w[k]),combos)
        fol=exp.following_experiment(c,g,w[k],kill)
        mode=exp.mode_experiment(c,g,w[k],kill,fol)
        u=exp.purpose_experiment(c,g,pr,w[k])
        cap=exp.capacity_uncertainty(c,g,w[k],u["承受"])
        out[k]=exp.wealth_modes(c,g,w[k],u,cap,mode)
    return c,g,w,out
def predict(pillars,dy=None,yr=None):
    return snapshot(pillars,dy,yr)[3]
def run():
    seen=set();stats={m:Counter() for m in WORLDS};splits={};rows=[]
    for _,path in SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            pp=c["pillars"]
            if not all(pp) or tuple(pp) in seen or path in (base.q.PATH,m.PATH,n.PATH,p.PATH,PATH) and not calendar_consistent(pp):continue
            seen.add(tuple(pp))
            split="准留出" if path=="holdout/r5/manifest.json" else "新增电子本" if path in (m.PATH,n.PATH,p.PATH,PATH) else "开发"
            for k,x in predict(pp).items():
                rec={a+":"+v["模式"]:1 for a,v in x["模式"].items()}
                stats[k].update(rec);splits.setdefault(split,{m:Counter() for m in WORLDS})[k].update(rec)
    for c in json.loads((base.ROOT/PATH).read_text(encoding="utf8"))["cases"]:
        pp=c["pillars"];valid=calendar_consistent(pp)
        row={**c,"形式一致":valid}
        if valid:row["模型"]=predict(pp)
        rows.append(row)
    directions=[]
    for i in range(60):
        gz="甲乙丙丁戊己庚辛壬癸"[i%10]+"子丑寅卯辰巳午未申酉戌亥"[i%12]
        if gz[1] in "申酉":directions.append({"假设西方运":gz,"模型":predict(rows[1]["pillars"],gz)})
    return {"去重":len(seen),"统计":stats,"分组":splits,"端点":rows,"西方运敏感性":directions,
            "限制":"一明确从财眉批；A452明确任财；A456西方运承受受阻为阶段语境；余为身财旺/取用语境，非独立盲测"}
