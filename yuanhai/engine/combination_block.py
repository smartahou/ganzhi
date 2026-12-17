# -*- coding: utf-8 -*-
"""R11m: restricted P026 combination/attack implication, not automatic efficacy."""
from .effect_counterfactual import evaluate, key

def inspect(chart, graph, scope):
    """Only the text's 甲 day, 卯 month, concealed 乙/visible 庚 example."""
    if chart["day_master"]["stem"]!="甲" or chart["pillars"][1]["branch"]!="卯":
        return []
    ns={n["id"]:n for n in graph["载体"]}
    rows=[]
    for m in scope["合的权限候选"]:
        if m["范围"]!="阳刃藏乙合庚特例":
            continue
        a,b=[ns[i] for i in m["两载体"]]
        actor,target=(a,b) if a["stem"]=="乙" else (b,a)
        # The original example has a visible natal 庚, not an arriving 庚.
        if target["position"] in ("大运","流年"):
            continue
        for e in m["可能受影响的边"]:
            if e["关系"]=="杀攻身" and e["源"]==target["id"]:
                rows.append({"合对":[actor["id"],target["id"]],"攻身边":list(key(e)),
                             "依据":"YH-P-026 固定A L752 却藉卯中乙木以配合；则杀不能伤身",
                             "实际攻身":"欠定"})
    return rows

def compare(chart,graph,scope,pair,*,combination=None,reading=None,assumptions=()):
    """The extra strong reading is explicit; ordinary combination isn't enough.

    combination: whether this very pair actually combines.
    reading: whether the P026 complete-block interpretation is stipulated.
    Neither is inferred from the input chart or a five-combination candidate.
    """
    if combination is not None and type(combination) is not bool:
        raise ValueError("combination must be bool or None")
    if reading not in (None,"P026完全阻断强读"):
        raise ValueError("unsupported reading")
    row=next((r for r in inspect(chart,graph,scope) if r["合对"]==list(pair)),None)
    if row is None:
        raise ValueError("outside P026 scope")
    k=tuple(row["攻身边"])
    ev=evaluate(graph,list(assumptions))
    states={key(e):e["条件状态"] for e in ev["改变的边"]}
    given=states.get(k,"欠定")
    inferred=combination is True and reading=="P026完全阻断强读"
    conflict=inferred and given=="有效"
    return {**row,"合实际成立假设":combination,"读法":reading,
            "攻身原假设":given,"条件结论":"假设冲突" if conflict else "条件推得失效" if inferred else "欠定",
            "新增假设":[{"边":list(k),"状态":"失效","理由":row["依据"]+"（额外强读）"}]
                        if inferred and not conflict and given!="失效" else [],
            "限制":"仅该庚攻身边。合不成立不能反推攻身有效；不影响其他庚、杀生印或全局旺衰。原文缺时柱，不证明可普遍推广。"}
