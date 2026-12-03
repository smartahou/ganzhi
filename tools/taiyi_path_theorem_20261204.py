# -*- coding: utf-8 -*-
"""
太乙路径和定理与主客算差 · 2026-12-04

独立验证：
  1. 八正宫权重 8,3,4,9,2,7,6,1（总40）；任意两正宫 A,B，
     顺行 A->B（含 A 不含 B）与 B->A 之和 = 40。
  2. 间神起点各加1；两端均间神时和=42，一正一间=41。
  3. 主算-客算是否等于天目/始击之间的局部路径（带方向）。
  4. 大将/参将可达组合数；长短算与局部路径符号。
不判吉凶；只做结构定理与表校验。
输出：research/taiyi_path_theorem_20261204.json
"""

import json
import os
import sys
from collections import Counter
from itertools import combinations

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "taiyi_path_theorem_20261204.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import taiyi_algorithm_20261204 as A  # noqa: E402

POS = A.POS
PI = A.PI
ZHENG = A.ZHENG
JIAN = A.JIAN
POS_TO_SHEN = A.POS_TO_SHEN


def wpath(start_pos, end_pos):
    """16位环顺行，含起点不含终点；正宫加宫数，首间神加1，其余间神0。"""
    if start_pos == end_pos:
        return ZHENG.get(start_pos, 1)  # 同宫特例，仅用于兼容
    i = PI[start_pos]
    end = PI[end_pos]
    total = 0
    first = True
    steps = 0
    while i != end:
        pos = POS[i]
        if pos in ZHENG:
            total += ZHENG[pos]
        elif first:
            total += 1
        i = (i + 1) % 16
        first = False
        steps += 1
        if steps > 16:
            return None
    return total


def arc_contains(start_pos, end_pos, target):
    i = PI[start_pos]
    end = PI[end_pos]
    steps = 0
    while i != end:
        if POS[i] == target:
            return True
        i = (i + 1) % 16
        steps += 1
        if steps > 16:
            break
    return False


# 1. 正宫互补和
ZHENG_POS = [b for b in POS if b in ZHENG]
COMP = []
for a, b in combinations(ZHENG_POS, 2):
    s1 = wpath(a, b)
    s2 = wpath(b, a)
    COMP.append({"a": a, "b": b, "a_to_b": s1, "b_to_a": s2,
                 "sum": s1 + s2, "ok": s1 + s2 == 40})
assert all(x["ok"] for x in COMP)

# 2. 间神端点
MIXED = []
ALL_POS = POS
for a, b in combinations(ALL_POS, 2):
    s1 = wpath(a, b)
    s2 = wpath(b, a)
    n_jian = (a in JIAN) + (b in JIAN)
    expect = 40 + n_jian
    MIXED.append({"a": a, "b": b, "sum": s1 + s2,
                  "n_jian_endpoints": n_jian, "expect": expect,
                  "ok": s1 + s2 == expect})
# 同宫不在此列；全部异位
assert all(x["ok"] for x in MIXED), [x for x in MIXED if not x["ok"]][:5]

# 3. 主客差 = 局部路径
ROWS = A.ROWS
DIFF = []
for r in ROWS:
    T = r.get("tianmu_pos")
    S_pos = r["shiji_candidates"].get("rotate_plus")
    if not T or not S_pos or r.get("zhu_suan") is None or r.get("ke_suan") is None:
        continue
    E_pos = A.PAL_TO_POS.get(r["taiji"])
    if not E_pos:
        continue
    if T == S_pos:
        pred = 0
        sign = "0"
    elif arc_contains(T, E_pos, S_pos):
        # E 在 T->S 弧上：Z-K = -path(S,T)
        pred = -wpath(S_pos, T)
        sign = "-"
    else:
        # E 在 S->T 弧上：Z-K = +path(T,S)
        pred = wpath(T, S_pos)
        sign = "+"
    actual = r["zhu_suan"] - r["ke_suan"]
    DIFF.append({
        "section": r["section"], "no": r["no"],
        "tianmu": T, "shiji": S_pos, "taiji_pos": E_pos,
        "zhu": r["zhu_suan"], "ke": r["ke_suan"], "diff": actual,
        "pred": pred, "sign": sign, "ok": actual == pred,
        "long_short": "主长" if actual > 0 else ("客长" if actual < 0 else "等"),
    })
DIFF_OK = sum(1 for x in DIFF if x["ok"])
# 两种“仅两点”朴素符号约定
NAIVE_PLUS = sum(1 for x in DIFF if x["diff"] == wpath(x["tianmu"], x["shiji"]))
NAIVE_MINUS = sum(1 for x in DIFF if x["diff"] == -wpath(x["shiji"], x["tianmu"]))

# 4. 大将/参将可达组合
PAIRS = set()
for da in range(1, 10):
    can = A.ten_drop(da * 3)
    PAIRS.add((da, can))
TABLE_PAIRS = set()
for r in ROWS:
    if r.get("zhu_da") and r.get("zhu_can"):
        TABLE_PAIRS.add((r["zhu_da"], r["zhu_can"]))
    if r.get("ke_da") and r.get("ke_can"):
        TABLE_PAIRS.add((r["ke_da"], r["ke_can"]))

# 5. 长短算分布与局部路径符号
LONG_SHORT = Counter(x["long_short"] for x in DIFF)

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "路径和定理/主客差/大小将可达性；不判吉凶。",
        "warning": "‘互补和40’是加权环的算术性质；只有与主客算差/表校验结合，才具有术数意义。",
    },
    "complement_theorem": {
        "zheng_pairs": len(COMP),
        "all_ok": all(x["ok"] for x in COMP),
        "examples": COMP[:6],
    },
    "jian_endpoints": {
        "pairs": len(MIXED),
        "all_ok": all(x["ok"] for x in MIXED),
        "distribution": {f"{k[0]}间|{k[1]}": v for k, v in
                         Counter((x["n_jian_endpoints"], x["sum"]) for x in MIXED).items()},
    },
    "main_guest_diff": {
        "n": len(DIFF), "ok": DIFF_OK,
        "rate": round(DIFF_OK / len(DIFF), 4) if DIFF else None,
        "naive_plus": NAIVE_PLUS,
        "naive_minus": NAIVE_MINUS,
        "best_naive": max(NAIVE_PLUS, NAIVE_MINUS),
        "best_naive_rate": round(max(NAIVE_PLUS, NAIVE_MINUS) / len(DIFF), 4) if DIFF else None,
        "insufficient": True,
        "required_extra": "太乙宫 E（三点弧和；仅天目/始击两点不足以定差）",
        "long_short": dict(LONG_SHORT),
        "examples": DIFF[:12],
    },
    "general_pairs": {
        "possible_from_rule": sorted(PAIRS),
        "possible_count": len(PAIRS),
        "table_observed": sorted(TABLE_PAIRS),
        "table_observed_count": len(TABLE_PAIRS),
        "extra_table_pairs": sorted(TABLE_PAIRS - PAIRS),
        "unreachable_pairs": sorted(set((a, b) for a in range(1, 10)
                                        for b in range(1, 10)) - PAIRS),
    },
    "conclusions": [
        "八正宫任意两点的两条互补路径和恒为40；间神端点各加1，故一正一间=41、两间=42（120/120）。这是加权环的算术性质，不是术数独有。",
        "‘主客差=天目/始击局部路径’的朴素两点公式不成立：最佳仅49/137（35.8%），另一符号0/137。差还依赖太乙宫E，需三点弧和；不能由两目位置单独决定。",
        "因此‘路径和’的术数意义不是给出一个简单两点差公式，而是揭示：太乙宫E是主客差/长短算的必要信息，不能用两目局部关系替代。",
        "大将/参将按‘十用零/整十除九、参将三因’只有9个可达组合；表内观察到14个组合，多出5个（见表），属算法例外/转录待核，未调参。",
        "同宫、间神起点、终点排除口径仍会造成例外；不据表反拟合。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print("complement", len(COMP), all(x["ok"] for x in COMP), COMP[:3])
    print("mixed", len(MIXED), all(x["ok"] for x in MIXED),
          dict(Counter((x["n_jian_endpoints"], x["sum"]) for x in MIXED)))
    print("diff", DIFF_OK, "/", len(DIFF), dict(LONG_SHORT))
    print("pairs", len(PAIRS), sorted(PAIRS), "table", len(TABLE_PAIRS), sorted(TABLE_PAIRS))
    print("wrote", OUT)
