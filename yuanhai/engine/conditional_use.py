# -*- coding: utf-8 -*-
"""Conditional retention/removal in Xuanji Fu (YH-P-064).

The input strength is an explicit assumption, never inferred by counting gods.
"""
GROUPS = {"伤官": ("伤官",), "财": ("正财", "偏财"), "印": ("正印", "偏印")}


def inspect(positions, strength=None):
    if strength not in (None, "身旺", "身弱"):
        raise ValueError("strength must be 身旺, 身弱, or None")
    carriers = {name: [{"十神": god, **p} for god in gods
                       for p in positions.get(god, [])] for name, gods in GROUPS.items()}
    all_present = all(carriers.values())
    visible = all(any(p["where"] == "stem" for p in ps) for ps in carriers.values())
    # 俱彰 may mean exposed or manifest in effect, not simply present.
    # All exposed is a narrow structural proxy, not proof of efficacy.
    branches = []
    if all_present:
        for state, keep, remove in (("身旺", "财", "印"), ("身弱", "印", "财")):
            branches.append({"前提": state, "用": keep, "去": remove,
                             "用的载体": carriers[keep], "去的载体": carriers[remove],
                             "状态": "外部假设匹配" if strength == state else
                             ("外部假设不匹配" if strength else "强弱待定")})
    selected = next((b for b in branches if b["状态"] == "外部假设匹配"), None) if visible else None
    return {"载体": carriers, "全藏俱见": all_present, "三类均透": visible,
            "分叉": branches, "外部强弱假设": strength,
            "条件选路": selected, "实际裁决": "欠定",
            "依据": "YH-P-064",
            "限制": "俱彰取三类均透为窄域检索，其他口径待辨；用去不等于实际生效；不得反推身强弱"}
