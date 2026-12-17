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

def combination_changes(before, after):
    """Compare visible stem pairing candidates by stable carrier IDs, not by element.

    The five-combination table gives structural eligibility only. Scope deliberately
    excludes concealed combinations here: R9c/R10b evidence concerns natal cases.
    No effective combination, transformation, cancellation or allocation is inferred.
    """
    from itertools import combinations
    he = {frozenset(x) for x in ("甲己", "乙庚", "丙辛", "丁壬", "戊癸")}

    def collect(graph):
        nodes = [n for n in graph["载体"] if n["where"] == "stem"]
        pairs = {}
        for a, b in combinations(nodes, 2):
            if frozenset((a["stem"], b["stem"])) not in he:
                continue
            stable = tuple(sorted((tuple(a["稳定标识"]), tuple(b["稳定标识"])),
                                  key=lambda x: (x[0], x[1])))
            gods = {a["十神"], b["十神"]}
            kind = ("日主自合" if "日主" in gods else
                    "合杀候选" if "偏官" in gods else
                    "合官候选" if "正官" in gods else "一般五合")
            ids = {a["id"], b["id"]}
            related = [e for e in graph["潜在关系"] if e["源"] in ids or e["目标"] in ids]
            # All five stem pairings also have a nominal elemental control
            # direction. Do not confuse this with an actual ten-god action.
            from . import relations
            src, dst = (a, b) if relations.KE[relations.ELEM_OF_GAN[a["stem"]]] == relations.ELEM_OF_GAN[b["stem"]] else (b, a)
            assert relations.KE[relations.ELEM_OF_GAN[src["stem"]]] == relations.ELEM_OF_GAN[dst["stem"]]
            internal = [e for e in related if e["源"] in ids and e["目标"] in ids]
            outgoing = [e for e in related if e["源"] in ids and e["目标"] not in ids]
            incoming = [e for e in related if e["源"] not in ids and e["目标"] in ids]
            pairs[stable] = {"载体": [list(x) for x in stable], "类型": kind,
                             "相关潜在边": related, "实际效力": "欠定", "合化": "欠定",
                             "同对五行克向": {"源": list(src["稳定标识"]), "目标": list(dst["稳定标识"]),
                                             "实际克制": "欠定"},
                             "同对内部边": internal, "参与者对外边": outgoing, "外部对参与者边": incoming,
                             "合后作用变化": "欠定（不自动忘克、忘生或丢失载体）"}
        return pairs

    prior, current = collect(before), collect(after)
    rows = []
    for k in dict.fromkeys([*prior, *current]):
        rec = dict(current[k] if k in current else prior[k])
        rec["变化"] = ("原局已见" if k in prior and k in current else
                       "岁运新入" if k in current else "离开结构")
        rec["相关边所在阶段"] = "当前" if k in current else "原局"
        rows.append(rec)
    shared = []
    for a, b in combinations(current, 2):
        common = set(a) & set(b)
        if common:
            shared.append({"共享载体": [list(x) for x in sorted(common, key=lambda x:(x[0],x[1]))],
                           "合对": [[list(x) for x in a], [list(x) for x in b]],
                           "涉及新增合对": a not in prior or b not in prior,
                           "排他性": "欠定"})
    return {"合对变化": rows, "共享竞争": shared,
            "当前载体": after["载体"], "原局载体": before["载体"],
            "依据": "YH-P-090 五合；YH-P-052 争合妒合（特定化象）；YH-P-053 合来合去",
            "限制": "仅透干五合结构；相关边不等于受阻；日主自合不等于第三方合官杀；不从共享推出一对一或一对多；不倒填原局，不自动断化。"}
