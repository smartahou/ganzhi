# -*- coding: utf-8 -*-
"""H1 制化闭包：竞争模型与反例搜索。

这是形式模型，不赋予吉凶。目的只是检验一个命题：
“有向图的可达性是否足以判定救应是否有效”。

固定节点与边：
  Y 原神 --生--> M 中介 --生--> T 用神；Y --生--> T 直生
  J 忌神 --克--> T；J --克--> M；T --克--> J

每条边有 present（是否存在）与 gate（动/旺/不空/不合绊）。
规则：
- struct_relief: 忽略 gate，存在 Y→T 或 Y→M→T。
- effective_relief: Y→T 的 gate=1；或 Y→M、M→T 的 gate=1 且 J→M 未生效。
- direct_threat: J→T 的 gate=1。
- control: T→J 的 gate=1。
- M2（拓扑可达）: struct_relief 或 present(T→J)。
- M3（门控可达）: effective_relief 或 control。
- M4（顺序/直止）: M3 且 D=0。
- H1（形式版）: M4 且（无直接威胁 或 effective_relief）。

输出：反例与计数，供人工解释；不输出吉凶。
"""

import json
import os
from itertools import product

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "h1_countermodels_20261203.json")

EDGES = [
    ("Y", "M", "生"),
    ("M", "T", "生"),
    ("Y", "T", "生"),
    ("J", "T", "克"),
    ("J", "M", "克"),
    ("T", "J", "克"),
]
I_YM, I_MT, I_YT, I_JT, I_JM, I_TJ = range(6)


def evaluate(present, gate, d):
    struct_relief = present[I_YT] or (present[I_YM] and present[I_MT])
    effective_relief = (
        (present[I_YT] and gate[I_YT])
        or (present[I_YM] and gate[I_YM] and present[I_MT] and gate[I_MT]
            and not (present[I_JM] and gate[I_JM]))
    )
    direct_threat = present[I_JT] and gate[I_JT]
    control = present[I_TJ] and gate[I_TJ]
    m2 = struct_relief or present[I_TJ]
    m3 = effective_relief or control
    m4 = m3 and not d
    h1 = m4 and ((not direct_threat) or effective_relief)
    return {
        "struct_relief": struct_relief,
        "effective_relief": effective_relief,
        "direct_threat": direct_threat,
        "control": control,
        "M2_topology": m2,
        "M3_gated": m3,
        "M4_order": m4,
        "H1": h1,
    }


def edge_list(bits):
    return [list(e) for e, b in zip(EDGES, bits) if b]


def summarize(present, gate, d):
    return {
        "edges": edge_list(present),
        "gate": {"%s→%s%s" % (e[0], e[1], e[2]): int(g)
                 for e, g in zip(EDGES, gate) if present[EDGES.index(e)]},
        "D": d,
        "result": evaluate(present, gate, d),
    }


def search():
    rows = []
    for present in product((0, 1), repeat=6):
        if not any(present):
            continue
        for gate in product((0, 1), repeat=6):
            for d in (0, 1):
                r = evaluate(present, gate, d)
                rows.append({"present": present, "gate": gate, "d": d, "r": r})

    def pick(pred, limit=6):
        hits = [x for x in rows if pred(x)]
        hits.sort(key=lambda x: (sum(x["present"]), sum(x["gate"]), x["d"]))
        return [summarize(x["present"], x["gate"], x["d"]) for x in hits[:limit]]

    types = {
        "path_exists_but_inactive": pick(
            lambda x: x["r"]["struct_relief"] and not x["r"]["effective_relief"]),
        "topology_yes_gated_no": pick(
            lambda x: x["r"]["M2_topology"] and not x["r"]["M3_gated"]),
        "gated_yes_order_no": pick(
            lambda x: x["r"]["M3_gated"] and not x["r"]["M4_order"]),
        "threat_and_path_no_effect": pick(
            lambda x: x["r"]["direct_threat"] and x["r"]["struct_relief"]
            and not x["r"]["effective_relief"]),
        "mediator_controlled": pick(
            lambda x: x["present"][I_JM] and x["gate"][I_JM]
            and x["present"][I_YM] and x["gate"][I_YM]
            and x["present"][I_MT] and x["gate"][I_MT]
            and not x["r"]["effective_relief"]),
    }
    counts = {k: len(v) for k, v in types.items()}
    total = {k: sum(1 for x in rows if {
        "path_exists_but_inactive": x["r"]["struct_relief"] and not x["r"]["effective_relief"],
        "topology_yes_gated_no": x["r"]["M2_topology"] and not x["r"]["M3_gated"],
        "gated_yes_order_no": x["r"]["M3_gated"] and not x["r"]["M4_order"],
        "threat_and_path_no_effect": x["r"]["direct_threat"] and x["r"]["struct_relief"]
        and not x["r"]["effective_relief"],
        "mediator_controlled": x["present"][I_JM] and x["gate"][I_JM]
        and x["present"][I_YM] and x["gate"][I_YM]
        and x["present"][I_MT] and x["gate"][I_MT]
        and not x["r"]["effective_relief"],
    }[k]) for k in types}

    assert counts["topology_yes_gated_no"] > 0
    assert counts["gated_yes_order_no"] > 0
    assert counts["path_exists_but_inactive"] > 0
    assert counts["mediator_controlled"] > 0

    return {
        "model": {
            "nodes": ["Y 原神", "M 中介", "T 用神", "J 忌神"],
            "edges": [list(e) for e in EDGES],
            "M2": "结构可达：忽略 gate",
            "M3": "门控可达：边全 active，且中介未被克",
            "M4": "M3 且 D=0（直止先于生克）",
            "H1": "M4 且（无直接威胁或有效救应）",
        },
        "counterexamples": types,
        "counts": counts,
        "counts_all_combinations": total,
        "combinations": len(rows),
        "limits": [
            "布尔门控只检验可达性是否充分，不测量五行强弱。",
            "不赋吉凶；H1 与各竞争模型的输出是“路径有效/无效”。",
            "原典断法、用神取法、月令权重须另由案例集冻结。",
        ],
    }


def transitivity_counterexample():
    """Y→M→T 结构存在，但 J→M 克边 active，中介不能传递。"""
    present = [1, 1, 0, 0, 1, 0]
    gate = [1, 1, 0, 0, 1, 0]
    r = evaluate(present, gate, 0)
    assert r["struct_relief"] and not r["effective_relief"]
    return {"edges": edge_list(present), "gate": gate, "result": r,
            "note": "Y 生 M、M 生 T 结构存在，但 J 克 M 使有效传递失败"}


def main():
    data = search()
    data["transitivity_counterexample"] = transitivity_counterexample()
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print("H1 反例搜索完成：%d 个组合" % data["combinations"])
    for k, v in data["counts"].items():
        print("  %s: %d 个最小反例（全组合 %d）" %
              (k, v, data["counts_all_combinations"][k]))
    print("写入", OUT)


if __name__ == "__main__":
    main()
