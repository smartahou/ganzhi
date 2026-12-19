# -*- coding: utf-8 -*-
"""R13j degree experiments. Fixed historical endpoints, no labels in inference."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13f_audit as prev
from yuanhai.tools.r9_external_strength import calendar_consistent

WORLDS=("H11","H13")
def predict(p,dy=None,yr=None):
    c,g,pr,w=prev.predict(p,dy,yr)
    out={}
    for m in WORLDS:
        d=exp.killer_degree(c,g,w[m])
        u=exp.purpose_experiment(c,g,pr,w[m])
        cap=exp.capacity_uncertainty(c,g,w[m],u["承受"])
        out[m]={"程度":d,"路线":exp.degree_routes(c,g,pr,w[m],d,cap)}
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
                rec={q+":"+d:1 for q,d in v["程度"]["模型"].items()}
                b=v["路线"]["原路线"]
                for q,rs in v["路线"].items():
                    rec[q+":杀路线成立"]=bool(rs["杀"]["满足路线数"])
                    rec[q+":财路线成立"]=bool(rs["财"]["满足路线数"])
                    rec[q+":新增杀族"]=bool(rs["杀"]["满足路线数"] and not b["杀"]["满足路线数"])
                stats[m].update(rec);splits[split][m].update(rec)
    raw=(base.ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    assert "又无制伏" in raw[609]
    labels=[("A610","甲午 丙寅 庚子 丙子".split(),"无有效制伏","原典明确",None,None)]
    for file in ("control_evidence_r10s.json","control_challenge_r10u.json","effect_challenge_r11u.json"):
        for c in json.loads((base.ROOT/"kb/supplemental"/file).read_text(encoding="utf8"))["cases"]:
            if c["id"]=="R11U-05": label,kind="太过","评注明确待校"
            elif c["id"]=="R10U-02": label,kind="太过","语境敏感性"
            elif c["id"] in ("R10S-01","R10S-07","R10U-01"): label,kind="有制","评注作用存在"
            elif c["id"]=="R10S-06": label,kind="有制","克合未分敏感性"
            else:continue
            labels.append((c["id"],c["pillars"],label,kind,None,None))
    rows=[];score={m:Counter() for m in WORLDS}
    for ident,p,label,kind,dy,yr in labels:
        out=predict(p,dy,yr)
        row={"ID":ident,"四柱":p,"标签":label,"口径":kind,"模型":out}
        for m,x in out.items():
            for q,v in x["程度"]["模型"].items():
                result=("弃权" if v in ("欠定","不适用") else "吻合" if
                    (v==label or label=="有制" and v!="无有效制伏") else "冲突")
                score[m][kind+":"+q+":"+result]+=1
        rows.append(row)
    return {"样本":len(seen),"统计":stats,"分组":splits,"标签评分":score,"逐例":rows,
            "限制":"固定A610无制一条；评注太过一条；作用存在不验证程度；R10U02与R10S06仅敏感性。无适度直接标签、无独立验证；参数未拟合。"}
if __name__=="__main__":print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
