# -*- coding: utf-8 -*-
"""R12k: check selected strong readings against existing text claim groups."""
from collections import Counter
from yuanhai.tools import r12b_text_effect_audit as old
from yuanhai.engine import effect_implications as imp

def run():
    rows=[]
    for (cid,dy,yr),g in old.build_groups().items():
        graph=g["图"]; claims=g["主张"]
        rules=imp.inspect(graph)
        baseline=imp.solve(graph,claims)
        strong=imp.solve(graph,claims,enabled=[r["ID"] for r in rules])
        prior={tuple(r["边"]) for r in baseline["必然边"]}
        new=[r for r in strong["必然边"] if tuple(r["边"]) not in prior]
        rows.append({"命例":cid,"岁运":[dy,yr],"规则数":len(rules),
                     "分规则":dict(Counter(r["规则"] for r in rules)),
                     "基线必然":len(prior),"强读必然":len(strong["必然边"]),
                     "强读新增":new,"冲突证据":strong["冲突证据"],"状态":strong["状态"]})
    return {"阶段盘":len(rows),"规则实例":sum(r["规则数"] for r in rows),
            "规则命中盘":sum(bool(r["规则数"]) for r in rows),
            "基线必然边":sum(r["基线必然"] for r in rows),
            "新增必然边":sum(len(r["强读新增"]) for r in rows),
            "强读冲突盘":sum(r["状态"]=="条件互斥" for r in rows),
            "逐盘":rows,"限制":"旧文本标签输入及全部候选强读敏感性；不证明强读真实或普适。"}
def library():
    import json
    from pathlib import Path
    from yuanhai.tools import r12a_joint_audit as prior,r12d_quality_audit as q,r12e_strength_audit as s
    from yuanhai.tools.r9_external_strength import calendar_consistent
    root=Path(__file__).resolve().parents[1]
    seen=set(); rows=[]
    for _,path in prior.BASE+(("R11x",prior.EXTRA),("R12d",q.PATH),("R12e",s.PATH)):
        for c in json.loads((root/path).read_text(encoding="utf8"))["cases"]:
            p=c["pillars"]
            if not all(p) or tuple(p) in seen or (path==q.PATH and not calendar_consistent(p)):
                continue
            seen.add(tuple(p))
            g=old.graph(p); rules=imp.inspect(g)
            result=imp.solve(g,enabled=[x["ID"] for x in rules])
            rows.append({"ID":c["id"],"规则":dict(Counter(r["规则"] for r in rules)),
                         "实例":len(rules),"必然边":len(result["必然边"]),
                         "欠定边":len(result["欠定边"]),"状态":result["状态"]})
    counts=Counter()
    for r in rows:
        counts.update(r["规则"])
    return {"盘数":len(rows),"规则命中盘":sum(bool(r["实例"]) for r in rows),
            "实例总数":sum(r["实例"] for r in rows),"分规则":dict(counts),
            "仅强读自主必然边":sum(r["必然边"] for r in rows),
            "欠定边":sum(r["欠定边"] for r in rows),
            "互斥盘":sum(r["状态"]=="条件互斥" for r in rows),"逐盘":rows}

def held_out_projection():
    """Reconstruct the frozen E06 target without using its negative label.
    E05 and the rule derive from the same textual tradition; not independent."""
    data=old.build_groups()[("C-YH-024","壬戌",None)]
    g=data["图"]; claim=next(x for x in data["主张"] if x["ID"]=="E05")
    target=next(x for x in data["强读"] if x["ID"]=="E06")["边"][0]
    rules=[r for r in imp.inspect(g) if r["规则"]=="P024"
           and r["前件"] in claim["边"] and r["后件"]==target]
    assert len(rules)==1
    base=imp.solve(g,[claim],query_edges=[target])
    new=imp.solve(g,[claim],enabled=[rules[0]["ID"]],query_edges=[target])
    derived=next(r for r in new["必然边"] if r["边"]==target)
    return {"基线欠定":target in base["欠定边"],"推论":derived,
            "未输入E06":True,"限制":"原文内部同源复现，不是独立盲测；指定规则强读为输入。"}

if __name__=="__main__":
    import json
    print(json.dumps({"文本审计":run(),"全库":library(),"留出投影":held_out_projection()},ensure_ascii=False,indent=2))
