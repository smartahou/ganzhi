# -*- coding: utf-8 -*-
"""R9f: finite local Boolean constraint audit, not a strength solver."""
from itertools import product
from .effect_counterfactual import key


def solve(graph, variables, clauses, max_variables=16):
    """Each clause is an OR of (edge key, Boolean efficacy) literals.

    Only explicitly selected edge variables are enumerated. Edges outside
    the projection remain unassigned; counts are not whole-chart solutions.
    """
    known = {key(e) for e in graph["潜在关系"]}
    variables = [tuple(v) for v in variables]
    if len(variables) != len(set(variables)) or not set(variables) <= known:
        raise ValueError("unknown or repeated variable")
    if len(variables) > max_variables:
        raise ValueError("projection exceeds enumeration limit")
    for c in clauses:
        if not c["依据"] or not c["解释"]:
            raise ValueError("clause needs provenance and interpretation")
        for v, value in c["任一"]:
            if tuple(v) not in variables or type(value) is not bool:
                raise ValueError("unknown variable or non-boolean literal")
    count, possible = 0, {v: set() for v in variables}
    for bits in product((False, True), repeat=len(variables)):
        model = dict(zip(variables, bits))
        if not all(any(model[tuple(v)] == val for v, val in c["任一"]) for c in clauses):
            continue
        count += 1
        for v, val in model.items():
            possible[v].add(val)
    return {"变量数": len(variables), "投影总组合": 2 ** len(variables), "相容组合": count,
            "未纳入变量数": len(known-set(variables)),
            "逐边结论": [{"边": list(v), "状态":
                        "无相容解" if not count else
                        "约束下有效" if vals == {True} else
                        "约束下失效" if vals == {False} else "欠定"}
                       for v, vals in possible.items()],
            "性质": "仅在指定原文解释与二值假设下的投影相容性；不作实际效力预测"}
