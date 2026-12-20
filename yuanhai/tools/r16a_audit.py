# -*- coding: utf-8 -*-
"""R16a: item-axis reason chains vs the frozen edge taxonomy.
Quantifies the 食伤→正官 / 官杀→比劫 taxonomy gaps across the 119 corpus.
Seen development material; counts only, no efficacy, no production change."""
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
    panel=json.loads((base.ROOT/"kb/supplemental/item_endpoint_r16a.json").read_text(encoding="utf8"))
    rows=[]
    for case in panel["cases"]:
        c=paipan.build_chart_from_pillars(case["pillars"])
        s=r16.item_reason_scan(c)
        cov=[]
        for r in case["reasons"]:
            n=sum(s["边类计数"].get(cl,0) for cl in r["边类"]) if r["边类"] else None
            cov.append({"名":r["名"],"可检索边数":n,
                        "状态":("计数类" if not r["边类"] else "有边类投影" if n else "边类缺口")})
        rows.append({"id":case["id"],"locator":case["locator"],"pillars":case["pillars"],
                     "label":case["label"],"投影":cov,
                     "食伤->正官已有":len(s["食伤->正官"]["已有"]),
                     "食伤->正官缺失":len(s["食伤->正官"]["缺失候选"]),
                     "官杀->比劫缺失":len(s["官杀->比劫"]["缺失候选"])})
    agg=Counter();edges=Counter()
    for p in sorted(known()):
        c=paipan.build_chart_from_pillars(p)
        s=r16.item_reason_scan(c)
        edges["食伤->正官:已有"]+=len(s["食伤->正官"]["已有"])
        edges["食伤->正官:缺失"]+=len(s["食伤->正官"]["缺失候选"])
        edges["官杀->比劫:缺失"]+=len(s["官杀->比劫"]["缺失候选"])
        if s["食伤->正官"]["缺失候选"]:
            agg["有食伤->正官缺口的盘"]+=1
        if s["食伤->正官"]["已有"]:
            agg["有食伤->正官边的盘"]+=1
        if s["边类计数"].get("偏印夺食"):
            agg["有偏印夺食的盘"]+=1
    return {"盘数":len(known()),"端点投影":rows,"全库聚合":dict(agg),"全库边数":dict(edges),
            "结论":"L401 的『金局剋食』可投影（偏印夺食成组）；『三乙剋官』在冻结分类学中无食神→正官边，"
                   "属分类缺口（伤官→正官类亦不覆盖，因乙对癸为食神）。官杀→比劫整体未建模。",
            "限制":"投影仅证文本原因链与边类命名的对应，不证该边实际生效；边缺失不等于文本读法错；不新增生产边；已见开发材料。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R16A_AUDIT_SAVED "+str(out))
