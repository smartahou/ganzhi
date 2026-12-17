# -*- coding: utf-8 -*-
"""R11s: quantify blockers without assuming evidence or adding case labels."""
from collections import Counter
import json
from yuanhai.tools import r11e_autonomy_audit as a, r11r_alternative_audit as prior
from yuanhai.engine import use_candidates, alternative_use, route_dependencies as dep

def kind(atom):
    return ("作用："+atom[3]) if atom[0]=="边" else ("前提："+atom[-2])

def run():
    baseline=a.run(a.EXPANDED+(("新增根气挑战","kb/supplemental/root_challenge_r11g.json"),))
    hist=Counter()
    groups={}
    prevalence=Counter()
    route_mentions=Counter()
    unique_facts=Counter()
    case_min=[]
    total=0
    one_fact_routes=Counter()
    one_fact_cases=Counter()
    for row in baseline["命例"]:
        g=prior.graph(row["四柱"])
        rs=dep.inspect(use_candidates.compare(g),alternative_use.inspect(g))
        total+=len(rs)
        candidates={tuple(x) for r in rs for x in r["所有候选缺失事实"]}
        unique_facts.update(kind(x) for x in candidates)
        prevalence.update({kind(x) for x in candidates})
        for r in rs:
            route_mentions.update({kind(x) for x in r["所有候选缺失事实"]})
            n=r["最少缺失事实数"]
            hist[str(n)]+=1
            if n is not None:
                groups.setdefault(r["族"],[]).append(n)
        single=[r for r in rs if r["最少缺失事实数"]==1]
        single_atoms={tuple(r["一个最短假设证书"][0]) for r in single}
        one_fact_routes.update(kind(tuple(r["一个最短假设证书"][0])) for r in single)
        one_fact_cases.update({kind(x) for x in single_atoms})
        viable=[r for r in rs if r["最少缺失事实数"] is not None]
        best=min((r["最少缺失事实数"] for r in viable),default=None)
        shortest=[r for r in viable if r["最少缺失事实数"]==best]
        case_min.append({"id":row["id"],"路线数":len(rs),"最小":best,
                         "最短路线族":sorted({r["族"] for r in shortest}),
                         "示例":shortest[0] if shortest else None})
    return {"盘数":len(case_min),"路线数":total,"路线最小缺失分布":dict(hist),
            "按盘最小缺失分布":dict(Counter(str(x["最小"]) for x in case_min)),
            "逐族":{"%s"%k:{"路线数":len(v),"最小":min(v),"最大":max(v)} for k,v in groups.items()},
            "单事实路线依赖":dict(one_fact_routes),"单事实依赖按盘":dict(one_fact_cases),
            "按盘去重候选事实数":dict(unique_facts),"按盘覆盖":dict(prevalence),
            "路线涉及数":dict(route_mentions),"命例":case_min,"全局覆盖":baseline["总体"],
            "限制":"最短证书仅指模型内独立事实赋值，不是可证实事实、概率或全局充分条件。候选事实数包含互为替代的否定边，不能当必要条件总数。"}
if __name__=="__main__":
    print(json.dumps(run(),ensure_ascii=False,indent=2))
