# -*- coding: utf-8 -*-
"""R13k: identify a monotonic threshold impossibility and competing remedy access."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13f_audit as prev,r13j_audit as j,r12e_strength_audit as sa
from yuanhai.tools.r9_external_strength import calendar_consistent

WORLDS=("H11","H13")
def predict(p,dy=None,yr=None):
    c,g,pr,worlds=prev.predict(p,dy,yr)
    out={}
    for m in WORLDS:
        u=exp.purpose_experiment(c,g,pr,worlds[m])
        cap=exp.capacity_uncertainty(c,g,worlds[m],u["承受"])
        access={}
        for k,w in exp.control_access(c,g,worlds[m]).items():
            degree=exp.killer_degree(c,g,w)
            access[k]={"程度":degree,"未接入制杀边数":len(w["未接入制杀边"]),
                       "路线":exp.degree_routes(c,g,pr,w,degree,cap)}
        out[m]={"接入":access,"承载":exp.burden_experiment(c,g,worlds[m]),"C4":cap["结果"]}
    return out

def run():
    seen=set(); stats={m:Counter() for m in WORLDS}
    splits={k:{m:Counter() for m in WORLDS} for k in ("开发","准留出")}
    for _,path in base.SOURCES:
        for case in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=case["pillars"]
            if not all(p) or tuple(p) in seen or path==base.q.PATH and not calendar_consistent(p):continue
            seen.add(tuple(p)); split="准留出" if path=="holdout/r5/manifest.json" else "开发"
            for m,v in predict(p).items():
                rec={}
                for a,x in v["接入"].items():
                    rec[a+":撤回制杀"]=bool(x["未接入制杀边数"])
                    for q,state in x["程度"]["模型"].items():
                        rec[a+":"+q+":"+state]=1
                        rec[a+":"+q+":杀路线"]=bool(x["路线"][q]["杀"]["满足路线数"])
                for b,x in v["承载"]["模型"].items():
                    rec[b+":旺衰:"+x["旺衰"]]=1
                    rec[b+":任财:"+x["任财"]]=1
                stats[m].update(rec);splits[split][m].update(rec)
    rows=[]; scores={m:Counter() for m in WORLDS}
    # R13j frozen result labels used only after model prediction.
    old=json.loads((base.ROOT/"docs/r13j_results.json").read_text(encoding="utf8"))["逐例"]
    for x in old:
        out=predict(x["四柱"])
        rows.append({k:x[k] for k in ("ID","四柱","标签","口径")}|{"模型":out})
        for m,v in out.items():
            for a,z in v["接入"].items():
                for q,state in z["程度"]["模型"].items():
                    label=x["标签"]
                    verdict="弃权" if state in ("欠定","不适用") else "吻合" if state==label or label=="有制" and state!="无有效制伏" else "冲突"
                    scores[m][x["口径"]+":"+a+":"+q+":"+verdict]+=1
    # If negative raw ratio >= positive raw ratio, no monotone scalar
    # threshold can classify negative below and positive at/above it.
    neg=next(x for x in rows if x["ID"]=="A610")
    pos=[x for x in rows if x["口径"]=="评注作用存在"]
    contradiction=[]
    for m in WORLDS:
        for x in pos:
            a=neg["模型"][m]["接入"]["A1"]["程度"]["Q3逐参数区间"]
            b=x["模型"][m]["接入"]["A1"]["程度"]["Q3逐参数区间"]
            violation=sum(n[0]>=p[1] for n,p in zip(a,b))
            contradiction.append({"世界":m,"负例":neg["ID"],"正例":x["ID"],"确定逆序参数":violation,"参数数":len(a),
                                  "限制":"跨盘制伏比例单调阈值；评注与固定A语义可能不同，非同源严格反证"})
    strength={m:{} for m in WORLDS}; strength_rows=[]
    for r in sa.run()["逐例"]:
        x=predict(r["四柱"])
        row={"ID":r["id"],"标签":r["标签"],"分组":r["分组"],"模型":{}}
        for m,v in x.items():
            row["模型"][m]={k:z["旺衰"] for k,z in v["承载"]["模型"].items()}
            for k,z in row["模型"][m].items():
                score="弃权" if z=="欠定" else "吻合" if z==r["标签"] else "冲突"
                strength[m].setdefault(r["分组"],{}).setdefault(k,Counter())[score]+=1
        strength_rows.append(row)
    capacity=[]
    for p,label,source in [("辛丑 丁酉 丁巳 丁未","能任财","A452"),("庚申 乙酉 丙申 丙申","不能任财","A456")]:
        x=predict(p.split())
        capacity.append({"四柱":p,"标签":label,"来源":source,"模型":{m:{"C4":v["C4"],**{k:z["任财"] for k,z in v["承载"]["模型"].items()}} for m,v in x.items()}})
    return {"样本":len(seen),"统计":stats,"分组":splits,"接入标签":scores,"逐例":rows,
            "单调阈值逆序":contradiction,"旺衰评价":strength,"旺衰逐例":strength_rows,"任财评价":capacity,
            "限制":"开发重建、非独立；A2/A3是对已见反例的假说，非证实原文机制；B数值非原文；固定A与评注层分开。"}
if __name__=="__main__":print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
