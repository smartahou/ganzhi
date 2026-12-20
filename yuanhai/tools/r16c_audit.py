# -*- coding: utf-8 -*-
"""R16c: evaluate the anchored 食伤克官 shadow layer against textual endpoints.
Seen development material; shadow layer never enters the production graph."""
import json
from collections import Counter
from yuanhai.engine import paipan, experimental_r16 as r16, shishen_profile
from yuanhai.tools import r13b_audit as base, r13ab_audit as ab, r13ag_audit as ag

def known():
    ks=set(ab.known())
    for path in (ab.PATH,ag.PATH):
        ks|={tuple(x["pillars"]) for x in json.loads((base.ROOT/path).read_text(encoding="utf8"))["cases"]}
    return ks

def run():
    panel=json.loads((base.ROOT/"kb/supplemental/shadow_endpoint_r16c.json").read_text(encoding="utf8"))
    rows=[]
    for case in panel["cases"]:
        if not case["pillars"]:
            rows.append({"id":case["id"],"role":case["role"],"状态":"通论锚（不可机检）"})
            continue
        c=paipan.build_chart_from_pillars(case["pillars"])
        s=r16.shadow_edges(c)
        n=sum(1 for e in s["影子边"] if e["边"]=="食伤克官候选(影子)")
        if case["expect"]=="剋官结构出现":
            verdict="吻合" if n>0 else "冲突（影子层未出现）"
        else:
            verdict="吻合" if n==0 else "冲突（影子层虚构剋官对）"
        rows.append({"id":case["id"],"role":case["role"],"影子对数":n,"判定":verdict,
                     "锚":case["text"]})
    agg=Counter()
    for p in sorted(known()):
        c=paipan.build_chart_from_pillars(list(p))
        prof=shishen_profile.build_profile(c)
        shish=(prof["counts"].get("食神",{}).get("total",0))
        s=r16.shadow_edges(c)
        n=sum(1 for e in s["影子边"] if e["边"]=="食伤克官候选(影子)")
        if shish>=2:
            agg["食神叠见盘"]+=1
            if n: agg["食神叠见且有剋官影子边的盘"]+=1
        if n: agg["有剋官影子边的盘"]+=1
    return {"端点":rows,"全库":dict(agg),"盘数":len(known()),
            "判读":"L401有剋官影子边、两个负/边界端点0对，方向一致；玄机赋『食神叠见须忌官乡』的盘在影子层中多数有剋官对可供岁运触发检索。",
            "限制":"端点仅5条，其中3可机检且均为已见；影子层不判效力，负端点只证『不虚构对』，不证『克不发生』；岁运层剋官未实现，A460的官凶仍欠定在R16事项层。"}

if __name__=="__main__":
    import sys
    out=sys.argv[1] if len(sys.argv)>1 else None
    data=run()
    text=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)
    if out:
        open(out,"w",encoding="utf8").write(text)
    print("R16C_AUDIT_SAVED "+str(out))
