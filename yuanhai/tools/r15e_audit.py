# -*- coding: utf-8 -*-
"""R15e: pre-registered clash/group strength readings G16 family on frozen
labels, the R15d judgment panel, and the full 119-chart base.
Labels are seen development material, not an independent holdout."""
import json
from collections import Counter
from yuanhai.engine import experimental_r14 as r14, experimental_r15 as r15, experimental_r13 as r13
from yuanhai.tools import r13b_audit as base, r13ab_audit as ab, r13ag_audit as ag
from yuanhai.tools import r13f_audit as f, r12e_strength_audit as labels
from yuanhai.tools.r9_external_strength import calendar_consistent

WORLDS=("H11","H13")
CROSS=[("A452","辛丑 丁酉 丁巳 丁未"),("A456","庚申 乙酉 丙申 丙申"),
       ("X-YH-002","乙酉 壬午 壬午 癸卯"),("R14D-01","己未 己巳 丁未 辛丑"),
       ("A1022","庚子 戊寅 戊子 丁巳"),("C-YH-024","戊子 丁巳 甲辰 丙寅"),
       ("C-YH-021","丙子 辛卯 丙子 辛卯"),("X-YH-003","甲申 壬申 丙申 辛卯"),
       ("C-YH-007","庚申 乙酉 丙申 丙申"),("C-YH-011","丁巳 戊申 壬子 戊申")]
PANEL="kb/supplemental/strength_clash_r15e.json"
JUDGE="kb/supplemental/judgment_endpoint_r15d.json"
MODELS=("G8","G16a","G16b","G16c","G16d","G16","G16e","G17","G17e")
MAIN=("A明确全局","A明确全局（旧R5补标签）","异本明确（暂校读）","新增明确（评注）")

def predict(p,dy=None,yr=None):
    c,g,pr,w=f.predict(p,dy,yr)
    out={}
    for m in WORLDS:
        match=r14.strength(c,g,w[m])
        sc=r15.strength_clash(c,g,w[m],match)
        out[m]=sc
    return out

def verdict(z,label):
    if label in ("旺","弱"):
        return "吻合" if z==label else "冲突" if z in ("旺","弱") else "弃权"
    if label=="非弱":
        return "吻合" if z=="旺" else "冲突" if z=="弱" else "弃权"
    return "不评分"

def corpus_scan():
    """Four-pillar paragraphs with 旺/弱 keywords: which are already labeled."""
    data=json.loads((base.ROOT/"data/corpus.json").read_text(encoding="utf8"))
    labeled={tuple(r["四柱"]) for r in labels.run()["逐例"]}
    panel=json.loads((base.ROOT/PANEL).read_text(encoding="utf8"))
    labeled|={tuple(x["pillars"]) for x in panel["cases"]}
    import re
    pat=re.compile("【([^】]{10,30})】")
    rows=[]
    for ch in data["chapters"]:
        for p in ch["paragraphs"]:
            t=p["text"]
            m=pat.search(t)
            if not m or not ("旺" in t or "弱" in t or "强" in t):
                continue
            pillars=tuple(x.strip() for x in re.split("[，,]",m.group(1)))
            valid=len(pillars)==4 and all(len(x)==2 for x in pillars) and calendar_consistent(list(pillars))
            rows.append({"段":p["id"],"四柱":list(pillars),"形式一致":valid,
                         "已登记二值标签":valid and pillars in labeled,
                         "摘句":t[:80]})
    return rows

def run():
    known=ab.known()
    for path in (ab.PATH,ag.PATH):
        known|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"] if calendar_consistent(x["pillars"])}
    # full-base distribution
    dist={m:Counter() for m in WORLDS}
    for p in sorted(known):
        x=predict(p)
        for m,v in x.items():
            for k in MODELS:
                dist[m][k+":"+v["模型"][k]]+=1
    # labeled charts
    score={m:Counter() for m in WORLDS};rows=[]
    lab=[r for r in labels.run()["逐例"] if r["分组"] in MAIN]
    for r in lab:
        x=predict(r["四柱"])
        for m,v in x.items():
            for k in MODELS:
                score[m][k+":"+verdict(v["模型"][k],r["标签"])]+=1
        rows.append({"id":r["id"],"四柱":r["四柱"],"标签":r["标签"],"分组":r["分组"],
                     "模型":{m:{k:v["模型"][k] for k in MODELS} for m,v in x.items()},
                     "触发":{m:{k:v[k] for k in ("R1","R2","R3a","R3b")} for m,v in x.items()},
                     "月十二运":x["H11"]["日干月十二运"],"日十二运":x["H11"]["日干日支十二运"]})
    # R15e panel
    panel=json.loads((base.ROOT/PANEL).read_text(encoding="utf8"))
    prows=[];pscore={m:Counter() for m in WORLDS}
    for case in panel["cases"]:
        p=case["pillars"];valid=calendar_consistent(p)
        row={**case,"形式一致":valid}
        if valid:
            x=predict(p);row["模型"]={m:{k:v["模型"][k] for k in MODELS} for m,v in x.items()}
            for m,v in x.items():
                for k in MODELS:
                    pscore[m][case["id"]+":"+k+":"+verdict(v["模型"][k],case["label"])]+=1
        prows.append(row)
    # R15d judgment panel (non-binary labels not scored)
    judge=json.loads((base.ROOT/JUDGE).read_text(encoding="utf8"))
    jrows=[]
    for case in judge["cases"]:
        p=case["pillars"];x=predict(p) if calendar_consistent(p) else None
        jrows.append({"id":case["id"],"label":case["label"],
                      "模型":{m:v["模型"] for m,v in x.items()} if x else None})
    scan=corpus_scan()
    cross=[]
    for ident,p in CROSS:
        c,g,pr,w=f.predict(p.split())
        row={"id":ident,"四柱":p.split(),"模型":{}}
        for m in WORLDS:
            match=r14.strength(c,g,w[m])
            sc=r15.strength_clash(c,g,w[m],match)
            purpose=r13.purpose_experiment(c,g,pr,w[m])
            cap4=r13.capacity_uncertainty(c,g,w[m],purpose["承受"])
            cg=r13.capacity_grounding(c,g,w[m],cap4)
            row["模型"][m]={"G17e":sc["模型"]["G17e"],"C4":cap4["结果"],"C6":cg["C6"]}
        cross.append(row)
    return {"去重":len(known),"全量分布":dist,"明确标签评分":score,"明确标签逐例":rows,
            "R15e端点":prows,"R15e评分":pscore,"R15d端点":jrows,
            "强度承受交叉":cross,
            "语料四柱强度段":scan,
            "语料统计":{"四柱强度段":len(scan),"形式一致":sum(r["形式一致"] for r in scan),
                        "已登记标签":sum(r["已登记二值标签"] for r in scan)},
            "限制":"G16族为同源开发重建：规则直接从这批原文提取，命中增加不构成独立验证；不按覆盖选优；非二值标签不评分；G8/G1–G11/S1–S3/K6冻结未改；异文盘不入分母。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R15E_AUDIT_SAVED "+str(out))
