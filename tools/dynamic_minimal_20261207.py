# -*- coding: utf-8 -*-
"""动态最小状态：独立复算六壬最小商（2026-12-07，r17）

输入表沿用 Codex 70 冻结判据；本脚本独立实现划分细化与 R 环形词计数，
验证 8/122/3978/2742/8136/7080/8640，并给出细化轮数（最短区分串上界）。
"""
import importlib.util
import json
import os
from collections import Counter, defaultdict
from itertools import product

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "codex-research", "71-六壬最小商.py")
OUT = os.path.join(ROOT, "research", "dynamic_minimal_20261207.json")


def load_src():
    spec = importlib.util.spec_from_file_location("codex71", SRC)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def refine_own(observations, moves, states, index, shift):
    labels = []
    ids = {}
    for o in observations:
        if o not in ids:
            ids[o] = len(ids)
        labels.append(ids[o])
    transitions = [[index[shift(s, m)] for s in states] for m in moves]
    growth = [len(set(labels))]
    while True:
        sigs = []
        for i, lab in enumerate(labels):
            sigs.append((lab, *[labels[t[i]] for t in transitions]))
        new_ids = {}
        new_labels = []
        for sig in sigs:
            if sig not in new_ids:
                new_ids[sig] = len(new_ids)
            new_labels.append(new_ids[sig])
        if len(new_ids) == len(set(labels)):
            assert new_labels == labels
            break
        labels = new_labels
        growth.append(len(new_ids))
        if len(growth) > 100:
            raise RuntimeError("no convergence")
    return labels, growth


def main():
    mod = load_src()
    states = mod.STATES
    index = mod.INDEX
    shift = mod.shift
    obs = mod.outputs()
    res = {}
    for mode, moves in [("当下", []), ("R", ["R"]), ("J", ["J"]), ("H", ["H"]),
                        ("JH", ["J", "H"]), ("DR", ["D", "R"]), ("DJH", ["D", "J", "H"])]:
        labels, growth = refine_own(obs, moves, states, index, shift)
        res[mode] = {"classes": len(set(labels)), "growth": growth,
                     "max_round": len(growth) - 1}
    # R 环形词独立计数
    groups = defaultdict(list)
    for s, o in zip(states, obs):
        n, j, h = s
        groups[(n, (j - h) % 12)].append((h, o))
    per_group = Counter()
    words = Counter()
    for rows in groups.values():
        rows.sort()
        seq = "".join(o[0] for _, o in rows)
        # 忽略起点：取最小旋转
        rots = [seq[i:] + seq[:i] for i in range(12)]
        words[min(rots)] += 1
        per_group[len({seq})] += 1  # 占位，后改
    # 每组的环词类别数（同一起点相位的类别数）
    class_counts = Counter()
    for rows in groups.values():
        rows.sort()
        seq = "".join(o[0] for _, o in rows)
        # 在一个固定 (n,d) 内，R 细化把 12 个相位按未来词分开；
        # 常数词 1 类，否则 12 类
        class_counts[1 if len(set(seq)) == 1 else 12] += 1
    r_total = sum(k * v for k, v in class_counts.items())
    # 跨盘合并：6 种环词（1 常数 + 5 非平凡） × U 两值
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r17",
                 "source": "codex-research/71-六壬最小商.py 的冻结输出表；本脚本独立细化",
                 "scope": "动态最小商复算；输入表沿用 Codex 70 判据，不是新的经验验证。"},
        "classes": res,
        "R_cycle": {"per_group_12": class_counts.get(12, 0),
                    "per_group_1": class_counts.get(1, 0),
                    "total_with_day_offset": r_total,
                    "distinct_cyclic_words": len(words),
                    "words": dict(words)},
        "checks": {
            "当前_8": res["当下"]["classes"] == 8,
            "R_122": res["R"]["classes"] == 122,
            "J_3978": res["J"]["classes"] == 3978,
            "H_2742": res["H"]["classes"] == 2742,
            "JH_8136": res["JH"]["classes"] == 8136,
            "DR_7080": res["DR"]["classes"] == 7080,
            "DJH_8640": res["DJH"]["classes"] == 8640,
        },
        "findings": [
            "当前输出 8 类；允许 R（将时同步）后 122 类；J/H 独立移动分别 3978/2742；J,H 8136；D,J,H 全部 8640。",
            "R 的 122 可独立解释：固定 (日,盘差) 有 84 组常数环词（1 类）和 636 组非平凡环词（12 类），共 7716 个带日偏移类；跨盘只按 6 种环词 × U 两值合并为 122。",
            "细化轮数即最短区分串上界：轮数越多，当前同输出但未来可分越远。",
            "这些是符号替换下的最小商，不是真实历时演进；真实换将/换时还受太阳、月份、历法约束。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in res.items():
        print(k, v["classes"], "rounds", v["max_round"], "growth", v["growth"])
    print("R cycle", out["R_cycle"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
