# -*- coding: utf-8 -*-
"""R13m: expanded endpoint panel against unchanged previous models."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13f_audit as prev,r13h_audit as dyn
from yuanhai.tools.r9_external_strength import calendar_consistent

PATH="kb/supplemental/endpoint_challenge_r13m.json"
def run():
    seen=set()
    for _,path in base.SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if all(p) and (path!=base.q.PATH or calendar_consistent(p)):seen.add(tuple(p))
    rows=[];score=Counter()
    for c in json.loads((base.ROOT/PATH).read_text(encoding="utf8"))["cases"]:
        p=c["pillars"]; valid=calendar_consistent(p)
        row={"ID":c["id"],"四柱":p,"来源":c["source"],"层":c["layer"],"端点":c["claims"],
             "旧库已见":tuple(p) in seen,"形式一致":valid}
        if not valid:
            rows.append(row);continue
        ch,g,pr,w=prev.predict(p)
        ns={n["id"]:n for n in g["载体"]}
        models={}
        for m in ("H11","H13"):
            world=w[m]
            u=exp.purpose_experiment(ch,g,pr,world)
            cap=exp.capacity_uncertainty(ch,g,world,u["承受"])
            b=exp.burden_experiment(ch,g,world)
            a=exp.control_access(ch,g,world)
            deg={k:exp.killer_degree(ch,g,v)["模型"] for k,v in a.items()}
            states={tuple(x["边"]):x["状态"] for x in world["边假设"]}
            controls=[e for e in g["潜在关系"] if e["关系"]=="食伤制杀" and ns[e["源"]]["十神"]=="食神"]
            food=[states.get((e["源"],e["目标"],e["关系"]),"欠定") for e in controls]
            access_food={}
            for k,v in a.items():
                st={tuple(x["边"]):x["状态"] for x in v["边假设"]}
                vals=[st.get((e["源"],e["目标"],e["关系"]),"欠定") for e in controls]
                access_food[k]="有食神制杀" if "有效" in vals else "欠定" if "欠定" in vals else "无有效食神制杀"
            models[m]={"旺衰":{"X1":pr["旺衰"]["结果"].replace("实验",""),
                         "X6":exp.body_from_world(g,world)["结果"].replace("实验",""),
                         **{k:v["旺衰"] for k,v in b["模型"].items()}},
                      "制伏":deg,"食神控制":access_food,"P3":u["目标"]["P3"],"C4":cap["结果"],
                      "合杀":exp.combination_worlds(g),"支持源":u["承受"].get("证据",{}),
                      "阶段":None}
            if c.get("context"):
                x=c["context"];models[m]["阶段"]=dyn.stage(p,x.get("dayun"),x.get("liunian"))[m]["完整功能"]["模型"]
            for label in c["claims"]:
                k=label["kind"]; want=label["value"]
                if k=="旺衰":
                    for name,v in models[m]["旺衰"].items():
                        score[m+":"+k+":"+name+":"+("弃权" if v=="欠定" else "吻合" if v==want else "冲突")]+=1
                elif k=="食神控制":
                    for name,v in access_food.items():
                        score[m+":"+k+":"+name+":"+("弃权" if v=="欠定" else "吻合" if v==want else "冲突")]+=1
                elif k=="局部制伏结果":
                    # Compare global Q only as sensitivity; scope differs.
                    for name,d in deg.items():
                        for q,v in d.items():
                            score[m+":局部与整体敏感性:"+name+":"+q+":"+("弃权" if v=="欠定" else "相容" if v==want else "分歧")]+=1
        row["模型"]=models;rows.append(row)
    return {"原基线":len(seen),"登记端点":sum(len(x["端点"]) for x in rows),
            "合法":sum(x["形式一致"] for x in rows),"新增合法四柱":len({tuple(x["四柱"]) for x in rows if x["形式一致"] and not x["旧库已见"]}),
            "逐例":rows,"评分":score,"限制":"不把目标范围差异当严格冲突；未把新端点加入旧冻结样本；模型先冻结，原书熟悉程度未知，非独立盲测。"}
if __name__=="__main__":print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
