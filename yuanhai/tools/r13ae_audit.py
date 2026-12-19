# -*- coding: utf-8 -*-
"""R13ae: frozen label challenge and causal ablation of H13."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13ab_audit as ab,r13y_audit as y,r12b_text_effect_audit as labels
from yuanhai.tools.r9_external_strength import calendar_consistent
MODELS=("H11","H13","H14","H15")
def predict(p,dy=None,yr=None):
    c,g,pr,w,u,cap=y.snapshot(p,dy,yr)
    sel=exp.selective_soft_worlds(g,w["H11"],w["H13"])
    worlds={"H11":w["H11"],**sel["世界"]}
    # isolate the officer branch: hold old adjudication/competition fixed,
    # never pass the original textual labels to inference.
    dummy={"P5月令目的":u["H13"]["目标"]["P3"],"P6竞争目的":[],"特格竞争":[]}
    out={}
    for m,v in worlds.items():
        of=exp.officer_food_experiment(c,g,v,u["H13"],{},dummy,{"模型":{"L7":"欠定"}})
        st={tuple(a["边"]):a["状态"] for a in v["边假设"]}
        out[m]={"官":of["官竞争"],"承载":of["官容量代理"],"官路线":of["官路线"],
                "财生官有效":sum(k[2]=="财生官" and z=="有效" for k,z in st.items()),
                "官生印有效":sum(k[2]=="官生印" and z=="有效" for k,z in st.items()),
                "恢复数":len(v.get("恢复边",[]))}
    return c,g,worlds,out,sel["逐软未决"]
def run():
    known=ab.known()
    panel=json.loads((base.ROOT/ab.PATH).read_text(encoding="utf8"))["cases"]
    allp=known|{tuple(x["pillars"]) for x in panel if calendar_consistent(x["pillars"])}
    stats={m:Counter() for m in MODELS};changed=[]
    for p in sorted(allp):
        c,g,w,x,rows=predict(p)
        for m,v in x.items():
            stats[m].update({"财生官盘":bool(v["财生官有效"]),"官生印盘":bool(v["官生印有效"]),
                            "独立官盘":v["官"]["O3"]=="官","恢复盘":bool(v["恢复数"])})
        if any(x[m]["恢复数"] for m in ("H14","H15")):
            changed.append({"四柱":p,"模型":{m:{k:v for k,v in z.items() if k!="官路线"} for m,z in x.items()},"恢复证人":[a for a in rows if a["H14"] or a["H15"]]})
    score={m:Counter() for m in MODELS};endpoints=[]
    for x in panel:
        if not calendar_consistent(x["pillars"]) or not x["id"].startswith("R13AB-O"):continue
        c,g,w,v,rows=predict(x["pillars"],x["dayun"],x["year"])
        for m,z in v.items():
            if x["target"]=="官":score[m]["官范围:"+("相容" if z["官"]["O3"]=="官" else "弃权")]+=1
        endpoints.append({"ID":x["id"],"四柱":x["pillars"],"口径":x["kind"],"模型":v,"软未决":rows})
    frozen={m:Counter() for m in MODELS};diff=[]
    for (_,dy,yr),rec in labels.build_groups().items():
        c,g,w,v,rows=predict(rec["四柱"],dy,yr)
        for claim in rec["主张"]+rec["强读"]:
            verdicts={}
            for m,a in w.items():
                st={tuple(x["边"]):x["状态"] for x in a["边假设"]}
                vs=[st.get(tuple(e),"欠定") for e in claim["边"]]
                if claim["量词"]=="至少一边有效":
                    z="吻合" if "有效" in vs else "冲突" if all(t=="失效" for t in vs) else "弃权"
                else:z="吻合" if all(t=="失效" for t in vs) else "冲突" if "有效" in vs else "弃权"
                frozen[m][z]+=1;verdicts[m]=z
            if len(set(verdicts[m] for m in ("H13","H14","H15")))>1:diff.append({"ID":claim["ID"],"判断":verdicts})
    quality=[]
    for x in json.loads((base.ROOT/base.q.PATH).read_text(encoding="utf8"))["cases"]:
        if x["id"] not in ("R12D-01","R12D-04"):continue
        c,g,w,v,rows=predict(x["pillars"])
        ns={n["id"]:n for n in g["载体"]}
        es=[e for e in g["潜在关系"] if (e["关系"]=="财生官" if x["id"]=="R12D-01" else
             e["关系"]=="官生印" and ns[e["源"]]["position"]=="月" and ns[e["源"]]["stem"]=="癸" and ns[e["目标"]]["position"]=="时" and ns[e["目标"]]["stem"]=="乙")]
        quality.append({"ID":x["id"],"口径":x["note"],"原文":x["anchor"],"边状态":{m:[{ "边":[e["源"],e["目标"],e["关系"]],"状态":{tuple(a["边"]):a["状态"] for a in z["边假设"]}.get((e["源"],e["目标"],e["关系"]),"欠定")} for e in es] for m,z in w.items()}})
    return {"去重":len(allp),"统计":stats,"变化":changed,"端点":endpoints,"范围评分":score,"冻结评分":frozen,"冻结逐项变化":diff,"质量反例":quality,
            "限制":"只隔离作用机制对O3的影响，不是全链新裁决；R12D-01逐边全失效为强读；R12D-04生成不代表有利；无真独立留出"}
