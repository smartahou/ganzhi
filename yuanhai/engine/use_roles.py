# -*- coding: utf-8 -*-
"""R11q: separate named roles, conditional protection and actual selection."""
from .effect_counterfactual import evaluate, key

GUARDS = {
    "正官": ("伤官伤官星", "A L4837 用之为官，不可伤"),
    "正财": ("比劫分财", "A L4839 用之为财，不可劫"),
    "偏财": ("比劫分财", "A L4839 用之为财，不可劫"),
    "正印": ("财克印", "A L4841 用之为印，不可破"),
    "偏印": ("财克印", "A L4841 用之为印，不可破"),
    "食神": ("偏印夺食", "A L4843 用之食神，不可破"),
}

def inspect(graph, *, selected_use=None, assumptions=()):
    """Protection of a particular occurrence under a specified selection.
    
    An empty set proves only absence of the modeled incoming edge type.
    It is not proof of actual intact use, nor absence of all possible damage.
    No inference from ten-god names to selection.
    """
    nodes={n["id"]:n for n in graph["载体"]}
    if selected_use is not None and (type(selected_use) is not int or selected_use not in nodes
                                      or nodes[selected_use]["十神"] not in GUARDS):
        raise ValueError("selected use must identify an occurrence in the four scoped families")
    ev=evaluate(graph,list(assumptions))
    states={key(e):e["条件状态"] for e in ev["改变的边"]}
    rows=[]
    for i,n in nodes.items():
        if n["十神"] not in GUARDS:
            continue
        relation,basis=GUARDS[n["十神"]]
        edges=[e for e in graph["潜在关系"] if e["目标"]==i and e["关系"]==relation]
        hits=[{"边":list(key(e)),"状态":states.get(key(e),"欠定")} for e in edges]
        vals=[e["状态"] for e in hits]
        result=("所检伤害有效（假设）" if "有效" in vals else
                "所检边均失效（假设）" if vals and all(v=="失效" for v in vals) else
                "有结构边但效力欠定" if vals else "无所检结构伤害边")
        rows.append({"载体":n,"是否指定为用":selected_use==i,"所检伤害":relation,"逐边":hits,
                     "局部证据":result,"护用结论":
                     ("须处理所检伤害（条件裁决）" if "有效" in vals else
                      "所检伤害未成立（条件范围）" if result in ("所检边均失效（假设）","无所检结构伤害边") else "欠定")
                     if selected_use==i else "未选用，不裁护用",
                     "依据":basis,"实际可用":"欠定"})
    # Distinct elemental candidate; do not call this classical 伤官伤官星
    # or modify the historical four-guard route coverage.
    extra=[{"边":list(key(e)), "状态":states.get(key(e),"欠定"),
            "官已指定":selected_use==e["目标"],
            "依据":e["依据"],"实际护用":"欠定"}
           for e in graph["潜在关系"] if e["关系"]=="食神克官候选"]
    return {"逐载体":rows,"食神克官异名候选":extra,"指定用":nodes.get(selected_use),"实际用神":"欠定",
            "限制":"仅撮要法四类的指定作用；不将未见伤害边当作成格，不将有效伤害当作该神必不可用；不涵盖禄冲、制杀轻重及其他作用。"}
