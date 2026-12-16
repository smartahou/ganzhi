# -*- coding: utf-8 -*-
"""R9e: local counterfactual effect changes; no inferred efficacy or global rewrite."""

def key(edge):
    return (edge["源"], edge["目标"], edge["关系"])


def evaluate(graph, assumptions=()):
    """Compare explicitly assumed edge states with the unchanged structural graph.

    A disabled edge means only that particular relation is assumed ineffective.
    An enabled edge is likewise hypothetical, not established by this function.
    No transitive negation: a disabled path does not remove its endpoints or
    imply that an independently supported edge is disabled.
    """
    edges = {key(e): e for e in graph["潜在关系"]}
    states = {}
    for a in assumptions:
        k, state = tuple(a["边"]), a["状态"]
        if k not in edges:
            raise ValueError("unknown edge: " + repr(k))
        if state not in ("有效", "失效"):
            raise ValueError("expected 有效 or 失效")
        if not a.get("理由"):
            raise ValueError("explicit assumption reason required")
        if k in states and states[k] != state:
            raise ValueError("conflicting assumptions for one edge")
        states[k] = state

    def path_state(p):
        ks = list(zip(p["路径"], p["路径"][1:], p["关系"]))
        if len(ks) != len(p["关系"]) or any(k not in edges for k in ks):
            raise ValueError("path references unknown edge")
        vals = [states.get(k, "欠定") for k in ks]
        if "失效" in vals:
            state = "路径受阻（假设）"
        elif vals and all(v == "有效" for v in vals):
            state = "路径贯通（假设）"
        else:
            state = "欠定"
        return {**p, "逐边状态": vals, "条件状态": state}

    body = next(n["id"] for n in graph["载体"] if n["十神"] == "日主")
    # List incoming support/pressure separately. No net balance, no inference
    # from absence of an edge to absence of an element, nor vice versa.
    body_edges = [{**e, "条件状态": states.get(k, "欠定")}
                  for k, e in edges.items() if k[1] == body]
    return {"假设": [dict(a) for a in assumptions],
            "传递路径": [path_state(p) for p in graph["传递路径"]],
            "日主直接关系": body_edges,
            "改变的边": [{**edges[k], "条件状态": s} for k, s in states.items()],
            "实际旺衰": "欠定", "实际取格": "欠定", "实际用神": "欠定"}


def inspect(graph, scope):
    """Build small, one-edge-at-a-time, text-scoped sensitivity scenarios."""
    scenarios = []
    seen = set()

    def append(edge, name, basis, conditions):
        k = key(edge)
        if k in seen:
            return
        seen.add(k)
        result = evaluate(graph, [{"边": list(k), "状态": "失效", "理由": name}])
        scenarios.append({"假设": name, "依据": basis, "仍须证明": conditions,
                          "对照": result})

    for m in scope["合的权限候选"]:
        if m["类型"] != "合杀候选":
            continue
        for e in m["可能受影响的边"]:
            # P020/P026 licenses testing the specific killer's attack,
            # not removing its print generation, or every killer.
            if e["关系"] == "杀攻身":
                append(e, "若此合杀有效且该杀不再攻身", m["依据"], m["待证条件"])
    for c in scope["上游制约"]:
        e = c["下游关系"]
        append(e, "若上游制约使该下游作用失效", c["依据"],
               ["上游制约有效", "下游确实被阻而非仅减弱", "没有其他救应恢复该边"])
    return {"基线": evaluate(graph), "局部反事实": scenarios,
            "限制": "一次仅改变指定作用边；不自动推导其他边失效、不重写十神、不以路径贯通推出成格或旺衰。"}
