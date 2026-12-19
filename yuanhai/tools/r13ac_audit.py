# -*- coding: utf-8 -*-
"""R13ac: independent officer/food route and competition; labels post-hoc."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13y_audit as y,r13ab_audit as ab
from yuanhai.tools.r9_external_strength import calendar_consistent
WORLDS=("H11","H13")
def predict(p,dy=None,yr=None):
    c,g,pr,w,u,cap=y.snapshot(p,dy,yr)
    nc,ng,np,nw,nu,ncap=y.snapshot(p) if dy or yr else (c,g,pr,w,u,cap)
    combos=exp.combination_worlds(g);out={}
    for m in WORLDS:
        kill=exp.killer_goal_projection(c,g,pr,w[m],exp.scoped_killer_use(c,g,pr,w[m]),combos)
        km=exp.mode_experiment(c,g,w[m],kill,exp.following_experiment(c,g,w[m],kill))
        wd=exp.wealth_dependence(c,g,w[m],exp.wealth_modes(c,g,w[m],u[m],cap[m],km),km)
        med=exp.mediated_worlds(c,g,w[m])
        ad=exp.purpose_adjudication(c,g,w[m],u[m],cap[m],med,wd,km)
        d=exp.goal_integrity(ng,nw[m],nu[m],g,w[m])
        guard=exp.use_guard_experiment(c,g,w[m],u[m],cap[m],ad,med,d)
        rg=exp.reserve_guard_experiment(c,g,guard,ad)
        out[m]=exp.officer_food_experiment(c,g,w[m],u[m],med,ad,rg)
    return out
def run():
    known=ab.known();panel=json.loads((base.ROOT/ab.PATH).read_text(encoding="utf8"))["cases"]
    allp=known|{tuple(x["pillars"]) for x in panel if calendar_consistent(x["pillars"])}
    stats={m:Counter() for m in WORLDS};splits={};rows=[]
    for p in sorted(allp):
        split="旧107" if p in known else "新挑战"
        for m,v in predict(p).items():
            rec={k+":"+z:1 for k,z in {**v["模型"],**v["官竞争"],**v["食神专旺"]["模型"]}.items()}
            rec.update({"月主官":v["官提名"]["主气"],"月内官":v["官提名"]["月内"],
                        "食专入口":v["食神专旺"]["入口"],"新裁决":v["模型"]["L7"]=="欠定" and v["模型"]["L10"]!="欠定",
                        "旧正断撤回":v["模型"]["L7"]!="欠定" and v["模型"]["L10"]=="欠定"})
            stats[m].update(rec);splits.setdefault(split,{k:Counter() for k in WORLDS})[m].update(rec)
    score={m:Counter() for m in WORLDS}
    for x in panel:
        if not calendar_consistent(x["pillars"]):continue
        v=predict(x["pillars"],x["dayun"],x["year"])
        for m,a in v.items():
            target=x["target"]
            if target:
                for k,z in {**a["模型"],**a["官竞争"],**a["食神专旺"]["模型"]}.items():
                    f=set(("印","官")) if z=="印官" else set() if z=="欠定" else {z}
                    score[m][x["kind"]+":"+k+":"+("弃权" if not f else "范围相容" if target in f else "目标不同")]+=1
        rows.append({**x,"模型":v})
    return {"去重":len(allp),"统计":stats,"分组":splits,"端点":rows,"评分":score,
            "限制":"O/FD与L新试断同源开发后检验；正官列例只是范围，官混杂/冲/承受未证；不得将食神专旺字面受扰直接等同全局破格"}
