# -*- coding: utf-8 -*-
"""R9c: scoped permissions and conditional priorities, not a universal order."""
from itertools import combinations
from . import relations as rel

HE = {frozenset(x) for x in ("甲己", "乙庚", "丙辛", "丁壬", "戊癸")}


def inspect(chart, graph):
    nodes = graph["载体"]
    dm = chart["day_master"]["stem"]
    edges = graph["潜在关系"]
    body = next(n for n in nodes if n["十神"] == "日主")
    by_id = {n["id"]: n for n in nodes}
    matches = []
    for a, b in combinations(nodes, 2):
        if frozenset((a["stem"], b["stem"])) not in HE:
            continue
        pair = [a, b]
        visible = all(n["where"] == "stem" for n in pair)
        # Specific concealed blade example in YH-P-026: 甲日, 卯月藏乙,
        # visible 庚 killer. Never generalize to arbitrary hidden combinations.
        blade = (dm == "甲" and chart["pillars"][1]["branch"] == "卯"
                 and any(n["stem"] == "乙" and n["position"] == "月" and n["where"] == "hidden" for n in pair)
                 and any(n["stem"] == "庚" and n["十神"] == "偏官" and n["where"] == "stem" for n in pair))
        # C-YH-011 (YH-P-020): 壬日坐子, 戊与癸合; the text does not
        # identify which of the two visible 戊 or the concealed 戊 is involved.
        # Search only the visible-killer reading; no automatic effect assignment.
        zi_kill = (dm == "壬" and chart["pillars"][2]["branch"] == "子"
                   and any(n["stem"] == "癸" and n["position"] == "日" and n["where"] == "hidden" for n in pair)
                   and any(n["stem"] == "戊" and n["十神"] == "偏官" and n["where"] == "stem" for n in pair))
        # P049 annotated Xiji: explicitly 甲日卯时藏乙合庚.
        # Separate this witness from P026's month-blade example.
        hour_blade = (dm == "甲" and chart["pillars"][3]["branch"] == "卯"
                      and any(n["stem"] == "乙" and n["position"] == "时" and n["where"] == "hidden" for n in pair)
                      and any(n["stem"] == "庚" and n["十神"] == "偏官" and n["where"] == "stem" for n in pair))
        if not visible and not blade and not zi_kill and not hour_blade:
            continue
        target = next((n for n in pair if n["十神"] in ("正官", "偏官")), None)
        actor = next((n for n in pair if target and n["id"] != target["id"]), None)
        basis = "YH-P-026" if blade else "YH-P-090"
        scope = ("阳刃藏乙合庚特例" if blade else "甲日卯时藏乙合庚释例" if hour_blade else "壬日坐子藏癸合戊特例" if zi_kill else "透干五合")
        kind = "一般五合"
        requirements = ["实际合的成立条件"]
        affected = []
        if target and actor and actor["id"] != body["id"]:
            if target["十神"] == "偏官":
                kind = "合杀候选"
                basis = "YH-P-026" if blade else "YH-P-049（评注，待影印校核）" if hour_blade else "YH-P-020/061"
                requirements += ["身旺条件另证", "是否合去而非合来（YH-P-053）"]
                if hour_blade:
                    requirements += ["评注版本归属及实际取清另证"]
                affected = [e for e in edges if e["源"] == target["id"] and e["关系"] == "杀攻身"]
            else:
                kind = "合官候选"
                basis = "YH-P-047/074"
                requirements += ["官是否为用", "是否贪合忘官"]
                affected = [e for e in edges if e["源"] == target["id"] and e["关系"] == "官生印"]
        elif any(n["id"] == body["id"] for n in pair):
            kind = "日主自合"
            requirements += ["合与化分开", "不得等同第三方合去官杀"]
        matches.append({"两载体": [a["id"], b["id"]], "范围": scope, "类型": kind,
                        "依据": basis, "待证条件": requirements,
                        "可能受影响的边": affected, "效力": "欠定"})
    # Shared physical carrier, not repeated labels: a candidate for competition,
    # not a constraint that all combinations are mutually exclusive.
    shared = []
    for a, b in combinations(matches, 2):
        common = sorted(set(a["两载体"]) & set(b["两载体"]))
        if common:
            shared.append({"共享载体": common, "合对": [a["两载体"], b["两载体"]],
                           "排他性": "欠定"})
    # Distinguish the affected functions of one exact carrier. A structural
    # control edge neither removes its target nor suppresses every outgoing edge.
    downstream = {
        "偏印夺食": {"食伤制杀": "YH-P-024", "食神生财": "YH-P-024",
                    "食伤泄身": "YH-P-015/024（竞争推导）"},
        "伤官伤官星": {"官克身": "YH-P-013/017（竞争推导）",
                       "官生印": "YH-P-013/062（竞争推导）"},
        "财克印": {"印生身": "YH-P-023/062", "偏印夺食": "YH-P-023/024/050",
                   "印制伤官": "YH-P-023/055"},
        "印制伤官": {"伤官伤官星": "YH-P-055", "伤官生财": "YH-P-013/055（竞争推导）",
                     "食伤制杀": "YH-P-020/055（竞争推导）",
                   "食伤泄身": "YH-P-013/055（竞争推导）"},
    }
    conflicts = []
    for a in edges:
        eligible = downstream.get(a["关系"], {})
        for b in edges:
            if a["目标"] == b["源"] and b["关系"] in eligible:
                conflicts.append({"受制载体": a["目标"], "上游关系": a,
                                  "下游关系": b, "优先级": "欠定",
                                  "依据": eligible[b["关系"]],
                                  "限制": "共享载体的潜在制约；不证明下游减弱或失效"})
    # Count positions for each individual killer, never types of remedy.
    killers = []
    for n in nodes:
        if n["十神"] != "偏官":
            continue
        incoming = [e for e in edges if e["目标"] == n["id"] and e["关系"] in ("食伤制杀", "财生杀")]
        killers.append({"七杀载体": n["id"], "制杀候选": [e for e in incoming if e["关系"] == "食伤制杀"],
                        "生杀候选": [e for e in incoming if e["关系"] == "财生杀"],
                        "合杀候选": [m for m in matches if m["类型"] == "合杀候选" and n["id"] in m["两载体"]],
                        "制伏轻重": "欠定", "依据": "YH-P-019/020"})
    return {"载体": nodes, "合的权限候选": matches, "共享合对": shared,
            "上游制约": conflicts, "逐杀审查": killers,
            "规则": ["原文明确的局部权限不等于普遍权限",
                     "条件性合杀不删除杀攻身；未证合化不改变五行",
                     "一杀二三制仍须轻重得所及后续运，不以要素数断过制"],
            "全局作用优先级": "欠定"}
