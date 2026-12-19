# -*- coding: utf-8 -*-
"""R13g: purpose and capacity endpoint challenge, no source labels as inference input."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base, r13f_audit as prev
from yuanhai.tools.r9_external_strength import calendar_consistent

WORLDS=("H11","H13")
def predict(p,dy=None,yr=None):
    c,g,pred,ws=prev.predict(p,dy,yr)
    return {m:exp.purpose_experiment(c,g,pred,ws[m]) for m in WORLDS}

def run():
    seen=set()
    stats={m:Counter() for m in WORLDS}
    splits={s:{m:Counter() for m in WORLDS} for s in ("开发","准留出")}
    for _,path in base.SOURCES:
        for case in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=case["pillars"]
            if not all(p) or tuple(p) in seen or path==base.q.PATH and not calendar_consistent(p):
                continue
            seen.add(tuple(p))
            split="准留出" if path=="holdout/r5/manifest.json" else "开发"
            for m,x in predict(p).items():
                rec={f"{k}:{v}":1 for k,v in x["承受"]["模型"].items()}
                rec.update({k+"有目标":bool(v) for k,v in x["目标"].items()})
                rec["P3状态:"+x["P3功能状态"]]=1
                rec["P3方向"]=bool(x["相对喜功能"] or x["相对忌功能"])
                stats[m].update(rec);splits[split][m].update(rec)
    raw=(base.ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    # Capacity strict labels only explicit 能当 / 不能胜. Other clauses
    # are NOT promoted from strong body, rich outcome or fortune to capacity.
    cases=[
        (452,"身旺能当其财","辛丑 丁酉 丁巳 丁未",None,None,"任财","能任财"),
        (456,"不能胜其财","庚申 乙酉 丙申 丙申",None,None,"任财","不能任财"),
        (460,"取戊土为财","戊子 丁巳 甲辰 丙寅","戊午",None,"取用",["财"]),
        (460,"取戊土为财","戊子 丁巳 甲辰 丙寅","己未",None,"取用",["财"]),
        (667,"用卯为印，用癸为官","己卯 丁卯 丙辰 壬辰",None,None,"取用",["印","官"]),
        (661,"谓之官印两全","戊戌 庚申 癸酉 庚申",None,None,"双功能",["印","官"]),
        (460,"壬戌运有壬剋丙","戊子 丁巳 甲辰 丙寅","壬戌",None,"阶段挑战",None),
        (667,"乃被庚申破印","己卯 丁卯 丙辰 壬辰","癸亥","庚申","阶段挑战",None),
        (458,"身与财俱旺","乙卯 癸未 辛酉 戊子",None,None,"任财代理（不计分）",None),
    ]
    rows=[]
    scores={m:Counter() for m in WORLDS}
    def compare(v,target):
        if isinstance(target,list):
            return "弃权" if not v else "吻合" if set(v)==set(target) else "部分" if set(v)<set(target) else "冲突"
        return "弃权" if v in ("欠定","不适用") else "吻合" if v==target else "冲突"
    for line,anchor,p,dy,yr,kind,label in cases:
        assert anchor in raw[line-1],(line,anchor)
        row={"行":line,"四柱":p,"岁运":[dy,yr],"评价类型":kind,"标签":label,"模型":predict(p.split(),dy,yr)}
        if kind in ("任财","取用","双功能"):
            for m,x in row["模型"].items():
                preds=x["承受"]["模型"] if kind=="任财" else x["目标"]
                row.setdefault("评价",{})[m]={k:compare(v,label) for k,v in preds.items()}
                for k,v in row["评价"][m].items():
                    scores[m][kind+":"+k+":"+v]+=1
        rows.append(row)
    # Distinct endpoint: these two annotated cases label *pattern*, not use.
    data=json.loads((base.ROOT/"kb/supplemental/effect_challenge_r11u.json").read_text(encoding="utf8"))["cases"]
    patterns=[]
    for c in data:
        if c["id"] not in ("R11U-11","R11U-12"):
            continue
        c0,g,pred,w=prev.predict(c["pillars"])
        family=exp.FAMILY.get(pred["格局"]["试选"])
        label="财" if c["id"]=="R11U-11" else "印"
        patterns.append({"ID":c["id"],"来源":c["source"],"标签":label,"月本气试选":family,
                         "评价":compare(family or "欠定",label)})
    return {"样本":len(seen),"模型":stats,"分组":splits,"端点评价":scores,"逐端点":rows,"评注取格另列":patterns,
            "限制":"已见开发；同一命例阶段非独立，任财仅2明确标签（西方运无精确柱，456原局到西运语义有阶段不确定）；双功能不是唯一用。P3目标不等于成用。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
