# -*- coding: utf-8 -*-
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13s_audit as s,r13f_audit as prev
from yuanhai.tools.r9_external_strength import calendar_consistent
WORLDS=("H11","H13")
def predict(p,dy=None,yr=None):
    c,g,pr,w=prev.predict(p,dy,yr)
    combos=exp.combination_worlds(g);out={}
    for m in WORLDS:
        kill=exp.killer_goal_projection(c,g,pr,w[m],exp.scoped_killer_use(c,g,pr,w[m]),combos)
        mode=exp.mode_experiment(c,g,w[m],kill,exp.following_experiment(c,g,w[m],kill))
        u=exp.purpose_experiment(c,g,pr,w[m])
        cap=exp.capacity_uncertainty(c,g,w[m],u["承受"])
        a=exp.wealth_modes(c,g,w[m],u,cap,mode)
        b=exp.wealth_dependence(c,g,w[m],a,mode)
        out[m]={"W1–3":a,"W4–6":b}
    return out
def run():
    seen=set();stats={m:Counter() for m in WORLDS};splits={}
    for _,path in s.SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or path in (base.q.PATH,s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) and not calendar_consistent(p):continue
            seen.add(tuple(p)); split="准留出" if path=="holdout/r5/manifest.json" else "新增电子本" if path in (s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) else "开发"
            for m,x in predict(p).items():
                rec={a+":"+v["模式"]:1 for a,v in {**x["W1–3"]["模式"],**x["W4–6"]["模型"]}.items()}
                stats[m].update(rec);splits.setdefault(split,{m:Counter() for m in WORLDS})[m].update(rec)
    cases=json.loads((base.ROOT/s.PATH).read_text(encoding="utf8"))["cases"]
    rows=[{**c,"模型":predict(c["pillars"])} for c in cases if calendar_consistent(c["pillars"])]
    # Both textual charts have exactly the same first three pillars.
    stem="甲乙丙丁戊己庚辛壬癸";branches="子丑寅卯辰巳午未申酉戌亥"
    prefix=cases[1]["pillars"][:3]
    hours=[]
    for i,b in enumerate(branches):
        hour=stem[(2*(stem.index(prefix[2][0])%5)+i)%10]+b
        p=prefix+[hour]
        assert calendar_consistent(p)
        hours.append({"时柱":hour,"模型":predict(p)})
    return {"去重":len(seen),"统计":stats,"分组":splits,"端点":rows,"同前三柱12时辰":hours,
            "限制":"12时辰仅反事实；两原文来自不同篇章/时域；不把A456阶段难任等同明示原局否从；识典异文未校影印"}
