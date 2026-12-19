# -*- coding: utf-8 -*-
"""R13aa: seasonal wealth group reserve and synthetic phase stress test."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13s_audit as s,r13y_audit as y
from yuanhai.tools.r9_external_strength import calendar_consistent
WORLDS=("H11","H13")
def predict(p,dy=None,yr=None,natal=None):
    c,g,pr,w,u,cap=y.snapshot(p,dy,yr)
    if natal is None:natal=y.snapshot(p) if dy or yr else (c,g,pr,w,u,cap)
    nc,ng,np,nw,nu,ncap=natal
    combos=exp.combination_worlds(g);out={}
    for m in WORLDS:
        kill=exp.killer_goal_projection(c,g,pr,w[m],exp.scoped_killer_use(c,g,pr,w[m]),combos)
        km=exp.mode_experiment(c,g,w[m],kill,exp.following_experiment(c,g,w[m],kill))
        wd=exp.wealth_dependence(c,g,w[m],exp.wealth_modes(c,g,w[m],u[m],cap[m],km),km)
        med=exp.mediated_worlds(c,g,w[m])
        ad=exp.purpose_adjudication(c,g,w[m],u[m],cap[m],med,wd,km)
        d=exp.goal_integrity(ng,nw[m],nu[m],g,w[m])
        guard=exp.use_guard_experiment(c,g,w[m],u[m],cap[m],ad,med,d)
        out[m]=exp.reserve_guard_experiment(c,g,guard,ad)
    return out
def counts(x):
    r={k+":"+v:1 for k,v in x["模型"].items()}
    r.update({"全字齐":x["财局"]["原局全字齐"],"旧无冲":x["财局"]["旧无冲"],
              "财局新增支持":x["模型"]["L4"]=="欠定" and x["模型"]["L6"]=="财",
              "阶段撤回":x["模型"]["L6"]!="欠定" and x["模型"]["L7"]=="欠定",
              "双轴:"+x["支持损伤双轴"]:1})
    return r
def run():
    seen=set();stats={m:Counter() for m in WORLDS};splits={}
    new=[]
    for _,path in s.SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or path in (base.q.PATH,s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) and not calendar_consistent(p):continue
            seen.add(tuple(p))
            split="准留出" if path=="holdout/r5/manifest.json" else "新增电子本" if path in (s.m.PATH,s.n.PATH,s.p.PATH,s.PATH) else "开发"
            x=predict(p)
            for m,v in x.items():
                rec=counts(v)
                stats[m].update(rec);splits.setdefault(split,{m:Counter() for m in WORLDS})[m].update(rec)
            if any(v["模型"]["L4"]!=v["模型"]["L6"] for v in x.values()):
                new.append({"四柱":p,"来源层":split,"模型":x})
    panel=[("A452","辛丑 丁酉 丁巳 丁未","能当其财；不是完整无损标签"),
           ("A456","庚申 乙酉 丙申 丙申","不能胜财，西方运语境"),
           ("A460","戊子 丁巳 甲辰 丙寅","初运财厚及后运损财"),
           ("A667","己卯 丁卯 丙辰 壬辰","官印共同取用和阶段破印")]
    rows=[]
    for ident,p,scope in panel:
        pp=p.split();natal=y.snapshot(pp)
        natal_out=predict(pp,natal=natal)
        phases=[];phase_stats={m:Counter() for m in WORLDS}
        # 60 hypothetical luck pillars for each chart, not historical luck.
        for i in range(60):
            gz="甲乙丙丁戊己庚辛壬癸"[i%10]+"子丑寅卯辰巳午未申酉戌亥"[i%12]
            out=predict(pp,gz,natal=natal)
            for m,v in out.items():phase_stats[m].update(counts(v))
            phases.append({"假设运":gz,"模型":out})
        rows.append({"ID":ident,"四柱":pp,"口径":scope,"原局":natal_out,"阶段统计":phase_stats,"反事实":phases})
    return {"去重":len(seen),"统计":stats,"分组":splits,"新增支持盘":new,"端点":rows,
            "阶段反事实数":sum(len(x["反事实"]) for x in rows),
            "限制":"L6全字齐是已见构造假说；A452只明示任财非无损；240阶段是4个命局的合成敏感性，不是独立样本；不据财局否定实际攻击"}
