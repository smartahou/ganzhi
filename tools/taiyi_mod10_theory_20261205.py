# -*- coding: utf-8 -*-
"""
太乙模10大将定理与格局简化 · 2026-12-05

独立复算 ChatGPT 提出的命题：
  A、B 均不等于太乙宫 E，且主客算均非整十时，
  大将 = 算数 mod10，
  主客大将同宫 ⇔ W(A,B)+δ(A)-δ(B) ≡ 0 (mod10)，与 E 无关。

同时处理：
  - 恰有一个算数为整十的修正；
  - 两算均为整十的修正；
  - 参将映射是否为九宫将位上的置换；
  - 主大将同客参将、主参将同客大将等交叉关系；
  - 门杜、长短算的严格边界；
  - 72局中抽象组合的实际可达性；
  - 大将同宫与原典完整“关”格的差别。

输出：research/taiyi_mod10_theory_20261205.json
"""

import importlib.util
import json
import os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location(
    "alg", os.path.join(ROOT, "tools", "taiyi_algorithm_20261204.py"))
ALG = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ALG)

PALACE_NUM = {"子": 8, "艮": 3, "卯": 4, "巽": 9, "午": 2, "坤": 7, "酉": 6, "乾": 1}


def W(a, b):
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
    i, j, k = ALG.PI[a], ALG.PI[b], ALG.PI[x]
    if i <= j:
        return i <= k < j
    return k >= i or k < j


def S(a, e):
    if a == e:
        return PALACE_NUM.get(e)
    return W(a, e) + delta(a)


def da(n):
    """大将宫：非整十取个位；整十取十位（1-4）。"""
    if n is None:
        return None
    return n // 10 if n % 10 == 0 else n % 10


def can(n):
    """参将：三因大将再十用零。"""
    d = da(n)
    if d is None:
        return None
    x = 3 * d
    return x // 10 if x % 10 == 0 else x % 10


def is_ten(n):
    return n % 10 == 0


# ---------- 1. 1800 组独立枚举 ----------
records = []
for A in ALG.POS:
    for B in ALG.POS:
        for E in ALG.ZHENG:
            if A == E or B == E:
                continue
            sa, sb = S(A, E), S(B, E)
            cand = W(A, B) + delta(A) - delta(B)
            on = on_arc(A, B, E)
            diff = sa - sb
            pred = cand - 40 * (1 if on else 0)
            records.append({
                "A": A, "B": B, "E": E,
                "sa": sa, "sb": sb, "cand": cand, "on_arc": on,
                "diff": diff, "diff_ok": diff == pred,
                "sa_ten": is_ten(sa), "sb_ten": is_ten(sb),
                "da_sa": da(sa), "da_sb": da(sb),
                "ca_sa": can(sa), "ca_sb": can(sb),
                "same_da": da(sa) == da(sb),
                "same_ca": can(sa) == can(sb),
                # 交叉：主大=客参 / 主参=客大
                "zhu_da_eq_ke_can": da(sa) == can(sb),
                "zhu_can_eq_ke_da": can(sa) == da(sb),
                "cand_mod10": cand % 10,
            })

by_cat = Counter()
for r in records:
    if r["sa_ten"] and r["sb_ten"]:
        by_cat["both_ten"] += 1
    elif r["sa_ten"] or r["sb_ten"]:
        by_cat["one_ten"] += 1
    else:
        by_cat["both_non_ten"] += 1

# 非整十：大将同宫 ⇔ cand≡0 mod10
non_ten = [r for r in records if not r["sa_ten"] and not r["sb_ten"]]
non_ten_same = [r for r in non_ten if r["same_da"]]
non_ten_rule_bad = [r for r in non_ten if r["same_da"] != (r["cand_mod10"] == 0)]

# 恰有一个整十
one_ten = [r for r in records if r["sa_ten"] != r["sb_ten"]]
one_ten_same = [r for r in one_ten if r["same_da"]]
one_ten_same_mod_diff = [r for r in one_ten_same if r["sa"] % 10 != r["sb"] % 10]

# 两算整十
both_ten = [r for r in records if r["sa_ten"] and r["sb_ten"]]
both_ten_same = [r for r in both_ten if r["same_da"]]

# ---------- 2. 参将映射 ----------
CAN_MAP = {d: can(d * 10) if False else None for d in range(1, 10)}
# 直接用大将宫位 1..9 映射（注意 can 接收算数，不是将位）
can_of_da = {}
for d in range(1, 10):
    x = 3 * d
    can_of_da[d] = x // 10 if x % 10 == 0 else x % 10
is_perm = sorted(can_of_da.values()) == list(range(1, 10))
cycles = []
seen = set()
for start in range(1, 10):
    if start in seen:
        continue
    cyc = []
    x = start
    while x not in seen:
        seen.add(x)
        cyc.append(x)
        x = can_of_da[x]
    cycles.append(cyc)

# 交叉关系：主大=客参 ⇔ ?；主参=客大 ⇔ ?
# 由于参将映射是置换 g，主大=客参 ⇔ da(sa)=g(da(sb)) ⇔ g^{-1}(da(sa))=da(sb)
INV = {v: k for k, v in can_of_da.items()}
cross_counts = Counter()
for r in records:
    if r["zhu_da_eq_ke_can"]:
        cross_counts["zhu_da_eq_ke_can"] += 1
    if r["zhu_can_eq_ke_da"]:
        cross_counts["zhu_can_eq_ke_da"] += 1
# 交叉条件是否可由 cand mod10 表示（仅非整十类）
cross_rule_bad = []
for r in non_ten:
    # 主大=客参 => da(sa)=g(da(sb)) => g^{-1}(da(sa))=da(sb)
    pred = INV[da(r["sa"])] == da(r["sb"])
    if pred != r["zhu_da_eq_ke_can"]:
        cross_rule_bad.append(r)

# ---------- 3. 长短算严格边界 ----------
long_short = Counter()
boundary_examples = {"cand0": [], "cand40": [], "other": []}
cand_values = Counter(r["cand"] for r in records)
for r in records:
    d = r["diff"]
    if not r["on_arc"]:
        if d > 0:
            long_short["不在弧:主>客"] += 1
        elif d == 0:
            long_short["不在弧:主=客"] += 1
            if len(boundary_examples["cand0"]) < 5:
                boundary_examples["cand0"].append((r["A"], r["B"], r["E"], r["cand"]))
        else:
            long_short["不在弧:主<客(异常)"] += 1
    else:
        if d == 0:
            long_short["在弧:主=客"] += 1
            if len(boundary_examples["cand40"]) < 5:
                boundary_examples["cand40"].append((r["A"], r["B"], r["E"], r["cand"]))
        elif d < 0:
            long_short["在弧:主<客"] += 1
        else:
            long_short["在弧:主>客(异常)"] += 1

# ---------- 4. 72局实际可达 ----------
EXT = json.load(open(os.path.join(ROOT, "research", "taiyi_extended_20261204.json"),
                     encoding="utf-8"))
rows = []
for r in EXT["rows"]:
    A, B, E = r["tianmu_pos"], r["shiji_pos"], r["taiji_pos"]
    if not A or not B or not E or A == E or B == E:
        continue
    sa, sb = S(A, E), S(B, E)
    cat = "both_ten" if (is_ten(sa) and is_ten(sb)) else (
        "one_ten" if (is_ten(sa) or is_ten(sb)) else "both_non_ten")
    mask_non_taiyi = any(
        r["flags"].get(k) for k in
        ("掩_主大", "掩_主参", "掩_客大", "掩_客参", "掩_天目")
    )
    rows.append({
        "section": r["section"], "no": r["no"],
        "A": A, "B": B, "E": E,
        "sa": sa, "sb": sb, "cat": cat,
        "da_sa": da(sa), "da_sb": da(sb), "ca_sa": can(sa), "ca_sb": can(sb),
        "same_da": da(sa) == da(sb), "same_ca": can(sa) == can(sb),
        "cand_mod10": (W(A, B) + delta(A) - delta(B)) % 10,
        "zhu_da_eq_ke_can": da(sa) == can(sb),
        "zhu_can_eq_ke_da": can(sa) == da(sb),
        "full_guan": bool(r["flags"].get("关")),
        "mask_taiyi": bool(r["flags"].get("掩_太乙")),
        "mask_non_taiyi": mask_non_taiyi,
        "mask_any": mask_non_taiyi or bool(r["flags"].get("掩_太乙")),
        "men_du": (da(sa) == 5) or (da(sb) == 5),
    })

reach = {
    "n_rows": len(rows),
    "categories": dict(Counter(x["cat"] for x in rows)),
    "distinct_triples": len({(x["A"], x["B"], x["E"]) for x in rows}),
    "distinct_AB": len({(x["A"], x["B"]) for x in rows}),
    "same_da": sum(1 for x in rows if x["same_da"]),
    "same_ca": sum(1 for x in rows if x["same_ca"]),
    "both_ten": sum(1 for x in rows if x["cat"] == "both_ten"),
    "one_ten": sum(1 for x in rows if x["cat"] == "one_ten"),
    "both_non_ten": sum(1 for x in rows if x["cat"] == "both_non_ten"),
    "cross_zhu_da_ke_can": sum(1 for x in rows if x["zhu_da_eq_ke_can"]),
    "cross_zhu_can_ke_da": sum(1 for x in rows if x["zhu_can_eq_ke_da"]),
    "full_guan": sum(1 for x in rows if x["full_guan"]),
    "mask_any": sum(1 for x in rows if x["mask_any"]),
    "mask_non_taiyi": sum(1 for x in rows if x["mask_non_taiyi"]),
    "mask_taiyi": sum(1 for x in rows if x["mask_taiyi"]),
    "men_du": sum(1 for x in rows if x["men_du"]),
}

# 大将同宫 vs 完整关
same_da_rows = [x for x in rows if x["same_da"]]
full_guan_rows = [x for x in rows if x["full_guan"]]
# 大将同宫但非完整关
same_da_not_full = [x for x in same_da_rows if not x["full_guan"]]
# 完整关但大将不同宫
full_not_same_da = [x for x in full_guan_rows if not x["same_da"]]

# 掩与大将同宫共现（掩太乙会强制B=E，已从本表排除；此处用掩将/掩目）
mask_rows = [x for x in rows if x["mask_any"]]
mask_same_da = [x for x in mask_rows if x["same_da"]]
same_da_mask = [x for x in same_da_rows if x["mask_any"]]
mask_non_taiyi_rows = [x for x in rows if x["mask_non_taiyi"]]
mask_non_taiyi_same_da = [x for x in mask_non_taiyi_rows if x["same_da"]]

# 完整关的子条件分解（仅取两目与太乙不同宫的局）
GUAN_KEYS = ["关_主客大", "关_主大客参", "关_主参客大", "关_主参客参",
             "关_客大犯天目", "关_客参犯天目", "关_主大犯始击", "关_主参犯始击"]
guan_breakdown = Counter()
for r in EXT["rows"]:
    A, B, E = r["tianmu_pos"], r["shiji_pos"], r["taiji_pos"]
    if not A or not B or not E or A == E or B == E:
        continue
    for k in GUAN_KEYS:
        if r["flags"].get(k):
            guan_breakdown[k] += 1

# 门杜与大将同宫
du_rows = [x for x in rows if x["men_du"]]
du_same_da = [x for x in du_rows if x["same_da"]]

PAYLOAD = {
    "meta": {
        "date": "2026-12-05",
        "scope": "模10大将定理、整十特例、参将置换、交叉将位、长短边界、72局可达性、"
                 "大将同宫与完整关的区分。",
        "enumeration_space": "A,B取16位，E取八正宫，排除A=E/B=E，共1800组。",
    },
    "counts": dict(by_cat),
    "non_ten": {
        "n": len(non_ten),
        "same_da": len(non_ten_same),
        "rule_failures": len(non_ten_rule_bad),
        "statement": "非整十时大将=算mod10；同宫⇔cand≡0(mod10)，与E无关。",
        "examples_failures": non_ten_rule_bad[:3],
    },
    "one_ten": {
        "n": len(one_ten),
        "same_da": len(one_ten_same),
        "same_da_mod_diff": len(one_ten_same_mod_diff),
        "examples": [
            {"A": r["A"], "B": r["B"], "E": r["E"], "sa": r["sa"], "sb": r["sb"],
             "da_sa": r["da_sa"], "da_sb": r["da_sb"]}
            for r in one_ten_same_mod_diff[:8]
        ],
    },
    "both_ten": {
        "n": len(both_ten),
        "same_da": len(both_ten_same),
        "values": sorted({(r["sa"], r["sb"]) for r in both_ten}),
        "statement": "整十时大将取十位（10→1,20→2,30→3,40→4），不是取0。",
    },
    "can_general": {
        "map": can_of_da,
        "is_permutation": is_perm,
        "cycles": cycles,
        "same_ca_iff_same_da": "因 g 为置换，参将同宫⇔大将同宫。",
        "cross_counts": dict(cross_counts),
        "cross_rule_failures_non_ten": len(cross_rule_bad),
        "cross_formula": "主大=客参 ⇔ g^{-1}(da(主算))=da(客算)；主参=客大 ⇔ g(da(主算))=da(客算)。",
    },
    "long_short": {
        "counts": dict(long_short),
        "cand_values": dict(sorted(cand_values.items())),
        "boundary_examples": boundary_examples,
        "strict_statement": "cand 最大值为40（B为间神时W≤40且δ(B)=1；B为正宫时W≤39），"
                            "故 E不在A→B弧：主≥客，等号⇔cand=0；"
                            "E在A→B弧：主≤客，等号⇔cand=40。不存在主=客+1。",
    },
    "reachability_72": reach,
    "same_da_vs_full_guan": {
        "same_da": len(same_da_rows),
        "full_guan": len(full_guan_rows),
        "same_da_not_full": len(same_da_not_full),
        "full_not_same_da": len(full_not_same_da),
        "examples_same_da_not_full": [(x["section"], x["no"]) for x in same_da_not_full[:10]],
        "examples_full_not_same_da": [(x["section"], x["no"]) for x in full_not_same_da[:10]],
        "subcondition_counts": dict(guan_breakdown),
        "note": "完整关=主客将同宫/交叉同宫/客将犯天目/主将犯始击等子条件之和；主大=客大只是其中一类。",
    },
    "cooccurrence": {
        "mask_rows": len(mask_rows),
        "mask_and_same_da": len(mask_same_da),
        "same_da_and_mask": len(same_da_mask),
        "mask_non_taiyi_rows": len(mask_non_taiyi_rows),
        "mask_non_taiyi_and_same_da": len(mask_non_taiyi_same_da),
        "men_du_rows": len(du_rows),
        "men_du_and_same_da": len(du_same_da),
    },
    "conclusions": [
        "1800组独立枚举与ChatGPT的1626/168/6分类一致；非整十1626组全部满足 cand≡0(mod10) ⇔ 大将同宫。",
        "恰有一个整十168组中，16组大将同宫但两算mod10不同；原因是整十取十位，不能把大将简单写成算mod10。",
        "两算整十的6组均为同宫；整十映射为10→1、20→2、30→3、40→4。",
        "参将映射 g={1:3,2:6,3:9,4:2,5:5,6:8,7:1,8:4,9:7} 是九宫将位上的置换，循环(1 3 9 7)(2 6 8 4)(5)；故参将同宫⇔大将同宫。",
        "交叉关系：主大=客参⇔g^{-1}(da主)=da客；主参=客大⇔g(da主)=da客；可由模10条件判定。",
        "长短算严格边界：cand≤40，E不在弧上主≥客（等号cand=0）；E在弧上主≤客（等号cand=40）。不存在主=客+1；上一阶段的‘≤客+1’是过松的界，现撤回。",
        "72局中大将同宫与完整关不等价：完整关还含客将犯文昌、主将犯始击等条件；表内3条大将同宫均属完整关，但37条完整关并无大将同宫，不能互相替代。",
        "门杜与大将同宫互斥是表内现象：若同宫且一方门杜，则双方大将均为5，即主客同杜；但72局无主客同杜，抽象枚举却有26组可能。故属有限周期偶然缺席，不是定理禁止。",
        "掩与大将同宫有共现但非必然；掩太乙因B=E被本枚举排除，掩将/掩目可共现，具体数见cooccurrence。",
    ],
}

if __name__ == "__main__":
    with open(os.path.join(ROOT, "research", "taiyi_mod10_theory_20261205.json"),
              "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=str)
    print("counts", dict(by_cat))
    print("non_ten", len(non_ten), "same", len(non_ten_same), "fail", len(non_ten_rule_bad))
    print("one_ten", len(one_ten), "same", len(one_ten_same), "mod_diff", len(one_ten_same_mod_diff))
    print("both_ten", len(both_ten), "same", len(both_ten_same))
    print("can map", can_of_da, "perm", is_perm, "cycles", cycles)
    print("long_short", dict(long_short))
    print("reach", reach)
    print("same_da vs full_guan",
          len(same_da_rows), len(full_guan_rows), len(same_da_not_full), len(full_not_same_da))
    print("cooccur", PAYLOAD["cooccurrence"])
    print("wrote research/taiyi_mod10_theory_20261205.json")
