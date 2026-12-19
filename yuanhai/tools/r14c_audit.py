# -*- coding: utf-8 -*-
"""R14c: independent rooted reserve vs direct attack, with old strength and wealth capacity frozen."""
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
        match=new.strength(c,g,w[m])
        x=new.independent_reserve(c,g,w[m],match)
        purpose=old.purpose_experiment(c,g,pr,w[m])
        cap=old.capacity_uncertainty(c,g,w[m],purpose["承受"])
        out[m]={**x,"C4任财":cap["结果"]}
    return out
def run():
    known=ab.known()
    for path in (ab.PATH,ag.PATH):
        known|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"] if calendar_consistent(x["pillars"])}
    stats={m:Counter() for m in WORLDS};phase=[]
    for p in sorted(known):
        x=predict(p)
        for m,v in x.items():
            stats[m].update({k+":"+z:1 for k,z in v["模型"].items()})
            stats[m].update({"G4旺且任财不能":v["模型"]["G4"]=="旺" and v["C4任财"]=="不能任财",
                             "G4旺且任财欠定":v["模型"]["G4"]=="旺" and v["C4任财"]=="欠定",
                             "G4弱且能任财":v["模型"]["G4"]=="弱" and v["C4任财"]=="能任财"})
    score={m:Counter() for m in WORLDS};rows=[]
    labels_=[r for r in labels.run()["逐例"] if r["分组"] in ("A明确全局","A明确全局（旧R5补标签）","异本明确（暂校读）","新增明确（评注）")]
    for r in labels_:
        x=predict(r["四柱"])
        for m,v in x.items():
            for k,z in v["模型"].items():
                score[m][k+":"+("吻合" if z==r["标签"] else "冲突" if z in ("旺","弱") else "弃权")]+=1
        rows.append({**r,"模型":x})
    for ident,p,dy,yr,scope in [
        ("A452","辛丑 丁酉 丁巳 丁未",None,None,"原文能任财及身旺"),
        ("A456","庚申 乙酉 丙申 丙申",None,None,"西方运不能任财语境"),
        ("A460","戊子 丁巳 甲辰 丙寅","戊午",None,"财厚语境"),
        ("A460","戊子 丁巳 甲辰 丙寅","壬戌",None,"损财语境"),
        ("A667","己卯 丁卯 丙辰 壬辰","癸亥","庚申","破印语境"),
        ("A1022","庚子 戊寅 戊子 丁巳",None,None,"身弱难敌"),
        ("R12D01","戊辰 戊午 庚辰 丁丑",None,None,"土重掩火金埋"),
        ("A661","戊戌 庚申 癸酉 庚申",None,None,"官印两全")]:
        phase.append({"ID":ident,"四柱":p,"岁运":[dy,yr],"口径":scope,"模型":predict(p.split(),dy,yr)})
    return {"去重":len(known),"统计":stats,"明确旺衰数":len(rows),"评分":score,"逐例":rows,"阶段语境":phase,
            "限制":"G1–5为同源开发后检验，14明确标签不是真独立；阶段财用受损非身弱标签。G4限定乙寅撤回是原典线索而非新增证据；保留C4承受不改。"}
