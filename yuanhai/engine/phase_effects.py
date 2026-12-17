# -*- coding: utf-8 -*-
"""R9s: occurrence-preserving phase comparison and narrow P024 obstruction."""
from . import canggan, shishen, effect_paths
from .effect_counterfactual import evaluate, key


def phase_graph(chart, profile, dayun=None, year=None):
    """Current coexisting layers, not an implied sequence of luck periods."""
    positions={g:[dict(p) for p in ps] for g,ps in profile["positions"].items()}
    dm=chart["day_master"]["stem"]
    for phase,gz in (("大运",dayun),("流年",year)):
        if not gz:
            continue
        if len(gz)!=2:
            raise ValueError("expected two-character ganzhi")
        carriers=[(gz[0],"stem",None)]+[(h["stem"],"hidden",h["qi"]) for h in canggan.hidden_of(gz[1])]
        for stem,where,qi in carriers:
            god=shishen.ten_god(dm,stem)["name"]
            positions.setdefault(god,[]).append({"position":phase,"stem":stem,"where":where,"qi":qi,"phase_gz":gz})
    graph=effect_paths.analyze_paths(positions,day_stem=dm)
    for n in graph["载体"]:
        n["稳定标识"]=[n["position"],n["stem"],n["where"],n["qi"],n.get("phase_gz"),n["十神"]]
    assert len({tuple(n["稳定标识"]) for n in graph["载体"]})==len(graph["载体"])
    return graph


def stable_edges(graph):
    ns={n["id"]:tuple(n["稳定标识"]) for n in graph["载体"]}
    return {(ns[e["源"]],ns[e["目标"]],e["关系"]):key(e) for e in graph["潜在关系"]}


def compare(before,after,before_assumptions=(),after_assumptions=()):
    """Only explicit assignments at each time; don't carry efficacy forward."""
    def states(g,a):
        return {key(e):e["条件状态"] for e in evaluate(g,list(a))["改变的边"]}
    bs,as_=states(before,before_assumptions),states(after,after_assumptions)
    be,ae=stable_edges(before),stable_edges(after)
    rows=[]
    for k in dict.fromkeys([*be,*ae]):
        b=bs.get(be[k],"欠定") if k in be else "无该载体边"
        a=as_.get(ae[k],"欠定") if k in ae else "无该载体边"
        change=("阻断（假设）" if (b,a)==("有效","失效") else
                "恢复（假设）" if (b,a)==("失效","有效") else
                "新入结构" if k not in be else "离开结构" if k not in ae else
                "两阶段同态（假设）" if b==a and b in ("有效","失效") else "欠定")
        rows.append({"稳定边":[list(k[0]),list(k[1]),k[2]],"前":b,"后":a,"变化":change})
    return {"逐边变化":rows,"限制":"缺失不是失效；离开结构不等于其他边恢复；大运流年并见不构成先后。"}


def obstruction(graph, upstream, downstream, assumptions=(), *, strong_read=False):
    """P024 literal strong reading for one specified 甲/壬/丙/土 path.

    Conservative reading records damage, not complete loss. The strong reading
    is explicitly optional and conditional; no reverse implication or rescue.
    """
    if type(strong_read) is not bool:
        raise ValueError("strong_read must be bool")
    nodes={n["id"]:n for n in graph["载体"]}
    known={key(e) for e in graph["潜在关系"]}
    u,d=tuple(upstream),tuple(downstream)
    if u not in known or d not in known:
        raise ValueError("unknown path edge")
    body=next(n for n in nodes.values() if n["十神"]=="日主")
    if not (body["stem"]=="甲" and u[2]=="偏印夺食" and d[2]=="食神生财"
            and u[1]==d[0] and nodes[u[0]]["stem"]=="壬" and nodes[u[1]]["stem"]=="丙"
            and nodes[d[1]]["stem"] in "戊己"):
        raise ValueError("outside exact P024 template")
    assumptions=list(assumptions)
    states={key(e):e["条件状态"] for e in evaluate(graph,assumptions)["改变的边"]}
    s=states.get(u,"欠定")
    t=states.get(d,"欠定")
    inferred=strong_read and s=="有效"
    conflict=inferred and t=="有效"
    result="假设冲突" if conflict else "条件推得失效" if inferred else "欠定"
    extra=[] if not inferred or conflict or t=="失效" else [
        {"边":list(d),"状态":"失效","理由":"YH-P-024 强读：指定壬剋丙完全阻断该丙生指定土财"}]
    return {"上游":list(u),"下游":list(d),"上游状态":s,"下游原假设":t,
            "强读":strong_read,"结论":result,"新增条件假设":extra,
            "依据":"YH-P-024 然壬剋丙火，丙火不能生甲木之土财",
            "限制":"仅选定共享丙载体的一条生财边；强读仍需验证，未证明完全阻断，不关闭其他食伤、财或杀；去掉上游不自动恢复。"}
