# -*- coding: utf-8 -*-
"""R13c: actual historical comparisons, labels only after inference."""
from collections import Counter
import json
from yuanhai.tools import r13b_audit as base
from yuanhai.engine import experimental_r13 as exp, use_candidates, alternative_use
from yuanhai.tools.r9_external_strength import calendar_consistent

def one(p,dy=None,yr=None):
    c,g=base.graph(p,dy,yr)
    pred=exp.infer(c,g)
    comp=exp.context_competition(c,g,pred)
    combined={**pred,"模型":{**pred["模型"],"H5":comp["H5"]}}
    old,new=use_candidates.compare(g),alternative_use.inspect(g)
    local=exp.local_route_projection(g,old,new,combined)
    joint=exp.joint_route_projection(g,old,new,combined,local)
    return combined,comp,local,joint

def run():
    seen=set()
    stats={m:Counter() for m in (*exp.MODELS,"H5")}
    splits={s:{m:Counter() for m in stats} for s in ("开发","准留出")}
    net=Counter()
    labels={}
    positives={"R11U-01":"财生官","R11U-02":"财生官","R11U-03":"财生官",
               "R11U-04":"印生身","R12D-03":"印生身","R12D-04":"官生印"}
    for _,path in base.SOURCES:
        for case in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=case["pillars"]
            if not all(p) or tuple(p) in seen or path==base.q.PATH and not calendar_consistent(p):
                continue
            seen.add(tuple(p))
            pred,comp,local,joint=one(p)
            split="准留出" if path=="holdout/r5/manifest.json" else "开发"
            for m in stats:
                v=pred["模型"][m]
                rec={"财生官:"+v["财生官"]:1,"单族证明":bool(local[m]["局部族证明"]),
                     "联合族证明":bool(joint[m]["族"]),"新增族":bool(joint[m]["新增族"]),
                     "联合用神试选":joint[m]["实验用神试选"]!="欠定"}
                stats[m].update(rec)
                splits[split][m].update(rec)
            for t,x in comp["H6"].items():
                net[t+":"+x["结果"]]+=1
            ident=case["id"]
            if ident in positives:
                t=positives[ident]
                labels[ident]={m:pred["模型"][m][t] for m in stats}
            if ident in ("R12D-01","R12D-02","R12D-12","R12D-11","R11U-05"):
                labels[ident]={"H5":{t:comp["H5"].get(t) for t in ("财生官","印生身","食伤制杀","官克身","杀攻身")},
                               "H6":comp["H6"],"受压":comp["受压且无救援锚"]}
    stages=[]
    for p,dy,yr in [
        ("己卯 丁卯 丙辰 壬辰",None,None),("己卯 丁卯 丙辰 壬辰","癸亥",None),
        ("己卯 丁卯 丙辰 壬辰","癸亥","庚申"),
        ("癸未 乙卯 甲子 己巳",None,None),
        ("庚子 戊寅 戊子 丁巳",None,None),
        ("丙辰 甲午 己未 丁卯","丁酉","壬午")]:
        pred,comp,_,_=one(p.split(),dy,yr)
        stages.append({"四柱":p,"运":dy,"年":yr,"财克印":comp["H5"]["财克印"],
                       "印生身":comp["H5"]["印生身"],"H6财克印":comp["H6"].get("财克印")})
    return {"样本":len(seen),"模型":stats,"分组":splits,"控制程度":net,"已见标签":labels,"财破印阶段":stages,
            "限制":"组级粗粒度正例比较；窄子集标签不等于整个组验证，H6非完全破坏；无独立留出。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
