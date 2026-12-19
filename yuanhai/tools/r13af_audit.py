# -*- coding: utf-8 -*-
"""R13af: direct officer authority, separate capacity and named mode."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13ab_audit as ab,r13y_audit as y
from yuanhai.tools.r9_external_strength import calendar_consistent
MODELS=("H11","H13","H14","H15")
def predict(p,dy=None,yr=None):
    c,g,pr,w,u,cap=y.snapshot(p,dy,yr)
    nc,ng,np,nw,nu,ncap=y.snapshot(p) if dy or yr else (c,g,pr,w,u,cap)
    combos=exp.combination_worlds(g);out={}
    sw={"H11":w["H11"],**exp.selective_soft_worlds(g,w["H11"],w["H13"])["世界"]}
    for m in MODELS:
        bm="H11" if m=="H11" else "H13"
        bw=w[bm]
        kill=exp.killer_goal_projection(c,g,pr,bw,exp.scoped_killer_use(c,g,pr,bw),combos)
        km=exp.mode_experiment(c,g,bw,kill,exp.following_experiment(c,g,bw,kill))
        wd=exp.wealth_dependence(c,g,bw,exp.wealth_modes(c,g,bw,u[bm],cap[bm],km),km)
        med=exp.mediated_worlds(c,g,bw)
        ad=exp.purpose_adjudication(c,g,bw,u[bm],cap[bm],med,wd,km)
        d=exp.goal_integrity(ng,nw[bm],nu[bm],g,bw)
        guard=exp.use_guard_experiment(c,g,bw,u[bm],cap[bm],ad,med,d)
        rg=exp.reserve_guard_experiment(c,g,guard,ad)
        old=exp.officer_food_experiment(c,g,bw,u[bm],med,ad,rg)
        fr=exp.transformed_use_experiment(c,g,bw,u[bm],cap[bm],ad,old)
        of=exp.officer_food_experiment(c,g,sw[m],u[bm],med,ad,rg)
        out[m]=exp.direct_officer_experiment(c,g,sw[m],of,fr,ad)
    return out
def run():
    known=ab.known();panel=json.loads((base.ROOT/ab.PATH).read_text(encoding="utf8"))["cases"]
    allp=known|{tuple(x["pillars"]) for x in panel if calendar_consistent(x["pillars"])}
    stats={m:Counter() for m in MODELS};changed=[]
    for p in sorted(allp):
        x=predict(p)
        for m,v in x.items():
            stats[m].update({k+":"+z for k,z in {**v["官竞争"],**v["模型"]}.items()})
            stats[m].update({"朝阳入口":v["六阴朝阳竞争"]["入口"],
                            "组合储备但旧未证":v["承载"]["组合储备试验"] and not v["承载"]["旧独立储备"]})
        if any(v["模型"]["L12"]!=v["模型"]["L16"] or v["六阴朝阳竞争"]["入口"] for v in x.values()):
            changed.append({"四柱":p,"模型":x})
    endpoints=[];score={m:Counter() for m in MODELS}
    selected=[x for x in panel if x["id"].startswith("R13AB-O")]
    selected += [{"id":"A458","pillars":"乙卯 癸未 辛酉 戊子".split(),"dayun":None,"year":None,"target":None,"kind":"财印语境兼朝阳季月"},
                 {"id":"A460","pillars":"戊子 丁巳 甲辰 丙寅".split(),"dayun":"辛酉","year":None,"target":None,"kind":"官运不利语境"},
                 {"id":"R12D01","pillars":"戊辰 戊午 庚辰 丁丑".split(),"dayun":None,"year":None,"target":None,"kind":"官无生意，非明示全局否官"}]
    for x in selected:
        if not calendar_consistent(x["pillars"]):continue
        pred=predict(x["pillars"],x["dayun"],x["year"])
        for m,v in pred.items():
            if x["target"]=="官":
                for k,z in {**v["官竞争"],**v["模型"]}.items():
                    score[m][k+":"+("相容" if z in ("官","印官") else "弃权" if z=="欠定" else "目标不同")]+=1
        endpoints.append({**x,"模型":pred})
    return {"去重":len(allp),"统计":stats,"变化":changed,"端点":endpoints,"范围评分":score,
            "限制":"七正官专篇仅范围，O7宽松组合储备需独立反例，原月冲/官杀并见风险保留；朝阳为模式竞争非全局用神证据"}
