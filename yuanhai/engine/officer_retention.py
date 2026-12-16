# -*- coding: utf-8 -*-
"""YH-P-072: check recurrence of a hypothetically removed officer or killer."""


def inspect(positions, sources, selection=None):
    if selection not in (None, "留官去杀", "留杀去官"):
        raise ValueError("unknown retention assumption")
    mixed = bool(positions.get("正官") and positions.get("偏官"))
    branches = []
    if mixed:
        for name, keep, remove in (("留官去杀", "正官", "偏官"),
                                    ("留杀去官", "偏官", "正官")):
            stages = []
            for src in sources:
                hits = [dict(p) for p in src["载体"] if p["十神"] == remove]
                stages.append({"阶段": src["阶段"], "干支": src["干支"],
                               "透干重见": [p for p in hits if p["位"] == "透干"],
                               "藏干重见": [p for p in hits if p["位"] != "透干"]})
            branches.append({"前提": name + "已有效成立", "选路": name,
                             "留": keep, "去": remove,
                             "原局留的载体": positions[keep],
                             "原局去的载体": positions[remove],
                             "阶段": stages, "效力": "欠定"})
    selected = next((b for b in branches if b["选路"] == selection), None)
    return {"原局官杀俱见": mixed, "条件分支": branches, "外部去留假设": selection,
            "条件选路": selected, "实际裁决": "欠定", "依据": "YH-P-072",
            "限制": "同类重见仅为结构事实；原局实际去留、透藏有效性和重见能否重新起作用未定"}
