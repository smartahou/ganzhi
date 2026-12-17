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
if __name__=="__main__":
    import json
    print(json.dumps(run(),ensure_ascii=False,indent=2))
