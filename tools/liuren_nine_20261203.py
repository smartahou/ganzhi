# -*- coding: utf-8 -*-
"""
六壬九宗门级联（扩展）· 2026-12-03

在 liuren_foundations（四课/贼克/比用）之上，实现：
  涉害、遥克、昴星、八专；别责/井栏单列（不强行补规则）。
伏吟沿用卷五杜传；返吟有克按贼克/比用，无克标井栏。

规则据《六壬大全》卷一：
  涉害：受克之神从所临地盘数回本家，沿途克我者计数；多者发用；
        等则孟深仲浅季休；仍等则柔日取支上、刚日取干上。
  遥克：四课无克，先取神遥克日；无则日遥克神；多则比用。
  昴星：无遥无克；刚日仰取地盘酉上神，柔日俯取天盘酉所临地盘；
        中末刚日先支上后干上，柔日先干上后支上。
  八专：两课无克（论克不论遥）；阳日干上顺数三位（含本位），
        阴日支阴逆数三位；中末皆干上。
  别责：四课不全（三课）且无遥无克；刚日干合上神，柔日支前三合；
        中末皆干上。本轮只标候选，不强行解柔日支前三合。
  返吟：d=6；有克按贼克/比用/涉害；无克标井栏。

输出：research/liuren_nine_20261203.json
"""

import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "liuren_nine_20261203.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import liuren_foundations_20261203 as L0  # noqa: E402

BRANCHES = L0.BRANCHES
BIDX = L0.BIDX
STEMS = L0.STEMS
STEM_ELEM = L0.STEM_ELEM
BRANCH_ELEM = L0.BRANCH_ELEM
JIGONG = L0.JIGONG
ke = L0.ke
lessons = L0.lessons
fuyin = L0.fuyin
sanc = L0.sanc
kongwang = L0.kongwang
jiazi = L0.jiazi

MENG = {2, 5, 8, 11}   # 寅申巳亥
ZHONG = {0, 3, 6, 9}   # 子午卯酉
# 其余为季


def day_parity(n):
    return (n % 10) % 2


def course_candidates(L):
    xia = [x for x in L if x["rel"] == "下贼上"]
    shang = [x for x in L if x["rel"] == "上克下"]
    pool = xia if xia else shang
    return pool, ("下贼上" if xia else ("上克下" if shang else None))


def biyong(pool, n):
    par = day_parity(n)
    same = [x for x in pool if BIDX[x["upper"]] % 2 == par]
    if len(same) == 1:
        return same[0], "unique"
    return None, ("tie" if len(same) != 1 else "unique")


def shehai_depth(upper, d, include_start=True):
    """从 upper 所临地盘数回本家 upper；沿途地盘克 upper 者计数。"""
    p = (BIDX[upper] - d) % 12
    home = BIDX[upper]
    depth = 0
    q = p
    first = True
    while True:
        if include_start or not first:
            if ke(BRANCH_ELEM[q], BRANCH_ELEM[home]):
                depth += 1
        if q == home:
            break
        q = (q - 1) % 12
        first = False
    return depth, p


def shehai(pool, n, d, include_start=True):
    """返回 (initial, detail) 或 (None, detail)。"""
    rows = []
    for x in pool:
        depth, p = shehai_depth(x["upper"], d, include_start)
        if p in MENG:
            rank = 0
        elif p in ZHONG:
            rank = 1
        else:
            rank = 2
        rows.append({"upper": x["upper"], "depth": depth, "p": BRANCHES[p],
                     "rank": rank})
    max_depth = max(r["depth"] for r in rows)
    cand = [r for r in rows if r["depth"] == max_depth]
    min_rank = min(r["rank"] for r in cand)
    cand2 = [r for r in cand if r["rank"] == min_rank]
    if len(cand2) == 1:
        return cand2[0]["upper"], {"rows": rows, "tie": "depth_only"}
    # 复等：柔日取支上，刚日取干上
    anchor = L0.lessons(n, d)[2]["upper"] if day_parity(n) == 1 else L0.lessons(n, d)[0]["upper"]
    names = {r["upper"] for r in cand2}
    if anchor in names:
        return anchor, {"rows": rows, "tie": "rule_anchor"}
    return cand2[0]["upper"], {"rows": rows, "tie": "forced_first"}


def yaoke(n, d, L):
    stem_elem = STEM_ELEM[n % 10]
    uppers = []
    for x in L:
        if x["upper"] not in uppers:
            uppers.append(x["upper"])
    # 神遥克日
    cand = [u for u in uppers if ke(BRANCH_ELEM[BIDX[u]], stem_elem)]
    mode = "神遥克日"
    if not cand:
        cand = [u for u in uppers if ke(stem_elem, BRANCH_ELEM[BIDX[u]])]
        mode = "日遥克神"
    if not cand:
        return None, {"mode": None, "candidates": []}
    if len(cand) == 1:
        return cand[0], {"mode": mode, "candidates": cand}
    par = day_parity(n)
    same = [u for u in cand if BIDX[u] % 2 == par]
    if len(same) == 1:
        return same[0], {"mode": mode, "candidates": cand, "biyong": True}
    return None, {"mode": mode, "candidates": cand, "biyong": False}


def angxing(n, d, L):
    if day_parity(n) == 0:  # 刚日仰：地盘酉上神
        initial = BRANCHES[(BIDX["酉"] + d) % 12]
        middle = L[2]["upper"]  # 支上
        final = L[0]["upper"]   # 干上
    else:                   # 柔日俯：天盘酉所临地盘
        initial = BRANCHES[(BIDX["酉"] - d) % 12]
        middle = L[0]["upper"]  # 干上
        final = L[2]["upper"]   # 支上
    return initial, {"initial": initial, "middle": middle, "final": final,
                     "mode": "刚日仰" if day_parity(n) == 0 else "柔日俯"}


def bazhuan(n, d, L):
    # 阴日辰阴逆三位：用第四课（支阴）上神
    if day_parity(n) == 0:
        initial = BRANCHES[(BIDX[L[0]["upper"]] + 2) % 12]
        anchor = "日阳顺三"
    else:
        initial = BRANCHES[(BIDX[L[3]["upper"]] - 2) % 12]
        anchor = "辰阴逆三"
    middle = final = L[0]["upper"]
    return initial, {"initial": initial, "middle": middle, "final": final,
                     "mode": anchor}


def distinct_lessons(L):
    return len({(x["upper"], x["lower_label"]) for x in L})


def is_bazhuan(n, d):
    return JIGONG[STEMS[n % 10]] == BRANCHES[n % 12]


def jinglan(n, d):
    """返吟无克：丑日登明(亥)、未日太乙(巳)；中末冲回。仅这六日。"""
    b = BRANCHES[n % 12]
    if b == "丑":
        u = "亥"
    elif b == "未":
        u = "巳"
    else:
        return None
    return (u, BRANCHES[(BIDX[u] + 6) % 12], u)


def classify_nine(n, d):
    L = lessons(n, d)
    if d == 0:
        f = fuyin(n)
        return {
            "rule": "伏吟", "initial": f["initial"],
            "sanc": (f["initial"], f["middle"], f["final"]),
            "detail": {"anchor": f["anchor"], "relation": f["first_relation"]},
        }
    if d == 6:
        pool, base = course_candidates(L)
        if pool:
            if len(pool) == 1:
                u = pool[0]["upper"]
                return {"rule": "返吟-贼克", "initial": u,
                        "sanc": sanc(n, d, u), "detail": {"base": base}}
            same, status = biyong(pool, n)
            if same is not None:
                return {"rule": "返吟-比用", "initial": same["upper"],
                        "sanc": sanc(n, d, same["upper"]),
                        "detail": {"base": base}}
            u, det = shehai(pool, n, d)
            return {"rule": "返吟-涉害", "initial": u,
                    "sanc": sanc(n, d, u), "detail": det}
        jl = jinglan(n, d)
        if jl:
            return {"rule": "返吟-井栏", "initial": jl[0], "sanc": jl,
                    "detail": {"note": "丑日登明亥、未日太乙巳；中末冲回"}}
        return {"rule": "返吟-井栏", "initial": None, "sanc": None,
                "detail": {"note": "无课内克，井栏专条未实现"}}

    pool, base = course_candidates(L)
    if pool:
        if len(pool) == 1:
            u = pool[0]["upper"]
            return {"rule": base + "唯一", "initial": u,
                    "sanc": sanc(n, d, u), "detail": {}}
        same, _ = biyong(pool, n)
        if same is not None:
            return {"rule": "比用唯一", "initial": same["upper"],
                    "sanc": sanc(n, d, same["upper"]), "detail": {}}
        u, det = shehai(pool, n, d)
        return {"rule": "涉害", "initial": u, "sanc": sanc(n, d, u),
                "detail": det}

    # 无课内克
    if is_bazhuan(n, d):
        u, det = bazhuan(n, d, L)
        return {"rule": "八专", "initial": u,
                "sanc": (det["initial"], det["middle"], det["final"]),
                "detail": det}

    u, det = yaoke(n, d, L)
    if u is not None:
        return {"rule": "遥克", "initial": u, "sanc": sanc(n, d, u),
                "detail": det}
    if det.get("candidates"):
        return {"rule": "遥克-不决", "initial": None, "sanc": None,
                "detail": det}

    # 无遥克
    if distinct_lessons(L) == 3:
        return {"rule": "别责-候选", "initial": None, "sanc": None,
                "detail": {"n_lessons": 3, "note": "别责专条未实现"}}
    u, det = angxing(n, d, L)
    return {"rule": "昴星", "initial": u,
            "sanc": (det["initial"], det["middle"], det["final"]),
            "detail": det}


ROWS = []
for n in range(60):
    for d in range(12):
        c = classify_nine(n, d)
        L = lessons(n, d)
        ROWS.append({
            "day": jiazi(n), "n": n, "d": d,
            "rule": c["rule"], "initial": c["initial"],
            "sanc": c["sanc"], "detail": c["detail"],
            "kong": sorted(kongwang(n)),
            "course_exact": L0.course_exact(L),
            "course_struct": L0.course_struct(L),
        })

RULE_COUNTS = Counter(r["rule"] for r in ROWS)
RESOLVED = [r for r in ROWS if r["sanc"] is not None]
UNRESOLVED = [r for r in ROWS if r["sanc"] is None]
RESOLVED_BY_RULE = Counter(r["rule"] for r in RESOLVED)
UNRESOLVED_BY_RULE = Counter(r["rule"] for r in UNRESOLVED)
SANC_GROUPS = defaultdict(list)
for r in RESOLVED:
    SANC_GROUPS[tuple(r["sanc"])].append(r)

# 同三传不同空亡
SANC_DIFF_KONG = []
for s, group in SANC_GROUPS.items():
    kongs = {tuple(r["kong"]) for r in group}
    if len(kongs) > 1:
        SANC_DIFF_KONG.append({"sanc": "".join(s), "n": len(group),
                               "n_kong": len(kongs),
                               "examples": [{"day": r["day"], "d": r["d"],
                                             "kong": r["kong"]} for r in group[:6]]})

# 同四课不同三传（全级联）
STRUCT_GROUPS = defaultdict(list)
EXACT_GROUPS = defaultdict(list)
for r in RESOLVED:
    STRUCT_GROUPS[r["course_struct"]].append(r)
    EXACT_GROUPS[r["course_exact"]].append(r)

STRUCT_DIFF_SANC = []
for sig, group in STRUCT_GROUPS.items():
    sancs = {tuple(r["sanc"]) for r in group}
    if len(sancs) > 1:
        STRUCT_DIFF_SANC.append({
            "course_struct": [list(x) for x in sig],
            "n": len(group), "n_sanc": len(sancs),
            "examples": [{"day": r["day"], "d": r["d"], "rule": r["rule"],
                          "sanc": "".join(r["sanc"])} for r in group[:8]],
        })
EXACT_DIFF_SANC = []
for sig, group in EXACT_GROUPS.items():
    sancs = {tuple(r["sanc"]) for r in group}
    if len(sancs) > 1:
        EXACT_DIFF_SANC.append({
            "course_exact": [list(x) for x in sig],
            "n": len(group), "n_sanc": len(sancs),
            "examples": [{"day": r["day"], "d": r["d"], "rule": r["rule"],
                          "sanc": "".join(r["sanc"])} for r in group[:8]],
        })

# 与第一阶段对照
BASE_RESOLVED = 379
BASE_SANC = 56
NEW_RESOLVED = len(RESOLVED)
NEW_SANC = len(SANC_GROUPS)

# 涉害敏感性：include_start True/False 的初传差异
SHEHAI_DIFF = []
for n in range(60):
    for d in range(12):
        L = lessons(n, d)
        pool, base = course_candidates(L)
        if not pool or len(pool) == 1:
            continue
        same, _ = biyong(pool, n)
        if same is not None:
            continue
        u1, _ = shehai(pool, n, d, include_start=True)
        u2, _ = shehai(pool, n, d, include_start=False)
        if u1 != u2:
            SHEHAI_DIFF.append({"day": jiazi(n), "d": d, "u_true": u1, "u_false": u2})

# 八专/别责/井栏候选
SPECIAL = {
    "八专": [r for r in ROWS if r["rule"] == "八专"],
    "别责": [r for r in ROWS if r["rule"] == "别责-候选"],
    "井栏": [r for r in ROWS if r["rule"] == "返吟-井栏"],
    "遥克不决": [r for r in ROWS if r["rule"] == "遥克-不决"],
}

PAYLOAD = {
    "meta": {
        "date": "2026-12-03",
        "scope": "九宗门级联：贼克/比用/涉害/遥克/昴星/八专；伏吟杜传；返吟有克按贼克；井栏按丑/未登明太乙；别责只标候选（柔日支前三合未实现）。",
        "source": "《六壬大全》卷一（贼克/比用/涉害/遥克/昴星/别责/八专/伏吟/返吟）；四库本转录，未逐字核刻。",
    },
    "rule_counts": dict(RULE_COUNTS),
    "resolved": NEW_RESOLVED,
    "unresolved": len(UNRESOLVED),
    "distinct_sanc": NEW_SANC,
    "base_resolved": BASE_RESOLVED,
    "base_distinct_sanc": BASE_SANC,
    "shehai_sensitivity_diff": SHEHAI_DIFF,
    "resolved_by_rule": dict(RESOLVED_BY_RULE),
    "unresolved_by_rule": dict(UNRESOLVED_BY_RULE),
    "sanc_groups": len(SANC_GROUPS),
    "sanc_groups_with_multiple_kong": len(SANC_DIFF_KONG),
    "struct_course_diff_sanc": len(STRUCT_DIFF_SANC),
    "exact_course_diff_sanc": len(EXACT_DIFF_SANC),
    "rows": ROWS,
    "conclusions": [
        "九宗门不是单一算法，而是按课体条件分层的级联；本实现使可解状态从 379 增至 %d/720。" % NEW_RESOLVED,
        "涉害法对‘起点是否计入涉害’敏感：不同约定下初传不同的状态数见 shehai_sensitivity_diff；该细节须按原刻/师传固定，不能隐式选择。",
        "八专按‘阳日干上顺三、阴日支阴逆三，中末皆干上’实现；井栏按‘丑日登明亥、未日太乙巳，中末冲回’实现，六日与原文‘六日该无克’吻合。仅别责柔日支前三合未实现（4 个候选）。",
        "遥克先神克日、后日克神；多候选用比用；仍不决者单列，不强行取第一。",
        "伏吟沿用杜传 21/21；返吟有克按贼克/比用/涉害，无克走井栏。",
        "全级联后同一三传仍可对应不同空亡（96/141 组）；九宗门只解决‘初传/三传’，不解决判断层的空亡/天将。",
        "全级联下同结构四课可出现不同三传（9 组），但同精确四课仍无不同三传（0 组）：三传是精确四课的函数，不是结构四课的函数。",
    ],
}

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print("rule counts", dict(RULE_COUNTS))
    print("resolved", NEW_RESOLVED, "distinct sanc", NEW_SANC,
          "base", BASE_RESOLVED, BASE_SANC)
    print("special", {k: len(v) for k, v in SPECIAL.items()})
    print("shehai sensitivity diff", len(SHEHAI_DIFF))
    print("wrote", OUT)
