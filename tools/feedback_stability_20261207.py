# -*- coding: utf-8 -*-
"""反馈裁决：独立复算 1536/384/1152（2026-12-07，r18）

四柱地支 12^4；关系：冲、六合、半会（四组三合各两段）。
稳定集：S = {r : 没有 s∈S 撤销 r}；撤销环：冲→会→合→冲。
"""
import itertools
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "feedback_stability_20261207.json")
ZHI = "子丑寅卯辰巳午未申酉戌亥"
CHONG = {frozenset(p) for p in [("子", "午"), ("丑", "未"), ("寅", "申"),
                                 ("卯", "酉"), ("辰", "戌"), ("巳", "亥")]}
HE = {frozenset(p) for p in [("子", "丑"), ("寅", "亥"), ("卯", "戌"),
                              ("辰", "酉"), ("巳", "申"), ("午", "未")]}
HUI = {frozenset(p) for p in [("申", "子"), ("子", "辰"), ("亥", "卯"), ("卯", "未"),
                               ("寅", "午"), ("午", "戌"), ("巳", "丑"), ("丑", "酉")]}
# 类型索引：0 冲，1 合，2 会；撤销环 0→2, 1→0, 2→1
REVOKE = {0: {2}, 1: {0}, 2: {1}}


def relations(q):
    rel = []
    for i, j in itertools.combinations(range(4), 2):
        p = frozenset((q[i], q[j]))
        if p in CHONG:
            rel.append((0, i, j))
        if p in HE:
            rel.append((1, i, j))
        if p in HUI:
            rel.append((2, i, j))
    return rel


def stable_sets(rel):
    n = len(rel)
    stable = []
    for mask in range(1 << n):
        S = [rel[i] for i in range(n) if mask >> i & 1]
        ok = True
        for k, r in enumerate(rel):
            in_S = mask >> k & 1
            # 只有共享位置的关系才互相撤销
            revoked = any(s[0] in REVOKE and r[0] in REVOKE[s[0]]
                          and set(r[1:]) & set(s[1:]) for s in S)
            if in_S == revoked:
                ok = False
                break
        if ok:
            stable.append(S)
    return stable


def main():
    counts = Counter()
    examples = {}
    for q in itertools.product(ZHI, repeat=4):
        rel = relations(q)
        types = {r[0] for r in rel}
        if not {0, 1, 2}.issubset(types):
            continue
        counts["three_types"] += 1
        st = stable_sets(rel)
        k = len(st)
        counts[f"stable_{k}"] += 1
        if k == 0 and "zero" not in examples:
            examples["zero"] = {"q": "".join(q), "relations": rel}
        if k == 1 and "one" not in examples:
            examples["one"] = {"q": "".join(q), "relations": rel, "stable": st}
        if k > 1 and "multi" not in examples:
            examples["multi"] = {"q": "".join(q), "relations": rel, "stable": st}
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r18",
                 "scope": "四柱地支结构域；不是出生频率。",
                 "rules": "冲、六合、半会；稳定集 S={r: 无 s∈S 撤销 r}；冲→会→合→冲。"},
        "counts": dict(counts),
        "examples": examples,
        "checks": {"three_types_1536": counts["three_types"] == 1536,
                   "zero_384": counts["stable_0"] == 384,
                   "one_1152": counts["stable_1"] == 1152},
        "findings": [
            "12^4 中同时具冲、合、会的配置 1536 个。",
            "按三关系撤销环，384 个无稳定解，1152 个唯一稳定解；本实现与 Codex 72 一致。",
            "最小无稳定例为丑午卯未：冲(年时)、合(月时)、会(日时)共享时位，形成 0→2→1→0。",
            "这是固定点语义；同步更新可能震荡，先到先占可能给多终局；稳定语义必须显式声明。",
            "384 是地支结构计数，不是现实出生率，也不能直接当择日/命理事件频率。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(counts)
    print("checks", out["checks"])
    print("zero", examples.get("zero"))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
