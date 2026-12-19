# -*- coding: utf-8 -*-
"""R13l: exclusive pairing vs existence, with group claims evaluated post hoc."""
import json
from collections import Counter
from yuanhai.engine import experimental_r13 as exp
from yuanhai.tools import r13b_audit as base,r13f_audit as prev,r12b_text_effect_audit as ev
from yuanhai.tools.r9_external_strength import calendar_consistent

def snapshot(p,dy=None,yr=None):
    c,g,pr,w=prev.predict(p,dy,yr)
    combos=exp.combination_worlds(g)
    return g,combos,exp.combination_routes(c,g,combos,w["H11"])

def select(g,pred):
    ns={n["id"]:n for n in g["载体"]}
    return [[e["源"],e["目标"],e["关系"]] for e in g["潜在关系"]
            if e["关系"]=="合杀" and pred(ns[e["源"]],ns[e["目标"]])]

def run():
    seen=set();stats={m:Counter() for m in exp.COMBINATION_MODELS}
    for _,path in base.SOURCES:
        for c in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or path==base.q.PATH and not calendar_consistent(p):continue
            seen.add(tuple(p))
            g,w,r=snapshot(p)
            for m,v in w.items():
                stats[m].update({"合杀有结构":bool(v["合杀候选数"]),"明确合杀":bool(v["有效合杀数"]),
                     "合杀有未决":bool(v["未决合杀数"]),"合杀仅配对路线":bool(r[m]["仅合"]["合杀路线成立"]),
                     "合杀P026路线":bool(r[m]["P026强读"]["合杀路线成立"]),
                     "P026推断阻断":bool(r[m]["限定阻断边"])})
    raw=(base.ROOT.parent/"research/原典库/渊海子平.txt").read_text(encoding="utf8").splitlines()
    cases=[
        (608,"喜得丙子合辛丑之杀","辛丑 乙未 乙卯 丙子",lambda a,b:a["position"]=="时" and a["stem"]=="丙" and b["position"]=="年" and b["stem"]=="辛"),
        (612,"戊与癸合","丁巳 戊申 壬子 戊申",lambda a,b:a["position"]=="日" and a["stem"]=="癸" and b["where"]=="stem" and b["position"] in ("月","时") and b["stem"]=="戊")]
    rows=[]
    for line,anchor,p,scope in cases:
        assert anchor in raw[line-1]
        g,w,r=snapshot(p.split());es=select(g,scope)
        assert es
        rows.append({"行":line,"四柱":p,"范围边数":len(es),"模型":{m:{"原文组":exp.combination_claim(v,es,m),
                      "逐边":[exp.combination_claim(v,[e],m) for e in es],"取用":r[m]} for m,v in w.items()}})
    missing=[]
    assert "则杀不能伤身" in raw[751]
    for i,z in enumerate("子丑寅卯辰巳午未申酉戌亥"):
        hour="甲乙丙丁戊己庚辛壬癸"[i%10]+z
        g,w,r=snapshot(["庚申","己卯","甲寅",hour])
        es=select(g,lambda a,b:a["position"]=="月" and a["stem"]=="乙" and b["position"]=="年" and b["stem"]=="庚")
        missing.append({"假设时柱":hour,"模型":{m:{"限定原文合":exp.combination_claim(v,es,m),
                        "限定攻身推断":any(x[0]==es[0][1] for x in r[m]["限定阻断边"])} for m,v in w.items()}})
    return {"样本":len(seen),"统计":stats,"两条原典正例":rows,"缺时敏感性":missing,
            "限制":"C011原文戊癸合为至少一边，不要求二戊全合；缺时12合法时柱非独立；仅评价配对命题；P026攻身为可选强读；未得负例否定非排他。"}
if __name__=="__main__":print(json.dumps(run(),ensure_ascii=False,sort_keys=True))
