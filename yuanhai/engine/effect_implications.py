# -*- coding: utf-8 -*-
"""R12k: exact joint effect constraints; strong readings are opt-in per rule.
A structural match never asserts an effective edge. No inverse recovery rule.
"""
from . import text_effect_evidence as sat, rescue_constraints
from .effect_counterfactual import key

def inspect(graph):
    ns={n["id"]:n for n in graph["载体"]}
    d=next(n["stem"] for n in ns.values() if n["十神"]=="日主")
    edges=[key(e) for e in graph["潜在关系"]]
    rows={}
    def add(kind,a,b,basis,reading):
        ident=kind+":"+":".join(map(str,(*a[:2],*b[:2])))
        rows[ident]={"ID":ident,"规则":kind,"前件":list(a),"后件":list(b),
                     "依据":basis,"读法":reading,"实际阻断":"欠定"}
    if d=="甲":
        for a in edges:
            if a[2]!="偏印夺食" or ns[a[0]]["stem"]!="壬" or ns[a[1]]["stem"]!="丙":
                continue
            for b in edges:
                if b[0]==a[1] and b[2]=="食神生财" and ns[b[1]]["stem"] in "戊己":
                    add("P024",a,b,"固定A L704","指定壬夺丙食有效足以阻断该丙生指定土财（强读）")
        for a in edges:
            s,t=ns[a[0]],ns[a[1]]
            if not (a[2]=="合杀" and s["position"]=="月" and s["where"]=="hidden"
                    and s["stem"]=="乙" and t["stem"]=="庚" and t["where"]=="stem"
                    and t["position"] in ("年","月","时")):
                continue
            # The scoped edge is generated only for 卯月, not arbitrary 乙.
            for b in edges:
                if b[0]==a[1] and b[2]=="杀攻身":
                    add("P026",a,b,"固定A L752","指定卯乙合庚有效足以阻断该庚攻身（强读）")
    for r in rescue_constraints.inspect(graph)["路径"]:
        add("P050",tuple(r["救边"]),tuple(r["害边"]),"固定A L1577",
            "指定财制枭有效足以阻断该枭夺食（额外救应强读）")
    return sorted(rows.values(),key=lambda x:x["ID"])

def solve(graph, claims=(), *, enabled=(), query_edges=()):
    """Combine text facts and selected implication instances in one CNF.
    Return deletion-minimal evidence certificates, not causal proof."""
    claims=list(claims)
    enabled=tuple(enabled)
    clauses,owners=sat.compile_claims(graph,claims)
    rules={r["ID"]:r for r in inspect(graph)}
    if len(set(enabled))!=len(enabled) or any(i not in rules for i in enabled):
        raise ValueError("unknown or duplicate rule instance")
    if set(enabled)&set(owners):
        raise ValueError("claim/rule ID collision")
    for i in enabled:
        r=rules[i]
        clauses.append(frozenset(((tuple(r["前件"]),False),(tuple(r["后件"]),False))))
        owners.append(i)
    known={key(e) for e in graph["潜在关系"]}
    queried={tuple(e) for e in query_edges}
    if queried-known:
        raise ValueError("unknown queried edge")
    queried.update(v for c in clauses for v,_ in c)
    def core(fixed=None):
        ids=list(dict.fromkeys(owners))
        for i in ids[:]:
            keep=[x for x in ids if x!=i]
            if not sat.satisfiable([c for c,o in zip(clauses,owners) if o in keep],fixed):
                ids=keep
        return ids
    if not sat.satisfiable(clauses):
        return {"状态":"条件互斥","冲突证据":core(),"必然边":[],"欠定边":[]}
    forced=[]; unknown=[]
    for v in sorted(queried):
        pos=sat.satisfiable(clauses,{v:True})
        neg=sat.satisfiable(clauses,{v:False})
        if pos and neg:
            unknown.append(list(v))
        else:
            forced.append({"边":list(v),"状态":"有效" if pos else "失效","最小支持":core({v:not pos})})
    return {"状态":"条件相容","冲突证据":[],"必然边":forced,"欠定边":unknown,
            "限制":"证书为删除极小，不是唯一或最短；强读显式选入。逻辑逆否不等于时间因果；去除阻碍不自动恢复。"}

def summary(graph):
    from collections import Counter
    rows=inspect(graph)
    return {"候选规则":rows,"分规则":dict(Counter(r["规则"] for r in rows)),
            "已启用":[],"实际效力":"欠定","限制":"生产仅输出范围；不自动启用强读或输入历史标签。"}


def compare_phases(before,after,*,before_claims=(),after_claims=(),before_enabled=(),after_enabled=()):
    """Two separately scoped evidence sets, joined only by stable edge identity."""
    from .phase_effects import stable_edges
    b=solve(before,before_claims,enabled=before_enabled)
    a=solve(after,after_claims,enabled=after_enabled)
    if b["状态"]!="条件相容" or a["状态"]!="条件相容":
        return {"状态":"阶段条件互斥","前":b,"后":a,"逐边":[]}
    be,ae=stable_edges(before),stable_edges(after)
    bf={tuple(r["边"]):r for r in b["必然边"]}
    af={tuple(r["边"]):r for r in a["必然边"]}
    rows=[]
    for stable in dict.fromkeys([*be,*ae]):
        old=bf.get(be.get(stable)); new=af.get(ae.get(stable))
        if old is None and new is None:
            continue
        x=old["状态"] if old else "欠定" if stable in be else "无结构边"
        y=new["状态"] if new else "欠定" if stable in ae else "无结构边"
        change=("两阶段条件状态反转" if (x,y) in (("有效","失效"),("失效","有效")) else
                "后阶段首次有条件结论" if x=="欠定" and new else
                "前阶段结论不可直接沿用" if old and y=="欠定" else
                "后阶段新增结构且有条件结论" if x=="无结构边" else
                "原结构离开" if y=="无结构边" else "两阶段条件同态")
        rows.append({"稳定边":[list(stable[0]),list(stable[1]),stable[2]],
                     "前状态":x,"后状态":y,"变化":change,
                     "前证据":old["最小支持"] if old else [],"后证据":new["最小支持"] if new else []})
    return {"状态":"分阶段条件相容","前":b,"后":a,"逐边":rows,
            "限制":"两阶段各自推理，不继承效力或强读；后阶段首次确定失效不等于证明原先有效，更不证明岁运因果。"}
