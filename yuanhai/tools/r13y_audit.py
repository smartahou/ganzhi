# -*- coding: utf-8 -*-
"""R13y/z: route witnesses, guarded purpose and stage competition."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13s_audit as s,r13f_audit as prev
from yuanhai.tools.r9_external_strength import calendar_consistent
WORLDS=("H11","H13")
def snapshot(p,dy=None,yr=None):
    c,g,pr,w=prev.predict(p,dy,yr)
    u={m:exp.purpose_experiment(c,g,pr,w[m]) for m in WORLDS}
    cap={m:exp.capacity_uncertainty(c,g,w[m],u[m]["承受"]) for m in WORLDS}
    return c,g,pr,w,u,cap
def predict(p,dy=None,yr=None):
    c,g,pr,w,u,cap=snapshot(p,dy,yr)
    nc,ng,np,nw,nu,ncap=snapshot(p) if dy or yr else (c,g,pr,w,u,cap)
    combos=exp.combination_worlds(g);out={}
    for m in WORLDS:
        kill=exp.killer_goal_projection(c,g,pr,w[m],exp.scoped_killer_use(c,g,pr,w[m]),combos)
        km=exp.mode_experiment(c,g,w[m],kill,exp.following_experiment(c,g,w[m],kill))
        wd=exp.wealth_dependence(c,g,w[m],exp.wealth_modes(c,g,w[m],u[m],cap[m],km),km)
        med=exp.mediated_worlds(c,g,w[m])
        ad=exp.purpose_adjudication(c,g,w[m],u[m],cap[m],med,wd,km)
        d=exp.goal_integrity(ng,nw[m],nu[m],g,w[m])
        out[m]=exp.use_guard_experiment(c,g,w[m],u[m],cap[m],ad,med,d)
    return out
def run():
    seen=set();stats={m:Counter() for m in WORLDS};splits={}
    for _,path in s.SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or path in (base.q.PATH,s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) and not calendar_consistent(p):continue
            seen.add(tuple(p))
            split="准留出" if path=="holdout/r5/manifest.json" else "新增电子本" if path in (s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) else "开发"
            for m,x in predict(p).items():
                rec={k+":"+v:1 for k,v in x["模型"].items()}
                rec["有正路径"]=bool(x["正路径数"]);rec["有有限护用"]=bool(x["有限护用路径数"])
                stats[m].update(rec);splits.setdefault(split,{m:Counter() for m in WORLDS})[m].update(rec)
    raw=(base.ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    panel=[
        (460,"财厚矣","戊子 丁巳 甲辰 丙寅","戊午",None,"财","明确正向"),
        (460,"财厚矣","戊子 丁巳 甲辰 丙寅","己未",None,"财","同例正向"),
        (460,"失官去财","戊子 丁巳 甲辰 丙寅","壬戌",None,"财","明确受损"),
        (460,"见官星则凶","戊子 丁巳 甲辰 丙寅","辛酉",None,"财","官运不利语境"),
        (667,"官印两全","己卯 丁卯 丙辰 壬辰",None,None,"印官","共同取用"),
        (667,"癸亥运亦不妨","己卯 丁卯 丙辰 壬辰","癸亥",None,"印官","无妨语境"),
        (667,"庚申破印","己卯 丁卯 丙辰 壬辰","癸亥","庚申","印官","明确受损"),
        (661,"官印两全","戊戌 庚申 癸酉 庚申",None,None,"印官","共同取用"),
        (452,"身旺能当其财","辛丑 丁酉 丁巳 丁未",None,None,"财","承受语境"),
        (456,"不能胜其财","庚申 乙酉 丙申 丙申",None,None,"财","承受受阻语境"),
        (665,"财能冲印","甲寅 庚午 戊戌 壬子",None,None,"印","明确受损"),
        (1022,"七杀来剋身","庚子 戊寅 戊子 丁巳",None,None,"印","生扶受扰非主用")
    ]
    score={m:Counter() for m in WORLDS};rows=[]
    for line,anchor,p,dy,yr,want,scope in panel:
        assert anchor in raw[line-1],(line,anchor)
        x=predict(p.split(),dy,yr)
        for m,v in x.items():
            for k,z in v["模型"].items():
                result="弃权" if z=="欠定" else "目标相容" if z==want else "部分" if want=="印官" and z=="印" else "目标不同"
                if scope=="明确受损":
                    result="仍试支持" if z==want else "弃权" if z=="欠定" else "其他目标"
                score[m][scope+":"+k+":"+result]+=1
        # Full exact witnesses are retained in archive, not used as labels.
        rows.append({"行":line,"锚点":anchor,"四柱":p,"岁运":[dy,yr],"口径":scope,"目标":want,"模型":x})
    return {"去重":len(seen),"统计":stats,"分组":splits,"端点":rows,"评分":score,
            "限制":"原典受损不等于目标改变，仍试支持是风险不是精确负标签；L3强攻击代理未证充分；同例阶段非独立，历史基线不改"}
