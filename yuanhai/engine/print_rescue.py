# -*- coding: utf-8 -*-
"""R10o: scoped peer/wealth/print rescue, not automatic recovery."""
from .effect_counterfactual import key, evaluate

def inspect(graph, assumptions=()):
    """Distinguish the P083 natal 比肩 clause from the P068 比劫 family."""
    nodes = {n["id"]: n for n in graph["载体"]}
    edges = graph["潜在关系"]
    states = {key(e): e["条件状态"] for e in evaluate(graph, list(assumptions))["改变的边"]}
    rows = []
    for r in edges:
        if r["关系"] != "比劫分财":
            continue
        for h in edges:
            if h["关系"] != "财克印" or r["目标"] != h["源"]:
                continue
            for o in edges:
                if o["关系"] != "印生身" or o["源"] != h["目标"]:
                    continue
                rs, hs, os = [states.get(key(e), "欠定") for e in (r,h,o)]
                peer = nodes[r["源"]]
                natal = peer["position"] not in ("大运","流年")
                basis = ["YH-P-068（比劫乡）"]
                if natal and peer["十神"] == "比肩":
                    basis.append("YH-P-083（柱有比肩）")
                outcome = ("局部护印条件满足（假设）" if (rs,hs,os)==("有效","失效","有效") else
                           "指定财克印仍有效（假设）" if hs=="有效" else
                           "所检印生身失效（假设）" if os=="失效" else
                           "此比劫制财路线受阻（假设）" if rs=="失效" else "欠定")
                other = [list(key(e)) for e in edges if e["关系"]=="财克印"
                         and e["目标"]==h["目标"] and key(e)!=key(h)]
                rows.append({"比劫":peer,"财":nodes[h["源"]],"印":nodes[h["目标"]],
                             "制财边":list(key(r)),"克印边":list(key(h)),"生身边":list(key(o)),
                             "逐边状态":[rs,hs,os],"局部条件":outcome,
                             "其他克印边":other,
                             "全部所检克印已失效":hs=="失效" and all(states.get(tuple(k))=="失效" for k in other),
                             "依据":basis,"实际救应":"欠定"})
    return {"路径":rows,"实际救应":"欠定","限制":"P083只取原局比肩；P068比劫乡资格另证。所检三边满足不证明因果、印为用或整体恢复。"}

def compare_phases(before, after, before_assumptions=(), after_assumptions=()):
    """Compare explicit stage assignments by stable edges, never infer recovery."""
    from .phase_effects import stable_edges
    prior = {v:k for k,v in stable_edges(before).items()}
    current = {v:k for k,v in stable_edges(after).items()}
    old = {prior[key(e)]:e["条件状态"] for e in evaluate(before,list(before_assumptions))["改变的边"]}
    base = inspect(after,after_assumptions)
    for row in base["路径"]:
        r,h,o = [current[tuple(row[k])] for k in ("制财边","克印边","生身边")]
        hs,os = old.get(h,"欠定"),old.get(o,"欠定")
        row["前阶段克印及生身"] = [hs,os]
        row["救边新入结构"] = r not in set(prior.values())
        row["阶段条件"] = ("所检生身由失效转有效且克印由有效转失效（假设）"
                           if (hs,os)==("有效","失效") and row["逐边状态"]==["有效","失效","有效"]
                           else "未证恢复")
    return base
