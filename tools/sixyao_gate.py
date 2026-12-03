# -*- coding: utf-8 -*-
"""六爻静态门控评价（从 sixyao_state 抽出，供静态模型与动态模型共同调用）。

只做单点观测：关系存在/可及/有效/原因/恢复/恢复后效果。
未知项保留，不编码为永久不能恢复。
"""

RULES = {
    "gu": {
        "name": "古法/诸书",
        "month_break_blocks_action": True,
        "month_break_recovery_specified": False,
        "empty_blocks_action": True,
        "empty_recovers_on_chong": True,
        "combined_blocks": True,
        "dark_move_requires_wang": True,
        "advance_retreat_survives_kong_po": False,
    },
    "yehe": {
        "name": "野鹤修订法",
        "month_break_blocks_action": False,
        "month_break_recovery_specified": True,
        "empty_blocks_action": False,
        "empty_recovers_on_chong": True,
        "combined_blocks": True,
        "dark_move_requires_wang": True,
        "advance_retreat_survives_kong_po": True,
    },
}


def uniq(xs):
    out = []
    for x in xs:
        if x not in out:
            out.append(x)
    return out


def evaluate(flags, motion="动", target="他爻", wang=True, support=False,
             rule="yehe", relation="克"):
    """返回关系存在/可及/当前有效/失效原因/恢复条件/恢复后效果。"""
    r = RULES[rule]
    causes = []
    recoveries = []
    exists = relation != "无"
    reachable = not (motion == "变" and target == "他爻")
    if not exists:
        causes.append("无关系")
    if not reachable:
        causes.append("越位")
        recoveries.append("仅本位")

    # 六合章：静而逢合为“合起”，动而逢合为“合绊”。
    # 本单点模型只把动/变的合绊计为阻断；静合的“合起”未建模。
    if "combined" in flags and motion != "静":
        causes.append("合绊")
        recoveries.append("冲开合")

    if "day_break" in flags:
        causes.append("日破")
        recoveries.append("出日/未知")

    blocked_month = "month_break" in flags and (
        r["month_break_blocks_action"] or motion not in ("动", "变"))
    if blocked_month:
        causes.append("月破")
        if r["month_break_recovery_specified"]:
            recoveries.extend(["出月", "实破日", "合日"])
            if support:
                recoveries.append("日辰/动爻生助")
        else:
            recoveries.append("未知（诸书未给恢复）")

    blocked_empty = "empty" in flags and (
        r["empty_blocks_action"] or (motion == "静" and not wang))
    if blocked_empty:
        causes.append("旬空")
        recoveries.extend(["出空", "冲空", "填实"])

    if "dark_move" in flags and not wang:
        causes.append("日破")
        recoveries.append("出日/未知")

    causes = uniq(causes)
    recoveries = uniq(recoveries)
    valid = exists and reachable and not causes

    if not valid:
        current = "无效"
    elif "dark_move" in flags:
        current = "临时激活"
    elif "advance" in flags:
        current = "进/增强"
    elif "retreat" in flags:
        current = "退/减弱"
    else:
        current = "原效"

    if valid:
        post = "不适用（当前有效）"
    elif not exists:
        post = "无关系"
    elif not reachable:
        post = "仅本位可作用"
    elif blocked_month and not r["month_break_recovery_specified"]:
        if "advance" in flags or "retreat" in flags:
            post = "不进不退（古法）"
        else:
            post = "未知（月破未给恢复）"
    elif (blocked_month or blocked_empty) and \
            not r["advance_retreat_survives_kong_po"] and \
            ("advance" in flags or "retreat" in flags):
        post = "不进不退（古法）"
    elif "日破" in causes:
        post = "回到原静爻状态"
    elif "advance" in flags:
        post = "进/增强"
    elif "retreat" in flags:
        post = "退/减弱"
    else:
        post = "原效"

    return {
        "relation_exists": exists,
        "reachable": reachable,
        "valid": valid,
        "causes": causes,
        "recoveries": recoveries,
        "current_effect": current,
        "post_recovery_effect": post,
    }
