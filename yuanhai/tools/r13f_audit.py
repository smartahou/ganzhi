# -*- coding: utf-8 -*-
"""R13f: rival scope and rescue models with actual endpoint comparisons."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base, r13e_audit as old, r12b_text_effect_audit as ev
from yuanhai.tools.r9_external_strength import calendar_consistent

MODELS=("H8","H9","H10",*exp.SCOPED_MODELS)
def predict(p,dy=None,yr=None):
    c,g,pred,worlds=old.predict(p,dy,yr)
    worlds.update(exp.scoped_worlds(c,g,pred,worlds["H8"]))
    return c,g,pred,worlds

def run():
    seen=set()
    stats={m:Counter() for m in MODELS}
    splits={s:{m:Counter() for m in MODELS} for s in ("开发","准留出")}
    for _,path in base.SOURCES:
        for case in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=case["pillars"]
            if not all(p) or tuple(p) in seen or path==base.q.PATH and not calendar_consistent(p):
                continue
            seen.add(tuple(p))
            c,g,pred,worlds=predict(p)
            split="准留出" if path=="holdout/r5/manifest.json" else "开发"
            for m,w in worlds.items():
                u=exp.world_use(c,g,pred,w)
                rec={"局部路线":bool(u["完整所检路线族"]),"X4a取用":u["X4a月令取用试选"]!="欠定",
                     "X4b取用":u["X4b唯一取用试选"]!="欠定",
                     "X7取舍":u["X7俱彰取舍"]!="欠定",
                     "相对喜忌":bool(u["相对喜忌"]),"旺衰:"+u["旺衰"]["结果"]:1,
                     "月令局部:"+u["月令局部成破"]:1,
                     "硬阻断候选":bool(w.get("硬阻断候选")),"功能受扰未决":bool(w.get("功能受扰未决"))}
                stats[m].update(rec);splits[split][m].update(rec)
    score={m:Counter() for m in MODELS}
    strong={m:Counter() for m in MODELS}
    details=[]
    for (cid,dy,yr),r in ev.build_groups().items():
        _,_,_,worlds=predict(r["四柱"],dy,yr)
        for claim in r["主张"]+r["强读"]:
            row={"命例":cid,"ID":claim["ID"],"模型":{}}
            for m,w in worlds.items():
                v=old.verdict(claim,w)
                (score if claim in r["主张"] else strong)[m][v]+=1
                row["模型"][m]=v
            details.append(row)
    # Two early stages from explicit A L460; same historical chart, not
    # independent examples. A L667 has two named functions, not a unique use.
    cases=[
        ("戊子 丁巳 甲辰 丙寅","戊午",None,"A L460 初运取财",{"财"}),
        ("戊子 丁巳 甲辰 丙寅","己未",None,"A L460 初运取财",{"财"}),
        ("己卯 丁卯 丙辰 壬辰",None,None,"A L667 同取印官（仅分项相容）",{"印","官"}),
        ("己卯 丁卯 丙辰 壬辰","癸亥","庚申","A L667 破印（非取用标签）",set()),
        ("戊子 丁巳 甲辰 丙寅","壬戌",None,"A L460 壬克丙（强读E06）",set()),
        ("庚子 戊寅 戊子 丁巳",None,None,"A L1022 财克印及生杀",set())]
    rows=[]
    for p,dy,yr,source,wanted in cases:
        c,g,pred,worlds=predict(p.split(),dy,yr)
        row={"四柱":p,"岁运":[dy,yr],"语境":source,"目标":sorted(wanted),"模型":{}}
        for m,w in worlds.items():
            u=exp.world_use(c,g,pred,w)
            states=Counter(a["边"][2]+":"+a["状态"] for a in w["边假设"]
                           if a["边"][2] in ("偏印夺食","食神生财","印生身","财克印","财生杀"))
            def classify(v):
                return "不评价" if not wanted else "弃权" if v=="欠定" else "分项相容" if v in wanted else "冲突"
            row["模型"][m]={"X4a":u["X4a月令取用试选"],"X4b":u["X4b唯一取用试选"],
                           "X4a评价":classify(u["X4a月令取用试选"]),"X4b评价":classify(u["X4b唯一取用试选"]),
                           "状态":states,"硬阻断候选":w.get("硬阻断候选",[]),"局部":u["月令局部成破"]}
        rows.append(row)
    return {"样本":len(seen),"模型":stats,"分组":splits,"窄域正例":score,
            "强读负例":strong,"逐标签":details,"阶段取用":rows,
            "限制":"全为已见开发及历史准留出，非独立；H11硬阻断只支持原文模板而非普适；H13部分弃权；A L667双功能非唯一用；无全局喜忌/成破验证。"}

if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
