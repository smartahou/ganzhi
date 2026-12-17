# -*- coding: utf-8 -*-
"""R9t: scoped rescue hypotheses, solved jointly rather than by cancellation."""
from .effect_counterfactual import key, evaluate
from .effect_constraints import solve

TEMPLATES={
    "甲": ("戊","壬","丙","壬来剋丙，须要戊字当头"),
    "乙": ("己","癸","丁","癸去伤丁，却喜己来相制"),
}


def inspect(graph):
    ns={n["id"]:n for n in graph["载体"]}
    dm=next(n["stem"] for n in ns.values() if n["十神"]=="日主")
    if dm not in TEMPLATES:
        return {"路径":[],"实际救应":"欠定"}
    earth,water,fire,quote=TEMPLATES[dm]
    edges=[key(e) for e in graph["潜在关系"]]
    rows=[]
    for r in edges:
        if not (r[2]=="财克印" and ns[r[0]]["stem"]==earth and ns[r[0]]["where"]=="stem"
                and ns[r[1]]["stem"]==water):
            continue
        for h in edges:
            if not (h[2]=="偏印夺食" and h[0]==r[1] and ns[h[1]]["stem"]==fire):
                continue
            for d in edges:
                if d[2]=="食神生财" and d[0]==h[1]:
                    rows.append({"救边":list(r),"害边":list(h),"原作用":list(d),
                                 "同一财闭环":d[1]==r[0],
                                 "依据":"YH-P-050 "+quote,
                                 "P024完全阻断适用候选":dm=="甲",
                                 "实际救应":"欠定"})
    return {"路径":rows,"实际救应":"欠定",
            "限制":"只取甲/乙日食神生财窄域；救者透干为检索口径，非充分条件。共享受制载体须完全相同。"}


def compare(graph, rescue, harm, original, assumptions=(), *,
            strong_rescue=False, strong_obstruction=False):
    """Compare explicit optional implications R=>not H, H=>not O.

    R is an effective rescue-side 克 edge, not a proven complete rescue.
    The stronger implication is an additional hypothesis, not a direct
    assertion that any effective restraint fully neutralizes the harm.
    """
    if type(strong_rescue) is not bool or type(strong_obstruction) is not bool:
        raise ValueError("readings must be bool")
    r,h,o=map(tuple,(rescue,harm,original))
    match=next((p for p in inspect(graph)["路径"]
                if (tuple(p["救边"]),tuple(p["害边"]),tuple(p["原作用"]))==(r,h,o)),None)
    if match is None:
        raise ValueError("not an exact rescue path")
    if strong_obstruction and not match["P024完全阻断适用候选"]:
        raise ValueError("P024 strong reading restricted to 甲日")
    assumptions=list(assumptions)
    validated=evaluate(graph,assumptions)
    states={key(e):e["条件状态"] for e in validated["改变的边"]}
    clauses=[]
    for e in (r,h,o):
        if e in states:
            clauses.append({"任一":[(e,states[e]=="有效")],"依据":"外部假设",
                            "解释":"指定边状态"})
    if strong_rescue:
        clauses.append({"任一":[(r,False),(h,False)],"依据":match["依据"],
                        "解释":"额外强读：该救边有效足以使指定害边完全失效"})
    if strong_obstruction:
        clauses.append({"任一":[(h,False),(o,False)],"依据":"YH-P-024",
                        "解释":"额外强读：指定害边有效完全阻断指定生财"})
    result=solve(graph,[r,h,o],clauses)
    # Do not infer O from not H: an absent obstacle is not a sufficient cause.
    status={tuple(e["边"]):e["状态"] for e in result["逐边结论"]}
    return {**result,"路径":match,"强读救应":strong_rescue,"强读阻断":strong_obstruction,
            "约束":clauses,"原作用结论":status[o],
            "实际救应":"欠定","实际恢复":"欠定",
            "限制":"联合求解仅三边投影；无相容解表示输入与所选读法冲突，不是命局无解。恢复需独立有效依据；其他边未被推断。"}
