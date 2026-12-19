# -*- coding: utf-8 -*-
"""R13ad: alternative reference frames and a compatible joint-use correction."""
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
        of=exp.officer_food_experiment(c,g,w[m],u[m],med,ad,rg)
        out[m]=exp.transformed_use_experiment(c,g,w[m],u[m],cap[m],ad,of)
    return out
def run():
    known=ab.known()
    panel=json.loads((base.ROOT/ab.PATH).read_text(encoding="utf8"))["cases"]
    allp=known|{tuple(x["pillars"]) for x in panel if calendar_consistent(x["pillars"])}
    stats={m:Counter() for m in WORLDS};changed=[]
    for p in sorted(allp):
        x=predict(p)
        for m,v in x.items():
            rec={k+":"+z:1 for k,z in {**v["模型"],**v["模式"]}.items()}
            rec.update({"有化象坐标":bool(v["化出坐标"]),"原局食伤全局":bool(v["原局食伤全局"]),
                        "同族兼容修复":v["同族兼容修复"],
                        "L12新裁决":v["模型"]["L11"]=="欠定" and v["模型"]["L12"]!="欠定",
                        "L13新裁决":v["模型"]["L11"]=="欠定" and v["模型"]["L13"]!="欠定"})
            stats[m].update(rec)
        if any(v["模型"]["L10"]!=v["模型"]["L13"] or v["模式"]["QF3"]!="欠定" for v in x.values()):
            changed.append({"四柱":p,"旧107":p in known,"模型":x})
    target=next(x for x in panel if x["id"]=="R13AB-M1")
    pp=target["pillars"];natal=predict(pp)
    phases=[];phase_stats={m:Counter() for m in WORLDS}
    for i in range(60):
        gz="甲乙丙丁戊己庚辛壬癸"[i%10]+"子丑寅卯辰巳午未申酉戌亥"[i%12]
        x=predict(pp,gz)
        for m,v in x.items():phase_stats[m].update({k+":"+z:1 for k,z in {**v["模型"],**v["模式"]}.items()})
        phases.append({"假设运":gz,"模型":x})
    return {"去重":len(allp),"统计":stats,"变化":changed,"原典端点":{"四柱":pp,"原局":natal,"阶段统计":phase_stats,"反事实":phases},
            "限制":"M1为单个已见注释；60运是合成敏感性；QF3可能是无化合的竞争机制；不能通过覆盖选优，原财试断不等于真化或实际承受"}
