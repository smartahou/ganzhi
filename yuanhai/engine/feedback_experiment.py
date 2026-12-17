# -*- coding: utf-8 -*-
"""R9u: a bounded Boolean feedback experiment, not an efficacy engine.

R: wealth restrains print; H: print harms food; O: food generates wealth.
The update equations are extra research hypotheses, NOT classical rules.
"""
from itertools import product, permutations
from . import rescue_constraints
from .effect_constraints import solve

STATES=tuple(product((False,True),repeat=3))
NAMES=("R","H","O")


def _label(s):
    return "".join("1" if x else "0" for x in s)


def experiment(graph, rescue, harm, original, *,
               available=(True,True,True), independent_rescue=False):
    """Compare all states and update orders, never select a preferred outcome.

    available is external capacity, not an observed edge state.
    independent_rescue means R does not require O in this hypothetical model.
    """
    r,h,o=map(tuple,(rescue,harm,original))
    match=next((p for p in rescue_constraints.inspect(graph)["路径"]
                if (tuple(p["救边"]),tuple(p["害边"]),tuple(p["原作用"]))==(r,h,o)),None)
    if match is None or not match["同一财闭环"] or not match["P024完全阻断适用候选"]:
        raise ValueError("requires exact closed 甲-day P050/P024 path")
    available=tuple(available)
    if len(available)!=3 or any(type(x) is not bool for x in available) or type(independent_rescue) is not bool:
        raise ValueError("explicit Boolean capacity assumptions required")
    ar,ah,ao=available

    def update(s):
        R,H,O=s
        return (ar and (independent_rescue or O), ah and not R, ao and not H)

    def sweep(s,order):
        for i in order:
            x=list(s)
            x[i]=update(s)[i]
            s=tuple(x)
        return s

    def attractors(step):
        result={}
        for start in STATES:
            seen=[]
            s=start
            while s not in seen:
                seen.append(s)
                s=step(s)
            cycle=seen[seen.index(s):]
            labels=[_label(v) for v in cycle]
            i=labels.index(min(labels))
            canonical=tuple(labels[i:]+labels[:i])
            result.setdefault(canonical,[]).append(_label(start))
        return [{"周期":list(c),"周期长度":len(c),"起点":starts} for c,starts in sorted(result.items())]

    # Independent consistency check: encode the truth table of each equation
    # into CNF by forbidding assignments violating that equation. No sequential
    # overwrite; solve simultaneously with the pre-existing finite solver.
    variables=[r,h,o]
    clauses=[]
    for s in STATES:
        if s!=update(s):
            clauses.append({"任一":[(v,not x) for v,x in zip(variables,s)],
                            "依据":"R9u 外部布尔反馈假说","解释":"排除不满足同步固定点方程的赋值"})
    solved=solve(graph,variables,clauses)
    fixed=[_label(s) for s in STATES if s==update(s)]
    assert solved["相容组合"]==len(fixed)

    # Asynchronous graph: one changed coordinate at a time; every state is
    # allowed, no scheduler assumption. Terminal SCCs are closed under all
    # allowed one-coordinate updates, not proof of physical convergence.
    neighbors={}
    for s in STATES:
        target=update(s)
        neighbors[s]={tuple(target[i] if j==i else s[j] for j in range(3))
                      for i in range(3) if s[i]!=target[i]}
    def reachable(s):
        seen={s}
        todo=[s]
        while todo:
            for v in neighbors[todo.pop()]:
                if v not in seen:
                    seen.add(v)
                    todo.append(v)
        return seen
    reach={s:reachable(s) for s in STATES}
    remaining=set(STATES)
    terminal=[]
    while remaining:
        s=min(remaining)
        comp={v for v in reach[s] if s in reach[v]}
        remaining-=comp
        if all(neighbors[v]<=comp for v in comp):
            terminal.append(sorted(_label(v) for v in comp))

    orders=[]
    for order in permutations(range(3)):
        orders.append({"顺序":"".join(NAMES[i] for i in order),
                       "吸引循环":attractors(lambda s:sweep(s,order))})
    outcomes={s:set() for s in map(_label,STATES)}
    for row in orders:
        for c in row["吸引循环"]:
            for start in c["起点"]:
                outcomes[start].add(tuple(c["周期"]))
    return {"路径":match,"状态位":["救R","害H","原作用O"],
            "独立能力假设":list(available),"救不依赖原作用假设":independent_rescue,
            "方程":["R = aR AND (独立救 OR O)","H = aH AND NOT R","O = aO AND NOT H"],
            "固定点":fixed,"固定点约束校验":solved,
            "同步吸引循环":attractors(update),"异步终端强连通分量":terminal,
            "六种固定顺序迭代":orders,
            "顺序敏感起点":[s for s,cs in outcomes.items() if len(cs)>1],
            "实际效力":"欠定","实际稳定性":"欠定",
            "限制":"额外能力、完全阻断、无其他作用、R依赖O及更新方式均为假说。固定点不是动态稳定或实际命局结论；周期也不是现实岁运周期。"}
