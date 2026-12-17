# -*- coding: utf-8 -*-
"""R12m: frozen, label-blind candidate efficacy hypotheses, NOT production facts.

A model returns a subset of graph edges provisionally assumed effective.
Absence from the subset is abstention, not evidence of ineffectiveness.
"""
from . import relations as rel
from .effect_counterfactual import key
from . import effect_implications

MODELS=("结构全有效","双透","源同干根","月令生同","源根且月令生同",
        "同柱邻柱且源根","无所检上游制约","源根且无所检制约",
        "合杀窄域","有根透干且无所检制约")
NATAL=("年","月","日","时")
CONTROLS={"食伤制杀","偏印夺食","伤官伤官星","印制伤官",
          "财克印","比劫分财","合杀","食神克官候选"}

def inspect(chart, graph):
    ns={n["id"]:n for n in graph["载体"]}
    edges=graph["潜在关系"]
    monthly=chart["pillars"][1]["branch_element"]
    incoming={n:set() for n in ns}
    for e in edges:
        if e["关系"] in CONTROLS:
            incoming[e["目标"]].add(key(e))
    scoped={tuple(x["前件"]) for x in effect_implications.inspect(graph) if x["规则"]=="P026"}
    out={m:[] for m in MODELS}
    for e in edges:
        a,b=ns[e["源"]],ns[e["目标"]]
        k=key(e)
        # Another occurrence of the exact stem. Exclude source itself,
        # and do not let a later phase manufacture a natal root.
        root=any(n["id"]!=a["id"] and n["where"]=="hidden" and n["stem"]==a["stem"]
                 and n["position"] in NATAL for n in ns.values())
        month=rel.relation(monthly,rel.ELEM_OF_GAN[a["stem"]]) in ("同","生")
        near=a["position"] in NATAL and b["position"] in NATAL and abs(NATAL.index(a["position"])-NATAL.index(b["position"]))<=1
        clear=not incoming[a["id"]]
        tests=(True,a["where"]==b["where"]=="stem",root,month,root and month,
               near and root,clear,root and clear,k in scoped,a["where"]=="stem" and root and clear)
        for m,v in zip(MODELS,tests):
            if v:
                out[m].append(k)
    return out

def assumptions(graph, edges):
    """Use only explicitly selected experimental seeds, no corpus or labels."""
    known={key(e) for e in graph["潜在关系"]}
    edges=sorted(set(map(tuple,edges)))
    if set(edges)-known:
        raise ValueError("seed outside graph")
    return [{"ID":"seed:%s:%s:%s"%e,"依据":"R12m 结构效力试验假设（非实际效力）",
             "边":[list(e)],"量词":"全部边有效"} for e in edges]
