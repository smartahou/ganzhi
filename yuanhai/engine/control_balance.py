# -*- coding: utf-8 -*-
"""R9g: ordinal control adequacy, not cardinal strength or a prediction."""
from itertools import product

STATES = ("无有效制伏", "有制但不足", "得宜", "太过")


def possibilities(*, effective=None, adequacy=None):
    """The two inputs are independent explicit assumptions, never counts."""
    if effective is not None and type(effective) is not bool:
        raise ValueError("effective must be bool or None")
    if adequacy is not None and adequacy not in STATES:
        raise ValueError("unknown adequacy state")
    possible = [s for s in STATES
                if (effective is None or effective == (s != STATES[0]))
                and (adequacy is None or s == adequacy)]
    return possible


def compare(before=None, after=None, *, change=None, fixed_context=False):
    """Order of bins conditional on net control changing against fixed thresholds.

    '增强' and '减弱' mean net effective control, not new controller count.
    A strict change in the underlying quantity can stay within the same bin.
    Fixed context assumes the target pressure, body capacity, usable remedy,
    and adequacy boundaries stay fixed. No automatic inference of change.
    """
    if change not in (None, "增强", "减弱", "不变"):
        raise ValueError("unknown change")
    if change is not None and fixed_context is not True:
        raise ValueError("ordinal comparison needs fixed context assumption")
    b = STATES if before is None else possibilities(adequacy=before)
    a = STATES if after is None else possibilities(adequacy=after)
    pairs = []
    for x, y in product(b, a):
        ix, iy = STATES.index(x), STATES.index(y)
        if change == "增强" and iy < ix:
            continue
        if change == "减弱" and iy > ix:
            continue
        if change == "不变" and ix != iy:
            continue
        pairs.append({"原状态": x, "后状态": y})
    return {"原状态假设": before, "后状态假设": after, "净制伏变化假设": change,
            "条件固定假设": fixed_context, "相容转换": pairs,
            "性质": "序位模型的条件相容性；不证明实际力量、阈值或吉凶"}


def inspect(graph, scope):
    """Per-killer review. No number of candidates sets the ordinal state."""
    nodes = {n["id"]: n for n in graph["载体"]}
    rows = []
    for k in scope["逐杀审查"]:
        target = k["七杀载体"]
        controls = k["制杀候选"]
        control_sources = sorted({e["源"] for e in controls})
        feeds = k["生杀候选"]
        rows.append({"七杀": nodes[target],
                     "食伤制杀载体": [nodes[i] for i in control_sources],
                     "食伤载体数（非制力）": len(control_sources),
                     "生杀载体": [nodes[i] for i in sorted({e["源"] for e in feeds})],
                     "合杀候选": k["合杀候选"],
                     "实际有无制伏": "欠定", "轻重候选": possibilities(),
                     "实际轻重": "欠定",
                     "依据": ["YH-P-019", "YH-P-020", "YH-P-082"]})
    return {"逐杀": rows,
            "原文条件": [
                {"依据": "YH-P-019", "原文": "制伏得位，运复经行制伏之乡，此大贵之命也。",
                 "限制": "得位并非等于已得宜；不能据新增制伏直接判过"},
                {"依据": "YH-P-019", "原文": "如有一杀，而制伏有二三，复行制伏之运，反不作福。",
                 "限制": "一杀与实际制伏二三及后运须分别核实；候选载体数不是有效制伏数"},
                {"依据": "YH-P-019", "原文": "不可太甚，亦不可不及。",
                 "限制": "轻重得所须独立判据；不使用固定数值"}],
            "条件转换示例": [compare(s, change="增强", fixed_context=True) for s in STATES],
            "全局制伏裁决": "欠定",
            "限制": "原局、当前大运、流年不自动视为前后时序；净制伏变化及固定条件均须独立证明。"}


def repeated_control_text(*, killer_count=None, effective_control_count=None, control_luck=None, control_in_place=None):
    """Strict conditional extraction of A L543 and L547, not a chart verdict.

    Counts refer to independently established actual units, not potential
    edges. L543 and L547 are retained side by side; no priority is invented.
    """
    for v in (killer_count,effective_control_count):
        if v is not None and (type(v) is not int or v<0):
            raise ValueError("counts must be nonnegative integers or None")
    for v in (control_luck,control_in_place):
        if v is not None and type(v) is not bool:
            raise ValueError("predicates must be boolean or None")
    def match(conditions):
        return "前提不满足" if False in conditions else "条件支持" if all(v is True for v in conditions) else "欠定"
    a=match([control_in_place,control_luck])
    b=match([None if killer_count is None else killer_count==1,
             None if effective_control_count is None else effective_control_count in (2,3),control_luck])
    return {"L543":{"状态":a,"文本结论":"大贵（历史原断）"},
            "L547":{"状态":b,"文本结论":"反不作福（历史原断）"},
            "竞争":a==b=="条件支持","实际轻重":"欠定","实际吉凶":"欠定",
            "限制":"不得将得位等同得宜；一杀、实际二三制、行制伏运均须独立证实；两段若共满足不擅定优先。"}
