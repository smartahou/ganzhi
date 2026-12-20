# -*- coding: utf-8 -*-
"""R15f: polarity readings for the print-wealth switch corpus. Hypotheses only;
S1/S2/S2负/S3/K6 frozen. Seen development charts, not a blind holdout."""
import json
from collections import Counter
from yuanhai.engine import experimental_r14 as r14, experimental_r15 as r15, experimental_r13 as r13
from yuanhai.tools import r13b_audit as base, r13ab_audit as ab, r13ag_audit as ag, r13f_audit as f
from yuanhai.tools.r9_external_strength import calendar_consistent

WORLDS=("H11","H13")

def predict(p,dy=None,yr=None):
    c,g,pr,w=f.predict(p,dy,yr)
    out={}
    for m in WORLDS:
        match=r14.strength(c,g,w[m])
        gr=r14.grounded_strength(c,g,w[m],match)
        purpose=r13.purpose_experiment(c,g,pr,w[m])
        out[m]=r15.switch_polarity(c,g,w[m],purpose,gr)
    return out

def run():
    known=ab.known()
    for path in (ab.PATH,ag.PATH):
        known|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"] if calendar_consistent(x["pillars"])}
    dist={m:Counter() for m in WORLDS};rows=[]
    for p in sorted(known):
        x=predict(p)
        for m,v in x.items():
            dist[m].update({"H-P1":v["H-P1"],"H-P2":v["H-P2"],"H-P3":v["H-P3"],
                            "H-P4":v["H-P4(现行)"],"S2负":v["S2负"].startswith("实验忌财候选"),
                            "S3":v["S3"]=="财返吉试验（水多木漂）","S3p":v["S3p枭重"],
                            "S2负∧S3":v["冲突"]["S2负∧S3"],"正印负带消解":v["冲突"]["正印负带消解"],
                            "C1:"+str(v["冲突"]["C1裁决"]):1})
        rows.append({"四柱":list(p),"模型":x})
    def sel(cond):return [r for r in rows if all(r["模型"][m][k] for m in WORLDS for k in cond)]
    s2pos=sel(["H-P4(现行)"])
    s2neg=[r for r in rows if any(r["模型"][m]["S2负"].startswith("实验忌财候选") for m in WORLDS)]
    s3=[r for r in rows if any(r["模型"][m]["S3"]=="财返吉试验（水多木漂）" for m in WORLDS)]
    probes=["甲子 丙子 甲申 戊辰","辛亥 庚子 乙未 甲申","甲寅 乙亥 甲戌 丙寅"]
    endpoints=[]
    for p in probes:
        x=predict(p.split());endpoints.append({"四柱":p.split(),"模型":x})
    pos_vectors=sorted({(r["模型"]["H11"]["月支本气印偏正"],tuple(r["模型"]["H11"]["财锚偏正"])) for r in s2pos})
    return {"去重":len(known),"分布":dist,
            "S2正盘":[[r["四柱"],{m:{"月印":r["模型"][m]["月支本气印偏正"],"财锚":r["模型"][m]["财锚偏正"],
                                   "H-P1":r["模型"][m]["H-P1"],"H-P2":r["模型"][m]["H-P2"],"H-P3":r["模型"][m]["H-P3"]}
                              for m in WORLDS}] for r in s2pos],
            "S2负带偏正":[[r["四柱"],{m:[r["模型"][m]["月支本气印偏正"],r["模型"][m]["财锚偏正"]] for m in WORLDS}] for r in s2neg],
            "S3盘":[[r["四柱"],{m:[r["模型"][m]["印本气正/偏"],r["模型"][m]["S3p枭重"],r["模型"][m]["S2负"]] for m in WORLDS}] for r in s3],
            "探针端点":endpoints,
            "S2正偏正向量":pos_vectors,
            "识别力":{"正盘皆偏印偏财":all(v[0]=="偏印" and "偏财" in v[1] for v in pos_vectors),
                      "向量数":len(pos_vectors)},
            "限制":"H-P1–P3在现有触发盘上全部同真，不可区分；S3p仅改变构造探针及正印漂木盘；不选优、不升格；刚柔未实现；全部已见开发。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R15F_AUDIT_SAVED "+str(out))
