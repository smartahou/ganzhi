# -*- coding: utf-8 -*-
"""
模40不变量与格局依赖 · 2026-12-04

定理：
  16位环，正宫权重=宫数，总和40；W(A,B)=顺行A→B含A不含B的纯正宫权重和；
  δ(A)=1若A为间神；S(A,E)=W(A,E)+δ(A)（A≠E）。
  则 S(A,E)−S(B,E) = cand − 40·[E在A→B弧上]，cand=W(A,B)+δ(A)−δ(B)。

本脚本：
  1. 全枚举验证精确二选一（含同宫特例的修正项）；
  2. 把“主客大将同宫（关）”化为 f(S_A)=f(S_B) 的算术条件，逐局核；
  3. 把“八门杜”化为 f(S)=5，检验主客不能同时杜的算术限制；
  4. 检验“掩主大将”是否等价于始击宫位=f(主算)；
  5. 统计三才具足同时出现时的模40差限制。

输出：research/taiyi_mod40_patterns_20261204.json
"""

import importlib.util
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "alg", os.path.join(ROOT, "tools", "taiyi_algorithm_20261204.py"))
ALG = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ALG)

PALACE_NUM = {"子": 8, "艮": 3, "卯": 4, "巽": 9, "午": 2, "坤": 7, "酉": 6, "乾": 1}


def W(a, b):
    """纯正宫权重和，含a不含b；a,b为位置名。"""
    i, j = ALG.PI[a], ALG.PI[b]
    total = 0
    while i != j:
        p = ALG.POS[i]
        if p in ALG.ZHENG:
            total += ALG.ZHENG[p]
        i = (i + 1) % 16
    return total


def delta(a):
    return 1 if a in ALG.JIAN else 0


def on_arc(a, b, x):
    """x是否在a→b弧上（含a不含b）。"""
    i, j, k = ALG.PI[a], ALG.PI[b], ALG.PI[x]
    if i <= j:
        return i <= k < j
    return k >= i or k < j


def S(a, e):
    """含同宫特例：A=E时取太乙宫数。"""
    if a == e:
        return PALACE_NUM.get(e)
    return W(a, e) + delta(a)


def f(n):
    """大将宫：个位；整十取十位数（与表例 ten_drop 一致）。"""
    if n is None:
        return None
    return n // 10 if n % 10 == 0 else n % 10


# 1. 全枚举：A,B,E 取16位；A=E/B=E 也纳入，用修正项
bad = []
cases = 0
for A in ALG.POS:
    for B in ALG.POS:
        for E in ALG.ZHENG:  # 太乙只游八正宫
            cases += 1
            lhs = S(A, E) - S(B, E)
            cand = W(A, B) + delta(A) - delta(B)
            eps_a = PALACE_NUM[E] if A == E else 0
            eps_b = PALACE_NUM[E] if B == E else 0
            pred = cand - (40 if on_arc(A, B, E) else 0) + eps_a - eps_b
            if lhs != pred:
                bad.append((A, B, E, lhs, cand, pred))
print("enumerate", cases, "bad", len(bad), bad[:3])

# 2. 表内：关（主客大将同宫）⇔ f(主算)=f(客算)
rows = []
for r in ALG.ROWS:
    if r["zhu_expected"] is None or r["ke_expected"].get("rotate_plus") is None:
        continue
    sa, sb = r["zhu_expected"], r["ke_expected"]["rotate_plus"]
    fa, fb = f(sa), f(sb)
    rows.append({
        "section": r["section"], "no": r["no"],
        "sa": sa, "sb": sb, "f_sa": fa, "f_sb": fb,
        "same_general": fa == fb,
        "zhu_da": r["zhu_da"], "ke_da": r["ke_da"],
    })

# 用表内大将（有值时）核对“同宫⇔f同”
check = [x for x in rows if x["zhu_da"] is not None and x["ke_da"] is not None]
both_same = sum(1 for x in check if x["zhu_da"] == x["ke_da"])
pred_same = sum(1 for x in check if x["f_sa"] == x["f_sb"])
conf = [x for x in check if (x["zhu_da"] == x["ke_da"]) != (x["f_sa"] == x["f_sb"])]

# 3. 门杜不能同时：f(A)=f(B)=5 ⇔ 主客皆杜；若 f 不同则不能同时杜
both_du_pred = [x for x in rows if x["f_sa"] == 5 and x["f_sb"] == 5]
one_du = [x for x in rows if (x["f_sa"] == 5) != (x["f_sb"] == 5)]
# 全枚举：是否存在 A,B,E 使主客皆杜
both_du_cases = []
for A in ALG.POS:
    for B in ALG.POS:
        for E in ALG.ZHENG:
            if A == E or B == E:
                continue
            if f(S(A, E)) == 5 and f(S(B, E)) == 5:
                both_du_cases.append((A, B, E))
print("both-du cases over 16x16x8", len(both_du_cases), both_du_cases[:5])

# 4. 掩主大将：文本“掩主大将/客目掩”与始击宫位=f(主算)
import json as _json
T = _json.load(open(os.path.join(ROOT, "research", "taiyi_72_table_20261204.json"), encoding="utf-8"))
text_examples = []
for sec, key in (("阳", "yang"), ("阴", "yin")):
    for r in T[key]:
        t = r["text"]
        if "掩主大将" in t or "客目掩之" in t or "客目掩" in t:
            # 主大将宫位
            da = r.get("zhu_da")
            text_examples.append({"section": sec, "no": r["no"], "zhu_da": da,
                                  "text_has_掩": True})
# 只做记录；逐局几何判定在 extended 脚本已给

# 5. 三才具足同时出现
SANCAI = {16, 26, 36, 17, 27, 37, 18, 28, 38}
both_sancai = [x for x in rows if x["sa"] in SANCAI and x["sb"] in SANCAI]
diffs = Counter((x["sb"] - x["sa"]) % 40 for x in both_sancai)
# 主客差实际值（不用表，按定理）
diffs_exact = Counter()
for x in both_sancai:
    diffs_exact[x["sb"] - x["sa"]] += 1

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "模40二选一定理的全枚举；同宫修正；大小将/门杜/关的算术限制；三才具足共现。",
    },
    "theorem": {
        "statement": "S(A,E)-S(B,E)=cand-40*[E在A→B弧上]，cand=W(A,B)+δ(A)-δ(B)。",
        "same_palace": "A=E时S(E,E)=太乙宫数P(E)，相当于加修正项ε(A,E)=P(E)（A=E），否则0。",
        "enumeration": {"cases": cases, "failures": len(bad)},
    },
    "table_checks": {
        "n_with_both_generals": len(check),
        "table_same_general": both_same,
        "pred_same_general": pred_same,
        "conflicts": conf,
        "both_du_pred": len(both_du_pred),
        "one_du": len(one_du),
        "both_du_cases_enum": len(both_du_cases),
        "both_sancai": len(both_sancai),
        "both_sancai_diff_mod40": dict(diffs),
        "both_sancai_diff_exact": dict(diffs_exact),
    },
    "mask_general_examples": text_examples,
}

if __name__ == "__main__":
    with open(os.path.join(ROOT, "research", "taiyi_mod40_patterns_20261204.json"),
              "w", encoding="utf-8") as fh:
        json.dump(PAYLOAD, fh, ensure_ascii=False, indent=1)
    print("enumeration", cases, "failures", len(bad))
    print("generals", len(check), "table same", both_same, "pred same", pred_same,
          "conflicts", len(conf))
    print("both du", len(both_du_pred), "one du", len(one_du))
    print("both sancai", len(both_sancai), "exact diffs", dict(diffs_exact))
    print("mask examples", len(text_examples))
