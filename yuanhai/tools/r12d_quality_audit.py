# -*- coding: utf-8 -*-
"""R12d: newly frozen text challenges, no labels injected into production."""
from pathlib import Path
import json
from yuanhai.tools import r12a_joint_audit as prior, r12b_text_effect_audit as a
from yuanhai.tools.r9_external_strength import calendar_consistent
from yuanhai.engine import paipan, huagi, effect_role_semantics, text_effect_evidence as ev

ROOT=Path(__file__).resolve().parents[1]
PATH="kb/supplemental/quality_effect_challenge_r12d.json"

def run():
    seen=set()
    for _,path in prior.BASE+(("R11x",prior.EXTRA),):
        for c in json.loads((ROOT/path).read_text(encoding="utf8"))["cases"]:
            if all(c["pillars"]):
                seen.add(tuple(c["pillars"]))
    rows=[]
    for c in json.loads((ROOT/PATH).read_text(encoding="utf8"))["cases"]:
        p=c["pillars"]; ident=c["id"]
        valid=calendar_consistent(p)
        row={"ID":ident,"形式一致":valid,"已在旧库":tuple(p) in seen,"标签":c["label"]}
        rows.append(row)
        if not valid:
            continue
        seen.add(tuple(p))
        g=a.graph(p)
        if ident=="R12D-01":
            row["财载体"]=[n for n in g["载体"] if n["十神"] in ("正财","偏财")]
            row["财生官候选"]=a.select(g,"财生官",lambda s,t:True)
            row["全藏无财读法相反"]=bool(row["财载体"])
        elif ident=="R12D-02":
            row["土官杀"]=[n for n in g["载体"] if n["十神"] in ("正官","偏官")]
            row["全藏无土读法相反"]=bool(row["土官杀"])
        elif ident in ("R12D-03","R12D-04"):
            if ident=="R12D-03":
                edges=a.select(g,"印生身",lambda s,t:s["position"]=="年" and s["stem"]=="庚" and s["where"]=="stem" and t["十神"]=="日主")
            else:
                edges=a.select(g,"官生印",lambda s,t:s["position"]=="月" and s["stem"]=="癸" and s["where"]=="hidden" and t["position"]=="时" and t["stem"]=="乙" and t["where"]=="hidden")
            row["文本投影"]=ev.analyze(g,[a.claim(ident,c["source"]+" "+c["locator"],edges)])
            if ident=="R12D-04":
                row["双端语义"]=[r for r in effect_role_semantics.inspect(g)["逐边双端"] if r["边"] in edges]
        elif ident in ("R12D-05","R12D-06"):
            profile=huagi.huagi_profile(paipan.build_chart_from_pillars(p))
            row["化气候选"]=profile["化气候选"]
        elif ident=="R12D-11":
            row["木印"]=[n for n in g["载体"] if n["十神"] in ("正印","偏印")]
            row["全藏无木读法相反"]=bool(row["木印"])
        elif ident=="R12D-12":
            row["土财"]=[n for n in g["载体"] if n["十神"] in ("正财","偏财")]
            row["全藏无土读法相反"]=bool(row["土财"])
    valid=[r for r in rows if r["形式一致"]]
    return {"旧库":len(seen)-sum(not r["已在旧库"] for r in valid),
            "形式合法":len(valid),"新四柱":sum(not r["已在旧库"] for r in valid),
            "重复ID":[r["ID"] for r in valid if r["已在旧库"]],
            "不合ID":[r["ID"] for r in rows if not r["形式一致"]],
            "逐例":rows,"限制":"缺财、无土止、无木成火指语境内角色或有效性缺失的候选；不直接赋全部边失效。化象语境非严格逐干真化标签。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
