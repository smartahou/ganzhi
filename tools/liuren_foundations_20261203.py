# -*- coding: utf-8 -*-
"""
六壬数学基础：月将加时、四课、贼克/比用、三传与空亡 · 2026-12-03

范围：
  1. 天地盘：d=(月将-时支) mod 12，天盘(x)=x+d；
  2. 四课：干寄宫、干上/干上之上、支上/支上之上；
  3. 课内克：下贼上优先，其次上克下；多现则比用（上神阴阳=日干阴阳）；
  4. 三传：贼克/比用得初后，中、末循天盘上神；
  5. 伏吟 d=0：用《六壬大全》卷五杜传规则，与既有 21 例对照；
  6. 返吟 d=6：单列，不套普通贼克；
  7. 同课传/同三传的碰撞与空亡差异。

不引入天将吉凶；不把未实现的涉害/遥克/昴星等强行补规则。
输出：research/liuren_foundations_20261203.json
"""

import json
import os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "liuren_foundations_20261203.json")
V02 = os.path.join(ROOT, "codex-research", "候选理论v0.2复算.json")

STEMS = list("甲乙丙丁戊己庚辛壬癸")
BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")
SIDX = {s: i for i, s in enumerate(STEMS)}
BIDX = {b: i for i, b in enumerate(BRANCHES)}

STEM_ELEM = ["木", "木", "火", "火", "土", "土", "金", "金", "水", "水"]
BRANCH_ELEM = ["水", "土", "木", "木", "土", "火", "火", "土", "金", "金", "土", "水"]
ELEM_IDX = {"木": 0, "火": 1, "土": 2, "金": 3, "水": 4}


def ke(a, b):
    """a 克 b。"""
    return (ELEM_IDX[b] - ELEM_IDX[a]) % 5 == 2


# 日干寄宫
JIGONG = {"甲": "寅", "乙": "辰", "丙": "巳", "丁": "未", "戊": "巳",
          "己": "未", "庚": "申", "辛": "戌", "壬": "亥", "癸": "丑"}

# 三刑有向表：子→卯，卯→子；寅→巳→申→寅；丑→戌→未→丑；辰午酉亥自刑
XING = {}
for a, b in [("子", "卯"), ("卯", "子"), ("寅", "巳"), ("巳", "申"), ("申", "寅"),
             ("丑", "戌"), ("戌", "未"), ("未", "丑")]:
    XING[BIDX[a]] = BIDX[b]
for b in ["辰", "午", "酉", "亥"]:
    XING[BIDX[b]] = BIDX[b]


def jiazi(n):
    return STEMS[n % 10] + BRANCHES[n % 12]


def kongwang(n):
    start = (n // 10) * 10
    used = {(start + i) % 12 for i in range(10)}
    return frozenset(BRANCHES[b] for b in range(12) if b not in used)


def lessons(n, d):
    """返回四课：每课 {role, upper, lower_label, lower_elem, upper_elem, rel}。"""
    s = STEMS[n % 10]
    b = BRANCHES[n % 12]
    jig = BIDX[JIGONG[s]]
    u1 = (jig + d) % 12
    out = [{
        "lesson": 1, "role": "干",
        "upper": BRANCHES[u1],
        "lower_label": s,
        "lower_elem": STEM_ELEM[n % 10],
        "upper_elem": BRANCH_ELEM[u1],
    }]
    out.append({
        "lesson": 2, "role": "干阴",
        "upper": BRANCHES[(u1 + d) % 12],
        "lower_label": BRANCHES[u1],
        "lower_elem": BRANCH_ELEM[u1],
        "upper_elem": BRANCH_ELEM[(u1 + d) % 12],
    })
    u3 = (BIDX[b] + d) % 12
    out.append({
        "lesson": 3, "role": "支",
        "upper": BRANCHES[u3],
        "lower_label": b,
        "lower_elem": BRANCH_ELEM[BIDX[b]],
        "upper_elem": BRANCH_ELEM[u3],
    })
    out.append({
        "lesson": 4, "role": "支阴",
        "upper": BRANCHES[(u3 + d) % 12],
        "lower_label": BRANCHES[u3],
        "lower_elem": BRANCH_ELEM[u3],
        "upper_elem": BRANCH_ELEM[(u3 + d) % 12],
    })
    for x in out:
        if ke(x["lower_elem"], x["upper_elem"]):
            x["rel"] = "下贼上"
        elif ke(x["upper_elem"], x["lower_elem"]):
            x["rel"] = "上克下"
        else:
            x["rel"] = "无"
    return out


def classify(n, d):
    L = lessons(n, d)
    if d == 0:
        return {"type": "伏吟", "lessons": L, "initial": None, "anchor": None}
    if d == 6:
        return {"type": "返吟", "lessons": L, "initial": None, "anchor": None}

    xia = [x for x in L if x["rel"] == "下贼上"]
    shang = [x for x in L if x["rel"] == "上克下"]
    pool = xia if xia else shang
    base = "下贼上" if xia else ("上克下" if shang else None)
    if not pool:
        return {"type": "无课内克", "lessons": L, "initial": None, "anchor": None,
                "pool": []}
    if len(pool) == 1:
        return {"type": base + "唯一", "lessons": L,
                "initial": pool[0]["upper"], "anchor": pool[0]["role"],
                "pool": [x["upper"] for x in pool]}
    stem_par = (n % 10) % 2
    same = [x for x in pool if BIDX[x["upper"]] % 2 == stem_par]
    if len(same) == 1:
        return {"type": "比用唯一", "lessons": L,
                "initial": same[0]["upper"], "anchor": same[0]["role"],
                "pool": [x["upper"] for x in pool]}
    return {"type": "比用不决", "lessons": L, "initial": None, "anchor": None,
            "pool": [x["upper"] for x in pool]}


def fuyin(n):
    """《六壬大全》卷五杜传规则；返回初/中/末与起锚。"""
    s = STEMS[n % 10]
    b = BIDX[BRANCHES[n % 12]]
    jig = BIDX[JIGONG[s]]
    rel1 = None
    if ke(STEM_ELEM[n % 10], BRANCH_ELEM[jig]):
        rel1 = "下贼上"
    elif ke(BRANCH_ELEM[jig], STEM_ELEM[n % 10]):
        rel1 = "上克下"
    if rel1:
        initial, anchor = jig, "日"
    else:
        if (n % 10) % 2 == 0:  # 刚日
            initial, anchor = jig, "日"
        else:
            initial, anchor = b, "支"
    other = b if anchor == "日" else jig
    if XING[initial] != initial:
        middle = XING[initial]
    else:
        middle = other
    if initial == BIDX["卯"] and middle == BIDX["子"]:
        final = BIDX["午"]
    elif XING[middle] == middle:
        final = (middle + 6) % 12
    else:
        final = XING[middle]
    return {"initial": BRANCHES[initial], "middle": BRANCHES[middle],
            "final": BRANCHES[final], "anchor": anchor,
            "first_relation": rel1}


def sanc(n, d, initial):
    i = BIDX[initial]
    return (BRANCHES[i], BRANCHES[(i + d) % 12], BRANCHES[(i + 2 * d) % 12])


def course_exact(L):
    return tuple((x["upper"], x["lower_label"], x["role"]) for x in L)


def course_struct(L):
    """只保留选传送相关的结构：上神、下上关系、课位；不含日干身份/阴阳。"""
    return tuple((x["upper"], x["rel"], x["role"]) for x in L)


# ---------------------------------------------------------------------------
# 1. 21 例伏吟杜传对照
# ---------------------------------------------------------------------------
FUYIN_CASES = []
if os.path.exists(V02):
    v = json.load(open(V02, encoding="utf-8"))["liuren"]["duchuan_source_cases"]
    for c in v:
        day = c["day"]
        n = next(k for k in range(60) if jiazi(k) == day)
        got = fuyin(n)
        text = got["initial"] + got["middle"] + got["final"]
        FUYIN_CASES.append({
            "day": day, "source": c["source_transmissions"], "got": text,
            "match": text == c["source_transmissions"],
            "source_anchor": c["source_initial_anchor"], "got_anchor": got["anchor"],
        })
FUYIN_MATCH = sum(1 for x in FUYIN_CASES if x["match"])
assert FUYIN_MATCH == len(FUYIN_CASES) == 21

# ---------------------------------------------------------------------------
# 2. 全状态枚举
# ---------------------------------------------------------------------------
ROWS = []
TYPE_COUNTS = Counter()
for n in range(60):
    for d in range(12):
        c = classify(n, d)
        typ = c["type"]
        TYPE_COUNTS[typ] += 1
        row = {
            "day": jiazi(n), "n": n, "d": d, "type": typ,
            "lessons": c["lessons"], "initial": c["initial"],
            "anchor": c["anchor"], "sanc": None, "kong": sorted(kongwang(n)),
            "course_exact": course_exact(c["lessons"]),
            "course_struct": course_struct(c["lessons"]),
        }
        if typ == "伏吟":
            f = fuyin(n)
            row["initial"] = f["initial"]
            row["anchor"] = f["anchor"]
            row["sanc"] = (f["initial"], f["middle"], f["final"])
            row["fuyin_relation"] = f["first_relation"]
        elif typ in ("下贼上唯一", "上克下唯一", "比用唯一"):
            row["sanc"] = sanc(n, d, c["initial"])
        ROWS.append(row)

assert len(ROWS) == 720
assert sum(TYPE_COUNTS.values()) == 720

RESOLVED_TYPES = {"下贼上唯一", "上克下唯一", "比用唯一"}
RESOLVED = [r for r in ROWS if r["type"] in RESOLVED_TYPES]
UNRESOLVED = [r for r in ROWS if r["type"] not in RESOLVED_TYPES and r["sanc"] is None]

# 3. 去重/碰撞
EXACT_COURSES = defaultdict(list)
STRUCT_COURSES = defaultdict(list)
for r in ROWS:
    EXACT_COURSES[r["course_exact"]].append(r)
    STRUCT_COURSES[r["course_struct"]].append(r)

SANC_GROUPS = defaultdict(list)
for r in RESOLVED:
    SANC_GROUPS[r["sanc"]].append(r)

SANC_DIFF_KONG = []
for s, group in SANC_GROUPS.items():
    kongs = {tuple(r["kong"]) for r in group}
    if len(kongs) > 1:
        SANC_DIFF_KONG.append({
            "sanc": "".join(s), "n": len(group), "n_kong": len(kongs),
            "examples": [
                {"day": r["day"], "d": r["d"], "kong": r["kong"]}
                for r in group[:6]
            ],
        })

STRUCT_DIFF_SANC = []
for sig, group in STRUCT_COURSES.items():
    sancs = {r["sanc"] for r in group if r["sanc"] is not None}
    if len(sancs) > 1:
        STRUCT_DIFF_SANC.append({
            "course_struct": ["".join(x) if isinstance(x, tuple) else x for x in sig],
            "n": len(group), "n_sanc": len(sancs),
            "examples": [
                {"day": r["day"], "d": r["d"], "sanc": "".join(r["sanc"])}
                for r in group[:8]
            ],
        })

EXACT_DIFF_SANC = []
for sig, group in EXACT_COURSES.items():
    sancs = {r["sanc"] for r in group if r["sanc"] is not None}
    if len(sancs) > 1:
        EXACT_DIFF_SANC.append({
            "course_exact": ["".join(x) if isinstance(x, tuple) else x for x in sig],
            "n": len(group), "n_sanc": len(sancs),
            "examples": [
                {"day": r["day"], "d": r["d"], "sanc": "".join(r["sanc"])}
                for r in group[:8]
            ],
        })

# 4. 统计
SANC_COUNTS = Counter(r["sanc"] for r in RESOLVED)
FIBERS = sorted((len(v) for v in SANC_GROUPS.values()), reverse=True)
# 同三传不同空亡的组数
DIFF_KONG_GROUPS = len(SANC_DIFF_KONG)
# 最大三传纤维
MAX_SANC_FIBER = FIBERS[0] if FIBERS else 0

# 草稿性原创命题 P-L1
P_L1 = {
    "statement": "在 60 日 × 12 转盘的 720 个课面中，课内贼克/比用只能唯一决定一部分初传；其余状态必须引入涉害、遥克、昴星、别责、八专、伏吟、返吟等额外规则。相同三传可对应不同旬空，故同一课传不能直接给同一判断。",
    "counts": {
        "states": 720,
        "resolved_by_zeike_biyong": len(RESOLVED),
        "unresolved_by_zeike_biyong": len(UNRESOLVED),
        "fuyin": TYPE_COUNTS["伏吟"],
        "fanyin": TYPE_COUNTS["返吟"],
        "no_course_ke": TYPE_COUNTS["无课内克"],
        "biyong_undecided": TYPE_COUNTS["比用不决"],
        "distinct_sanc_resolved": len(SANC_GROUPS),
        "max_sanc_fiber": MAX_SANC_FIBER,
        "sanc_groups_with_multiple_kong": DIFF_KONG_GROUPS,
        "struct_course_groups_with_multiple_sanc": len(STRUCT_DIFF_SANC),
        "exact_course_groups_with_multiple_sanc": len(EXACT_DIFF_SANC),
    },
    "scope": "只用课内贼克/比用与天盘循上；不含天将、贵人、昼夜、涉害深浅、遥克优先级。",
    "counterexample": "见 sanc_diff_kong 与 struct_diff_sanc；同三传不同空亡者不能给同一吉凶判断。",
}

payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "月将加时/四课/贼克比用/三传/空亡；伏吟用卷五杜传规则并与 21 例对照；不引入天将吉凶。",
        "source": "六壬大全卷一起例、卷五伏吟杜传（据既有本地复算与链接，未逐字核四库本）；旬空用 60 甲子标准。",
    },
    "fuyin_validation": {
        "n": len(FUYIN_CASES), "match": FUYIN_MATCH,
        "rows": FUYIN_CASES,
    },
    "state_counts": dict(TYPE_COUNTS),
    "rows": ROWS,
    "resolved": {
        "n": len(RESOLVED),
        "distinct_sanc": len(SANC_GROUPS),
        "sanc_fiber_sizes": FIBERS,
        "sanc_counts": {"".join(k): v for k, v in SANC_COUNTS.items()},
    },
    "collisions": {
        "sanc_diff_kong": SANC_DIFF_KONG,
        "struct_diff_sanc": STRUCT_DIFF_SANC,
        "exact_diff_sanc": EXACT_DIFF_SANC,
    },
    "p_l1": P_L1,
    "conclusions": [
        "月将加时只依赖 d=(将-时) mod12；12 个 (将,时) 组合给同一盘，144 个将时对只有 12 个盘。",
        "四课由 (日干支,d) 决定；720 个状态中，课内贼克/比用可唯一决定初传的比例见 p_l1；其余需涉害/遥克/昴星等额外规则。",
        "伏吟 d=0 用卷五杜传规则复算 21/21；普通逐上 d=0 会给三传皆初，不能替代伏吟规则。",
        "返吟 d=6 单列，不套普通贼克；是否另有专条须按版本另实现。",
        "相同三传可对应不同旬空；同三传不同空亡的组数见 p_l1。课传相同不等于判断相同，空亡/天将/昼夜仍是额外输入。",
        "同结构四课可因日干阴阳不同而在比用处取不同初传；见 struct_diff_sanc。",
    ],
}

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=list)

    print("fuyin", FUYIN_MATCH, "/", len(FUYIN_CASES))
    print("types", dict(TYPE_COUNTS))
    print("resolved", len(RESOLVED), "distinct sanc", len(SANC_GROUPS),
          "max fiber", MAX_SANC_FIBER, "diff kong groups", DIFF_KONG_GROUPS)
    print("struct diff sanc groups", len(STRUCT_DIFF_SANC),
          "exact diff sanc groups", len(EXACT_DIFF_SANC))
    if STRUCT_DIFF_SANC:
        print("example struct diff:", json.dumps(STRUCT_DIFF_SANC[0], ensure_ascii=False))
    if SANC_DIFF_KONG:
        print("example sanc diff kong:", json.dumps(SANC_DIFF_KONG[0], ensure_ascii=False))
    print("wrote", OUT)
