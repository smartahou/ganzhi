# -*- coding: utf-8 -*-
"""R13n: scoped killer use, named examples, and explicit capacity endpoints."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp, tege
from yuanhai.tools import r13b_audit as base,r13f_audit as prev
from yuanhai.tools.r9_external_strength import calendar_consistent
PATH="kb/supplemental/killer_pattern_panel_r13n.json"
WORLDS=("H11","H13")
def predict(p,dy=None,yr=None):
    c,g,pr,w=prev.predict(p,dy,yr)
    return c,g,{m:exp.scoped_killer_use(c,g,pr,w[m]) for m in WORLDS}
def run():
    seen=set()
    for _,path in base.SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if all(p) and (path!=base.q.PATH or calendar_consistent(p)):seen.add(tuple(p))
    stats={m:Counter() for m in WORLDS}
    splits={k:{m:Counter() for m in WORLDS} for k in ("开发","准留出")}
    # Historical 89 remains unchanged.
    used=set()
    for _,path in base.SOURCES:
        for case in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=case["pillars"]
            if not all(p) or tuple(p) in used or path==base.q.PATH and not calendar_consistent(p):continue
            used.add(tuple(p))
            c,g,u=predict(p)
            for m,x in u.items():
                rec={k+":"+v:1 for k,v in x["承载"]["模型"].items()}
                rec.update({k+":含杀":"杀" in v for k,v in x["目标竞争"].items()})
                rec["R3局部条件支持"]=bool(x["有文本条件支持的杀"])
                for k in ("K1","K2","K3"):
                    rec[k+":合杀条件"]=any(y["条件裁决"][k]["身旺合杀"]["状态"]=="条件支持" for y in x["逐杀"])
                    rec[k+":制杀条件"]=any(y["条件裁决"][k]["身强制伏中和"]["状态"]=="条件支持" for y in x["逐杀"])
                stats[m].update(rec)
                splits["准留出" if path=="holdout/r5/manifest.json" else "开发"][m].update(rec)
    panel=[];scores={m:Counter() for m in WORLDS}
    for case in json.loads((base.ROOT/PATH).read_text(encoding="utf8"))["cases"]:
        p=case["pillars"];valid=calendar_consistent(p)
        row={"ID":case["id"],"四柱":p,"范围":case["scope"],"备注":case["status"],"旧库已见":tuple(p) in seen,"形式一致":valid}
        if not valid:panel.append(row);continue
        c,g,u=predict(p)
        count=lambda where:sum(n["十神"]=="偏官" and n["position"]==where for n in g["载体"])
        row["全部杀数"]=sum(n["十神"]=="偏官" for n in g["载体"])
        row["月杀数"]=count("月");row["时杀数"]=count("时")
        row["严格结构候选"]=any(x["格"]==case["scope"] for x in tege.detect(c))
        row["模型"]={}
        for m,x in u.items():
            row["模型"][m]={"目标":x["目标竞争"],"承载":x["承载"]["模型"],"候选提名":[y["载体"] for y in x["逐杀"] if y["候选提名"]],
                           "杀用条件支持":x["有文本条件支持的杀"]}
            # Chapter membership is a sensitivity check only. Conflict notes separate.
            for k,v in x["目标竞争"].items():
                scores[m][("冲突注释" if "单列" in case["status"] else "专篇")+":"+k+":"+("含杀" if "杀" in v else "未含杀")]+=1
        panel.append(row)
    endpoints=[]
    # Direct labels and explicitly scoped contextual positive use. No label enters inference.
    for ident,p,label,kind in [
        ("M05","癸丑 辛酉 乙卯 癸未","能任杀","明确任杀评注"),
        ("A1022","庚子 戊寅 戊子 丁巳","不能任杀","明确难敌固定A"),
        ("A610","甲午 丙寅 庚子 丙子","不能任杀","语境挑战"),
        ("A608","辛丑 乙未 乙卯 丙子","合杀可用","明确合杀身旺语境"),
        ("A612","丁巳 戊申 壬子 戊申","合杀可用","组级合杀身旺语境"),
        ("M01","甲申 丙寅 乙卯 辛巳","杀功能","明确时偏官中和语境"),
        ("M03","壬午 庚戌 甲午 庚午","杀功能","庚为贵语境")]:
        c,g,u=predict(p.split())
        endpoints.append({"ID":ident,"四柱":p,"标签":label,"口径":kind,"模型":{m:{"承载":x["承载"]["模型"],"目标":x["目标竞争"],
                     "局部支持":x["有文本条件支持的杀"],"逐杀":x["逐杀"]} for m,x in u.items()}})
    return {"样本":len(used),"统计":stats,"分组":splits,"专篇评分":scores,"专篇逐例":panel,
            "合法专篇":sum(x["形式一致"] for x in panel),"新增合法专篇":len({tuple(x["四柱"]) for x in panel if x["形式一致"] and not x["旧库已见"]}),
            "明确和语境端点":endpoints,"限制":"候选格非成格；K2代理非严格旺衰；原典合组可成立而逐边未决；无真正独立样本。"}
if __name__=="__main__":print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
