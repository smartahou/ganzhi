# -*- coding: utf-8 -*-
"""R16b: shadow-layer statistics for the taxonomy-gap edges (never production).
Anchored: 食伤→正官 (YH-007-P008). Unanchored: 官杀→比劫 (counted only)."""
import json
from collections import Counter
from yuanhai.engine import paipan, experimental_r16 as r16
from yuanhai.tools import r13b_audit as base, r13ab_audit as ab, r13ag_audit as ag

def known():
    ks=set(ab.known())
    for path in (ab.PATH,ag.PATH):
        ks|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]}
    return ks

def run():
    agg=Counter();rows=[]
    for p in sorted(known()):
        c=paipan.build_chart_from_pillars(p)
        s=r16.shadow_edges(c)
        cnt=Counter(e["边"] for e in s["影子边"])
        for k,v in cnt.items():agg[k]+=v
        if cnt:agg["有影子边的盘"]+=1
        if cnt.get("食伤克官候选(影子)"):agg["有食伤克官影子边的盘"]+=1
        if cnt.get("官杀克比劫候选(影子)"):agg["有官杀克比劫影子边的盘"]+=1
        rows.append({"四柱":list(p),**dict(cnt)})
    l401=r16.shadow_edges(paipan.build_chart_from_pillars(r16.ITEMS["R16A-01"]["pillars"]))
    return {"盘数":len(known()),"聚合":dict(agg),"逐盘":rows,
            "L401影子边":l401["影子边"],
            "锚":{ "食伤克官":"YH-007-P008（有锚）","官杀克比劫":"无文本锚，仅计数"},
            "限制":"影子层不入生产图、不判效力；食伤克官排除R11U辛日特例与既有伤官伤官星；官杀克比劫无锚不解释；与冻结端点的干扰检验待R16c。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R16B_AUDIT_SAVED "+str(out))
