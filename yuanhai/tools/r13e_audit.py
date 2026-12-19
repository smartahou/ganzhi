# -*- coding: utf-8 -*-
"""R13e causal function hypotheses; test on existing labels after prediction."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base, r12b_text_effect_audit as ev, r12e_strength_audit as strength
from yuanhai.tools.r9_external_strength import calendar_consistent

def predict(p,dy=None,yr=None):
    c,g=base.graph(p,dy,yr)
    pred=exp.infer(c,g)
    worlds=exp.function_worlds(g,pred)
    return c,g,pred,worlds

def verdict(claim,world):
    a={tuple(x["边"]):x["状态"] for x in world["边假设"]}
    vals=[a.get(tuple(k),"欠定") for k in claim["边"]]
    if claim["量词"]=="至少一边有效":
        return "吻合" if "有效" in vals else "冲突" if all(v=="失效" for v in vals) else "弃权"
    if claim["量词"]=="全部边失效":
        return "冲突" if "有效" in vals else "吻合" if all(v=="失效" for v in vals) else "弃权"
    raise ValueError(claim["量词"])

def run():
    seen=set()
    stats={m:Counter() for m in exp.WORLD_MODELS}
    splits={s:{m:Counter() for m in stats} for s in ("开发","准留出")}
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
                rec={"至少一完整所检路线":bool(u["完整所检路线族"]),
                     "月令局部成破:"+u["月令局部成破"]:1,
                     "X4a取用":u["X4a月令取用试选"]!="欠定","X4b取用":u["X4b唯一取用试选"]!="欠定",
                     "X7取用":u["X7俱彰取舍"]!="欠定","相对喜忌":bool(u["相对喜忌"]),
                     "X6旺衰:"+u["旺衰"]["结果"]:1,"有循环未决":bool(w["循环未决"]),
                     "有恢复":bool(w["一次受压后恢复"])}
                stats[m].update(rec); splits[split][m].update(rec)
    score={m:Counter() for m in stats}
    strong={m:Counter() for m in stats}
    labels=[]
    for (cid,dy,yr),r in ev.build_groups().items():
        _,_,_,worlds=predict(r["四柱"],dy,yr)
        for claim in r["主张"]+r["强读"]:
            row={"命例":cid,"ID":claim["ID"],"量词":claim["量词"],"模型":{}}
            for m,w in worlds.items():
                v=verdict(claim,w)
                (score if claim in r["主张"] else strong)[m][v]+=1
                row["模型"][m]=v
            labels.append(row)
    # Reuse R12e explicitly scoped strength labels; no label enters inference.
    strength_rows=[]
    strength_scores={}
    ss=strength.run()
    for r in ss["逐例"]:
        _,g,pred,worlds=predict(r["四柱"])
        label=r["标签"]
        preds={"X1":pred["旺衰"]["结果"],**{m:exp.body_from_world(g,w)["结果"] for m,w in worlds.items()}}
        for m,v in preds.items():
            val="弃权" if v=="欠定" else "吻合" if v=="实验"+label else "冲突"
            strength_scores.setdefault(r["分组"],{}).setdefault(m,Counter())[val]+=1
        strength_rows.append({"ID":r["id"],"分组":r["分组"],"标签":label,"预测":preds})
    stages=[]
    for p,dy,yr in [
        ("甲戌 丙寅 甲戌 壬申",None,None),
        ("戊子 丁巳 甲辰 丙寅",None,None),
        ("戊子 丁巳 甲辰 丙寅","壬戌",None),
        ("戊子 丁巳 甲辰 丙寅","戊午",None),
        ("己卯 丁卯 丙辰 壬辰",None,None),
        ("己卯 丁卯 丙辰 壬辰","癸亥","庚申"),
        ("庚子 戊寅 戊子 丁巳",None,None)]:
        c,g,pred,worlds=predict(p.split(),dy,yr)
        row={"四柱":p,"岁运":[dy,yr],"模型":{}}
        for m,w in worlds.items():
            u=exp.world_use(c,g,pred,w)
            states=Counter()
            for a in w["边假设"]:
                if a["边"][2] in ("偏印夺食","食神生财","伤官生财","财克印","印生身","杀攻身"):
                    states[a["边"][2]+":"+a["状态"]]+=1
            row["模型"][m]={"作用":states,"取用X4a":u["X4a月令取用试选"],"取用X4b":u["X4b唯一取用试选"],
                           "局部成破":u["月令局部成破"],"旺衰":u["旺衰"]["结果"],"恢复":w["一次受压后恢复"]}
        stages.append(row)
    return {"样本":len(seen),"世界":stats,"分组":splits,"窄域正例":score,"强读负例":strong,
            "逐标签":labels,"旺衰标签分组":strength_scores,"旺衰逐例":strength_rows,
            "R12e明确单调反例数":len(ss["明确标签单调反例"]),"R12e含相对反例数":len(ss["含相对语境单调反例"]),
            "阶段":stages,"限制":"所有评价为已见/准留出；无完整命例或现实验证；强读负例单列；全局成破、全局喜忌未决。"}

if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
