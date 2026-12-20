# -*- coding: utf-8 -*-
"""R15i: re-inspect the S2/S3 print-wealth groups under the visible-wealth
(财显 = stem | 本气 hidden) criterion from R15h. Groups stay frozen; this is
a descriptive audit, not a re-selection."""
import json
from collections import Counter
from yuanhai.engine import paipan, relations
from yuanhai.tools import r15f_audit as f15, r13b_audit as base

WORLDS=("H11","H13")

def visible(chart, elem):
    n=0;detail=[]
    for p in chart["pillars"]:
        if relations.ELEM_OF_GAN[p["stem"]]==elem:
            n+=1;detail.append(p["position"]+"干"+p["stem"])
        for h in p["hidden"]:
            if h["element"]==elem and h["qi"]=="本气":
                n+=1;detail.append(p["position"]+"支本气"+h["stem"])
    return n,detail

def hidden_only(chart, elem):
    n=0;detail=[]
    for p in chart["pillars"]:
        for h in p["hidden"]:
            if h["element"]==elem and h["qi"]!="本气":
                n+=1;detail.append(p["position"]+"藏"+h["qi"]+h["stem"])
    return n,detail

def classify(p):
    c=paipan.build_chart_from_pillars(list(p))
    dm=relations.ELEM_OF_GAN[c["day_master"]["stem"]]
    cai=relations.KE[dm]
    yin=next(k for k,v in relations.SHENG.items() if v==dm)
    v1=visible(c,cai);v2=hidden_only(c,cai);y=visible(c,yin)
    return {"财显":v1[0],"财显载体":v1[1],"财虚藏":v2[0],"财虚藏载体":v2[1],
            "印显":y[0],"印显载体":y[1]}

def run():
    known=f15.ab.known()
    for path in (f15.ab.PATH,f15.ag.PATH):
        known|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]}
    known={tuple(p) for p in known if f15.calendar_consistent(p)}
    s2pos,s2neg,s3=[],[],[]
    for p in sorted(known):
        x=f15.predict(p)
        h=x["H11"]
        if all(x[m]["H-P4(现行)"] for m in WORLDS): s2pos.append(p)
        if any(x[m]["S2负"].startswith("实验忌财候选") for m in WORLDS): s2neg.append(p)
        if any(x[m]["S3"]=="财返吉试验（水多木漂）" for m in WORLDS): s3.append(p)
    def rows(groups):
        return [{"四柱":list(p),**classify(p)} for p in groups]
    a,b,c=rows(s2pos),rows(s2neg),rows(s3)
    return {"S2正":a,"S2负":b,"S3":c,
            "摘要":{"S2正盘数":len(a),
                   "S2正财显>0":sum(1 for r in a if r["财显"]>0),
                   "S2正仅虚藏财":sum(1 for r in a if r["财显"]==0 and r["财虚藏"]>0),
                   "S2正无财载体":sum(1 for r in a if r["财显"]==0 and r["财虚藏"]==0),
                   "S2负盘数":len(b),"S2负财显>0":sum(1 for r in b if r["财显"]>0),
                   "S3盘数":len(c),"S3财显>0":sum(1 for r in c if r["财显"]>0)},
            "判读":"以『财显』回看：S2正3盘若含虚藏财锚，则正组触发部分依赖余气——R15h 的 P044 口径与 S2 现行分组存在张力；S3 漂木组需要财显才谈得上『财返吉』。",
            "限制":"描述性审计，分组不重选；世界同真口径沿用 R15f；全部已见开发。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R15I_AUDIT_SAVED "+str(out))
