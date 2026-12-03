# -*- coding: utf-8 -*-
"""
太乙主客算模40不变量 · 2026-12-04

定义（16位环，正宫权重8,3,4,9,2,7,6,1；间神0）：
  W(A,B)=顺行 A->B、含A不含B 的基础权重和（间神不加δ）
  δ(A)=1 若A为间神，否则0
  S(A,E)=W(A,E)+δ(A)（A≠E）
定理：
  S(A,E)-S(B,E) ≡ W(A,B)+δ(A)-δ(B) (mod40)
  精确值：若E在A->B弧上，取 cand-40；否则取 cand。
验证：
  1. 16^3 全枚举（排除A=E/B=E）；
  2. 72局表：用天目/始击/太乙位置预测表主客差；
  3. 同宫特例单列。
输出：research/taiyi_mod40_20261204.json
"""

import json
import os
import sys
from itertools import product

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "taiyi_mod40_20261204.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import taiyi_algorithm_20261204 as A  # noqa: E402

POS, PI, ZHENG, JIAN = A.POS, A.PI, A.ZHENG, A.JIAN
PAL_TO_POS = A.PAL_TO_POS


def delta(pos):
    return 1 if pos in JIAN else 0


def wbase(start, end):
    """含起点不含终点；正宫加宫数，间神0（不含δ）。"""
    if start == end:
        return 0
    i, e = PI[start], PI[end]
    total = 0
    steps = 0
    while i != e:
        p = POS[i]
        if p in ZHENG:
            total += ZHENG[p]
        i = (i + 1) % 16
        steps += 1
        if steps > 16:
            return None
    return total


def arc_contains(start, end, target):
    i, e = PI[start], PI[end]
    steps = 0
    while i != e:
        if POS[i] == target:
            return True
        i = (i + 1) % 16
        steps += 1
        if steps > 16:
            break
    return False


def S(pos, E):
    if pos == E:
        return ZHENG[E]  # 同宫特例，单列
    return wbase(pos, E) + delta(pos)


# 1. 全枚举定理
ENUM = []
for a, b, e in product(POS, repeat=3):
    if a == e or b == e:
        continue
    lhs = S(a, e) - S(b, e)
    cand = wbase(a, b) + delta(a) - delta(b)
    ENUM.append({"a": a, "b": b, "e": e, "lhs": lhs,
                 "cand": cand, "mod40": lhs % 40 == cand % 40})
assert all(x["mod40"] for x in ENUM)
assert len(ENUM) == 16 * 16 * 16 - 16 * 16 * 2 + 16 * 1 * 1  # 排除 a=e/b=e，重复 a=b=e 一次

# 2. 表校验
ROWS = A.ROWS
ROWS_CHECK = []
for r in ROWS:
    T = r.get("tianmu_pos")
    Sp = r["shiji_candidates"].get("rotate_plus")
    E = PAL_TO_POS.get(r["taiji"])
    if not T or not Sp or not E or r.get("zhu_suan") is None or r.get("ke_suan") is None:
        continue
    if T == E or Sp == E:
        ROWS_CHECK.append({"section": r["section"], "no": r["no"],
                           "same_gong": True, "actual": r["zhu_suan"] - r["ke_suan"],
                           "pred": None, "ok": None})
        continue
    cand = wbase(T, Sp) + delta(T) - delta(Sp)
    if arc_contains(T, Sp, E):
        pred = cand - 40
    else:
        pred = cand
    actual = r["zhu_suan"] - r["ke_suan"]
    ROWS_CHECK.append({
        "section": r["section"], "no": r["no"], "same_gong": False,
        "T": T, "S": Sp, "E": E, "actual": actual,
        "cand": cand, "pred": pred, "ok": actual == pred,
        "mod40": (actual - cand) % 40 == 0,
    })

NORMAL = [x for x in ROWS_CHECK if not x["same_gong"]]
SAME = [x for x in ROWS_CHECK if x["same_gong"]]
OK = sum(1 for x in NORMAL if x["ok"])
MOD = sum(1 for x in NORMAL if x["mod40"])

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "模40不变量；同宫特例单列；不判吉凶。",
        "note": "W 为纯正宫权重和，δ为间神起点加成；不是含δ的路径和。",
    },
    "theorem": {
        "statement": "S(A,E)-S(B,E) ≡ W(A,B)+δ(A)-δ(B) (mod40)；E在A→B弧上取cand-40，否则cand。",
        "enum_n": len(ENUM),
        "enum_all_mod40": all(x["mod40"] for x in ENUM),
        "example": ENUM[0],
    },
    "table": {
        "normal_n": len(NORMAL),
        "normal_ok": OK,
        "normal_rate": round(OK / len(NORMAL), 4) if NORMAL else None,
        "mod40_ok": MOD,
        "mod40_rate": round(MOD / len(NORMAL), 4) if NORMAL else None,
        "same_gong_n": len(SAME),
        "same_gong": SAME[:12],
        "mismatch_examples": [x for x in NORMAL if not x["ok"]][:12],
    },
    "conclusions": [
        "模40不变理由16^3全枚举成立（排除与太乙同宫）。",
        "精确差值只需两个候选 cand 与 cand-40，由太乙宫E落在哪条弧决定；不是任意值。",
        "表校验：普通状态精确匹配率与mod40匹配率见 table；同宫特例单列，不混入。",
        "该定理把‘主客差’从三点弧和降为两点W+δ与E所在弧的二选一；是真实结构性约束。",
        "若表值不匹配，优先查表转录/主客算例外，而不是改定理。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print("enum", len(ENUM), all(x["mod40"] for x in ENUM))
    print("table normal", len(NORMAL), "ok", OK, "mod40", MOD)
    print("same", len(SAME))
    print("mismatch", [x for x in NORMAL if not x["ok"]][:8])
    print("wrote", OUT)
