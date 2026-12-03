# -*- coding: utf-8 -*-
"""
六壬统一状态口径对账：Claude 旧引擎 vs DeepSeek 九宗门级联 · 2026-12-16

目的（承接“8640/8640 不能充正确、应与 716/720 统一口径逐格比较”）：
  1. 把两边映射到同一状态空间 (日干支 n∈0..59, 转盘平移 d=(将-时)∈0..11)���720 格；
  2. 逐格比较初传/三传，量化“我的全覆盖”与“DeepSeek 的 716/720”差在何处；
  3. 把 DeepSeek 未决的 4 格（别责）按原典复核：别责“刚日干合上头神，
     柔日支前三合取，中末干中寄；刚三柔六共九课”；
  4. 复核我引擎的三处已知占位/错误：涉害取首、昴星柔日、遥克用寄宫五行。

只做“算法是否复现原典取传”，不判吉凶。
"""
import sys, os, json
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import liuren_foundations_20261203 as F   # 干净：仅函数，__main__ 才写文件
import liuren_nine_20261203 as N         # 顶层已枚举 720，导入即执行（瞬时）
# 旧引擎：顶层会跑 8640 枚举并写 json，导入即执行（瞬时，可接受）

B = F.BRANCHES
bi = F.BIDX
STEM_ELEM = F.STEM_ELEM
BR = F.BRANCH_ELEM
KE = F.ke
JIGONG = F.JIGONG
lessons = F.lessons
sanc_fn = F.sanc
fuyin = F.fuyin
jiazi = F.jiazi

# 直接复用旧引擎的核心取传函数，按需构造 (将,时)=(B[d],子) 得到平移 d
import importlib.util
spec = importlib.util.spec_from_file_location(
    "old_engine", os.path.join(ROOT, "tools", "liuren_sanchuan_20261203.py"))
OLD = importlib.util.module_from_spec(spec)
spec.loader.exec_module(OLD)


def old_state(n, d):
    g = F.STEMS[n % 10]
    z = B[n % 12]
    label, sc = OLD.three_chuan(g, z, B[d], "子")
    return label, tuple(sc)


def ds_state(n, d):
    c = N.classify_nine(n, d)
    return c["rule"], (tuple(c["sanc"]) if c["sanc"] is not None else None)


# -------- 1. 720 逐格对账 --------
rows = []
same_initial = 0
same_sanc = 0
both_resolved = 0
old_only_resolved = 0
ds_only_resolved = 0
diverge_examples = defaultdict(list)

for n in range(60):
    for d in range(12):
        ol_lab, ol_s = old_state(n, d)
        ds_lab, ds_s = ds_state(n, d)
        oi = ol_s[0] if ol_s else None
        di = ds_s[0] if ds_s else None
        eq_i = (oi == di and oi is not None)
        eq_s = (ol_s == ds_s and ol_s is not None)
        if oi is not None and di is not None:
            both_resolved += 1
            if eq_i:
                same_initial += 1
        if ol_s is not None and ds_s is None:
            old_only_resolved += 1
        if ds_s is not None and ol_s is None:
            ds_only_resolved += 1
        if eq_s:
            same_sanc += 1
        rows.append({"day": jiazi(n), "n": n, "d": d,
                     "old_label": ol_lab, "old_sanc": "".join(ol_s) if ol_s else None,
                     "ds_label": ds_lab, "ds_sanc": "".join(ds_s) if ds_s else None,
                     "eq_initial": eq_i, "eq_sanc": eq_s})
        if (ol_s is not None and ds_s is not None) and not eq_i:
            key = (ol_lab, ds_lab)
            if len(diverge_examples[key]) < 4:
                diverge_examples[key].append(
                    {"day": jiazi(n), "d": d, "old": "".join(ol_s), "ds": "".join(ds_s)})

# -------- 2. DeepSeek 未决格的复核：别责 --------
# 复刻级联，定位“distinct==3 且 无课内克 且 无遥克 且 非八专”的格
def beze_states():
    out = []
    for n in range(60):
        for d in range(12):
            if d == 0 or d == 6:
                continue
            L = lessons(n, d)
            pool, base = N.course_candidates(L)
            if pool:
                continue
            if N.is_bazhuan(n, d):
                continue
            u, det = N.yaoke(n, d, L)
            if u is not None or det.get("candidates"):
                continue
            if N.distinct_lessons(L) == 3:
                out.append((n, d, L))
    return out


BEZE = beze_states()

HE = {"甲": "己", "己": "甲", "乙": "庚", "庚": "乙", "丙": "辛", "辛": "丙",
      "丁": "壬", "壬": "丁", "戊": "癸", "癸": "戊"}
# 三合局成员（+4 / +8）
def sanhe_partners(zb):
    zi = bi[zb]
    return B[(zi + 4) % 12], B[(zi + 8) % 12]


def beze_initial(n, d, L, forward):
    """刚日：合干寄宫上神；柔日：支前三合上神。返回初传。
    forward 用于柔日：True 取 z+4，False 取 z+8（用于消歧，见报告）。"""
    s = F.STEMS[n % 10]
    zb = B[n % 12]
    tianpan = lambda x: B[(bi[x] + d) % 12]
    if (n % 10) % 2 == 0:  # 刚日(阳极序号0=甲)
        he = HE[s]
        return tianpan(JIGONG[he]), "合干寄宫上神"
    else:
        p4, p8 = sanhe_partners(zb)
        pick = p4 if forward else p8
        return tianpan(pick), "支前三合上神(" + ("+4" if forward else "+8") + ")"


beze_detail = []
for n, d, L in BEZE:
    s = F.STEMS[n % 10]
    zb = B[n % 12]
    gang = ((n % 10) % 2 == 0)
    u4, why4 = beze_initial(n, d, L, True)
    u8, why8 = beze_initial(n, d, L, False)
    if gang:
        init = u4
        mid = L[0]["upper"]  # 干上
        last = N.sanc(n, d, init)[1] if False else None  # 占位，稍后统一算
        sc = (init, L[0]["upper"], N.BRANCHES[(bi[L[0]["upper"]] + d) % 12])
        note = "刚日干合上头神，中末干上循天盘"
    else:
        # 柔日：候选两种三合方向，记录；默认 +4
        init = u4
        sc = (init, L[0]["upper"], N.BRANCHES[(bi[L[0]["upper"]] + d) % 12])
        note = "柔日支前三合上神，中末干上循天盘"
    beze_detail.append({
        "day": jiazi(n), "d": d, "parity": "刚" if gang else "柔",
        "initial_fwd+4": u4, "initial_fwd+8": u8,
        "sanc_if+4": "".join(sc),
        "note": note,
    })

gang_beze = [x for x in beze_detail if x["parity"] == "刚"]
rou_beze = [x for x in beze_detail if x["parity"] == "柔"]

# 柔日 +4 / +8 哪个给出“刚三柔六共九课”中柔六？
rou_days_4 = sorted({x["day"] for x in beze_detail if x["parity"] == "柔"})
gang_days = sorted({x["day"] for x in gang_beze})

payload = {
    "meta": {"date": "2026-12-16",
             "scope": "Claude 旧 8640 引擎 与 DeepSeek 九宗门级联 在 720 状态空间逐格对账；别责复核；不判吉凶"},
    "agreement": {
        "states": 720,
        "both_resolved": both_resolved,
        "same_initial_both_resolved": same_initial,
        "same_sanc_both_resolved": same_sanc,
        "old_only_resolved": old_only_resolved,
        "ds_only_resolved": ds_only_resolved,
    },
    "divergence_by_rule_pair": {
        "%s | %s" % k: {"count": sum(1 for r in rows if r["old_label"] == k[0] and r["ds_label"] == k[1] and r["eq_initial"] is False and r["ds_sanc"] and r["old_sanc"]),
                        "examples": v}
        for k, v in diverge_examples.items()
    },
    "beze": {
        "n_states": len(beze_detail),
        "gang_days": gang_days,
        "rou_days": rou_days_4,
        "detail": beze_detail,
    },
    "rows": rows,
}

OUT = os.path.join(ROOT, "research", "liuren_unify_compare_20261216.json")
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

print("=== 720 对账 ===")
print("both_resolved", both_resolved,
      "same_initial", same_initial,
      "same_sanc", same_sanc,
      "old_only_resolved", old_only_resolved,
      "ds_only_resolved", ds_only_resolved)
print("=== 分歧（双方都resolve但初传不同）按规则对 ===")
lbl = Counter()
for r in rows:
    if r["eq_initial"] is False and r["old_sanc"] and r["ds_sanc"]:
        lbl[(r["old_label"], r["ds_label"])] += 1
for k, v in lbl.most_common():
    print("  ", k, v)
print("=== 别责复核 ===")
print("别责状态数", len(beze_detail), " 刚日", gang_days, " 柔日", rou_days_4)
for x in beze_detail:
    print("  ", x["parity"], x["day"], "d=", x["d"], "初+4", x["initial_fwd+4"],
          "初+8", x["initial_fwd+8"], "三传(+4)", x["sanc_if+4"])
print("wrote", OUT)
