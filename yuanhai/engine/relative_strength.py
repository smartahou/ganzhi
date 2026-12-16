# -*- coding: utf-8 -*-
"""R9h: contextual relative ordering and source-conditioned control effects.

An ordering is only valid within one explicitly declared quantity/context.
No conversion of element counts, seasonal labels, or 生克 directions to ranks.
"""
from collections import deque
from . import relations as rel


def order(items, comparisons=(), *, context):
    """Strict partial order with explicit provenance and transitive witnesses.

    comparisons: {"强方": str, "弱方": str, "依据": str}
    A missing directed path means unknown, not equality. A cycle means the
    assumptions are inconsistent, not that the quantities have equal strength.
    """
    items, comparisons = list(items), list(comparisons)
    if not isinstance(context, str) or not context.strip():
        raise ValueError("explicit common comparison context required")
    if len(items) != len(set(items)) or any(not isinstance(x, str) or not x for x in items):
        raise ValueError("unique named items required")
    adj = {x: [] for x in items}
    for c in comparisons:
        a, b = c["强方"], c["弱方"]
        if a not in adj or b not in adj or not c.get("依据"):
            raise ValueError("unknown quantity or missing provenance")
        adj[a].append((b, c["依据"]))
    reach = {}
    for start in items:
        todo = deque([(start, [])])
        seen = set()
        while todo:
            current, witness = todo.popleft()
            for target, why in adj[current]:
                if target in seen:
                    continue
                seen.add(target)
                path = witness + [{"强方": current, "弱方": target, "依据": why}]
                reach[start, target] = path
                todo.append((target, path))
    cycles = [reach[x,x] for x in items if (x,x) in reach]
    pairs = []
    for i, a in enumerate(items):
        for b in items[i+1:]:
            if cycles:
                state, witness = "假设冲突", []
            elif (a,b) in reach:
                state, witness = "前者强于后者（条件）", reach[a,b]
            elif (b,a) in reach:
                state, witness = "后者强于前者（条件）", reach[b,a]
            else:
                state, witness = "不可比较", []
            pairs.append({"对象": [a,b], "关系": state, "证据链": witness})
    return {"比较口径": context, "输入约束": comparisons, "一致": not cycles,
            "循环证据": cycles, "两两比较": pairs,
            "性质": "同口径严格偏序的条件推导，不证明输入强弱；不可比较不等于相等"}


# Preserve the specific textual adjectives; do not silently equate 坚 and 旺,
# 多 and 强, or assume that reverse damage eliminates the original control.
RULES = (
    ("金","木",("木坚",),"金缺","YH-P-003","金能剋木，木坚金缺"),
    ("木","土",("土重",),"木折","YH-P-003","木能剋土，土重木折"),
    ("土","水",("水多",),"土流","YH-P-003","土能剋水，水多土流"),
    ("水","火",("火多",),"水热","YH-P-003","水能剋火，火多水热"),
    ("火","金",("金多",),"火熄","YH-P-003","火能剋金，金多火熄"),
    ("火","金",("金衰",),"金销鎔","YH-P-003","金衰遇火，必见销鎔"),
    ("水","火",("火弱",),"火熄灭","YH-P-003","火弱逢水，必为熄灭"),
    ("土","水",("水弱",),"水淤塞","YH-P-003","水弱逢土，必为淤塞"),
    ("木","土",("土衰",),"土倾陷","YH-P-003","土衰遇木，必遭倾陷"),
    ("金","木",("木弱",),"木砍折","YH-P-003","木弱逢金，必为砍折"),
    ("金","木",("木柔","金重"),"木受伤","YH-P-069","木柔金重，利则伤身"),
    ("木","土",("土弱","木盛"),"土不禁木","YH-P-069","土弱而不禁木盛"),
    ("火","金",("金脆","火炎"),"损己（所指待辨）","YH-P-069","金脆火炎，多则损己"),
)


def control_conditions(source, target, *, facts=(), denied=(), effective=None):
    if rel.KE.get(source) != target:
        raise ValueError("requires a directed structural control pair")
    if effective is not None and type(effective) is not bool:
        raise ValueError("effective must be bool or None")
    facts, denied = set(facts), set(denied)
    if facts & denied:
        raise ValueError("conflicting predicates")
    rows = []
    for a,b,pred,result,basis,quote in RULES:
        if (a,b) != (source,target):
            continue
        missing = [p for p in pred if p not in facts]
        excluded = [p for p in pred if p in denied]
        state = ("前提不满足" if excluded or effective is False else
                 "条件匹配（假设）" if effective is True and not missing else "欠定")
        rows.append({"前提": list(pred), "缺失前提": missing, "否定前提": excluded,
                     "条件状态": state, "原文作用描述": result, "依据": basis, "原文": quote})
    return {"结构克向": [source,target], "作用条件假设": effective,
            "外部谓词": sorted(facts), "否定谓词": sorted(denied),
            "规则": rows, "实际相对强弱": "欠定", "实际作用": "欠定",
            "限制": "条件匹配不是实际效力；原文受伤、反伤可并见，未断互斥或克向逆转"}


def inspect(chart):
    # The five elements are aggregate comparison objects, not physical
    # carriers. Their actual common-context strength ordering is unknown.
    elems = rel.WUXING
    present = {p["stem_element"] for p in chart["pillars"]}
    present.update(h["element"] for p in chart["pillars"] for h in p["hidden"])
    # Absence in structural carriers is not an inferred strength comparison.
    return {"五行相对次序": order(elems, context="原局五行整体力量（尚无可验证统一比较尺度）"),
            "结构克对": [control_conditions(a,b) for a,b in rel.KE.items() if a in present and b in present],
            "说明": "存在性仅作检索；月令、根气、助身及作用资格仍须提供独立比较证据。"}
