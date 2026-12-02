# -*- coding: utf-8 -*-
"""
跨体系映射 · 信息保留 · 结构性冲突 · 2026-12-03

独立复算天干本五行/阴阳/五运、地支本五行/三合/六气司天、纳音五行
之间的映射、联合状态、可逆性与冲突。只读仓库既有五运六气表作交叉核验；
不修改主库、不赋吉凶。

输出: research/cross_system_20261203.json
运行: python tools/cross_system_20261203.py
"""

import hashlib
import itertools
import json
import math
import os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "cross_system_20261203.json")

STEMS = "甲乙丙丁戊己庚辛壬癸"
BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
WUXING = ["木", "火", "土", "金", "水"]
CODE = {x: i for i, x in enumerate(WUXING)}
NAME = {i: x for i, x in enumerate(WUXING)}

# ---------------------------------------------------------------- 天干
# 本五行 e = floor(s/2)；阴阳 p = s mod 2；五运 u 由传统表给出。
STEM_E = [s // 2 for s in range(10)]
STEM_P = [s % 2 for s in range(10)]
STEM_U = [(2 * STEM_E[s] + STEM_P[s] + 2) % 5 for s in range(10)]
STEM_U_LINEAR = [(s + 2) % 5 for s in range(10)]

STEM_YUN = {
    "甲": "土", "己": "土", "乙": "金", "庚": "金", "丙": "水",
    "辛": "水", "丁": "木", "壬": "木", "戊": "火", "癸": "火",
}

# 五虎遁：甲己之年丙作首，乙庚之岁戊为头，丙辛庚起，丁壬壬位，戊癸甲寅。
WUHUDUN = {
    "甲": "丙", "己": "丙", "乙": "戊", "庚": "戊", "丙": "庚",
    "辛": "庚", "丁": "壬", "壬": "壬", "戊": "甲", "癸": "甲",
}

# 十干五合化气：甲己土、乙庚金、丙辛水、丁壬木、戊癸火。
WUHE = [
    ("甲", "己", "土"), ("乙", "庚", "金"), ("丙", "辛", "水"),
    ("丁", "壬", "木"), ("戊", "癸", "火"),
]

# ---------------------------------------------------------------- 地支
# 本五行：子水 丑土 寅木 卯木 辰土 巳火 午火 未土 申金 酉金 戌土 亥水
BRANCH_E = [CODE[x] for x in "水土木木土火火土金金土水"]

# 三合局：按 b mod 4 的四元陪集，局五行为旺支本五行。
# 0 申子辰水，1 巳酉丑金，2 寅午戌火，3 亥卯未木
SANHE_E = [CODE[x] for x in ["水", "金", "火", "木"]]
SANHE_NAMES = ["申子辰水局", "巳酉丑金局", "寅午戌火局", "亥卯未木局"]
SANHE_SHENG = [8, 5, 2, 11]   # 长生支：申、巳、寅、亥
SANHE_WANG = [0, 9, 6, 3]     # 帝旺支：子、酉、午、卯
SANHE_MU = [4, 1, 10, 7]      # 墓支：辰、丑、戌、未

# 六气司天：q = b mod 6。子午少阴君火、丑未太阴湿土、寅申少阳相火、
# 卯酉阳明燥金、辰戌太阳寒水、巳亥厥阴风木。
QI_NAMES = ["少陰君火", "太陰濕土", "少陽相火", "陽明燥金", "太陽寒水", "厥陰風木"]
QI_E = [CODE["火"], CODE["土"], CODE["火"], CODE["金"], CODE["水"], CODE["木"]]

# ---------------------------------------------------------------- 纳音
# 通行六十甲子纳音：每两柱一名，共 30 名。名末字即五行。
NAYIN_NAMES = [
    ("海中金", "金"), ("爐中火", "火"), ("大林木", "木"), ("路旁土", "土"),
    ("劍鋒金", "金"), ("山頭火", "火"), ("澗下水", "水"), ("城頭土", "土"),
    ("白蠟金", "金"), ("楊柳木", "木"), ("泉中水", "水"), ("屋上土", "土"),
    ("霹靂火", "火"), ("松柏木", "木"), ("長流水", "水"), ("沙中金", "金"),
    ("山下火", "火"), ("平地木", "木"), ("壁上土", "土"), ("金箔金", "金"),
    ("覆燈火", "火"), ("天河水", "水"), ("大驛土", "土"), ("釵釧金", "金"),
    ("桑柘木", "木"), ("大溪水", "水"), ("沙中土", "土"), ("天上火", "火"),
    ("石榴木", "木"), ("大海水", "水"),
]
assert len(NAYIN_NAMES) == 30
for _n, _e in NAYIN_NAMES:
    assert _n[-1] == _e, (_n, _e)

# 由名表展开为 60 柱；并与 repo 既有纳音元素表交叉核对。
NAYIN_E60 = []
for _n, _e in NAYIN_NAMES:
    NAYIN_E60.extend([_e, _e])
NAYIN_E60_REPO = [
    "金", "金", "火", "火", "木", "木", "土", "土", "金", "金",
    "火", "火", "水", "水", "土", "土", "金", "金", "木", "木",
    "水", "水", "土", "土", "火", "火", "木", "木", "水", "水",
] * 2
assert NAYIN_E60 == NAYIN_E60_REPO

# 由“天干配数 + 地支配数”求纳音五行的通行速算法。
# 干：甲乙1 丙丁2 戊己3 庚辛4 壬癸5；支：子丑午未1 寅卯申酉2 辰巳戌亥3。
# 干数+支数，>5 减 5；1木 2金 3水 4火 5土。
NAYIN_FAST = {1: "木", 2: "金", 3: "水", 4: "火", 5: "土"}


def nayin_fast(s, b):
    a = s // 2 + 1
    c = (b % 6) // 2 + 1
    t = a + c
    while t > 5:
        t -= 5
    return NAYIN_FAST[t]


# ---------------------------------------------------------------- 基础工具
def entropy(vals):
    n = len(vals)
    c = Counter(vals)
    return -sum((v / n) * math.log2(v / n) for v in c.values())


def entropy_joint(*cols):
    return entropy(list(zip(*cols)))


def mutual_info(a, b):
    return entropy(a) + entropy(b) - entropy_joint(a, b)


def r4(x):
    """保留四位；把浮点 -0.0 归一为 0.0。"""
    return 0.0 if abs(x) < 5e-5 else round(x, 4)


def determines(a, b):
    """a 是否唯一决定 b（在给定 60 样本上）。"""
    seen = {}
    for x, y in zip(a, b):
        if x in seen and seen[x] != y:
            return False
        seen[x] = y
    return True


def rel(a, b):
    """a、b 为五行编码；返回 a 相对 b 的关系。"""
    d = (b - a) % 5
    return {0: "同", 1: "生", 2: "克", 3: "被克", 4: "被生"}[d]


def rel_desc(a, b):
    d = (b - a) % 5
    if d == 0:
        return "同"
    if d == 1:
        return "前者生后者"
    if d == 2:
        return "前者克后者"
    if d == 3:
        return "后者克前者"
    return "后者生前者"


CHECKS = []


def check(cid, desc, cond, detail=""):
    CHECKS.append({"id": cid, "desc": desc, "pass": bool(cond), "detail": detail})
    assert cond, "%s: %s" % (cid, desc)


# ---------------------------------------------------------------- 60 甲子
N = list(range(60))
JIAZI = []
for n in range(60):
    s, b = n % 10, n % 12
    assert s % 2 == b % 2
    assert STEM_U[s] == STEM_U_LINEAR[s]
    assert NAME[STEM_U[s]] == STEM_YUN[STEMS[s]]
    JIAZI.append({
        "n": n, "jiazi": STEMS[s] + BRANCHES[b],
        "s": s, "stem": STEMS[s], "b": b, "branch": BRANCHES[b],
        "e": STEM_E[s], "e_name": NAME[STEM_E[s]],
        "p": STEM_P[s], "p_name": "阳" if STEM_P[s] == 0 else "阴",
        "u": STEM_U[s], "u_name": NAME[STEM_U[s]],
        "B": BRANCH_E[b], "B_name": NAME[BRANCH_E[b]],
        "H": b % 4, "H_name": SANHE_NAMES[b % 4],
        "H_e": SANHE_E[b % 4], "H_e_name": NAME[SANHE_E[b % 4]],
        "Q": b % 6, "Q_name": QI_NAMES[b % 6],
        "Qe": QI_E[b % 6], "Qe_name": NAME[QI_E[b % 6]],
        "Ne": CODE[NAYIN_E60[n]], "Ne_name": NAYIN_E60[n],
        "Nn": n // 2, "Nn_name": NAYIN_NAMES[n // 2][0],
    })

check("jiazi_60", "60 甲子由奇偶一致子群给出", len(JIAZI) == 60,
      "n mod 10 与 n mod 12 同奇偶")


def attr_label(k, v):
    if k == "u":
        return "五运=" + NAME[v]
    if k == "b":
        return "地支=" + BRANCHES[v]
    if k == "H":
        return "三合=" + SANHE_NAMES[v]
    if k == "Q":
        return "司天=" + QI_NAMES[v]
    if k == "e":
        return "本五行=" + NAME[v]
    if k == "B":
        return "支本五行=" + NAME[v]
    if k == "Ne":
        return "纳音=" + NAME[v]
    if k == "p":
        return "阴阳=" + ("阳" if v == 0 else "阴")
    if k == "Nn":
        return "纳音名=" + NAYIN_NAMES[v][0]
    return "%s=%s" % (k, v)


def convert(known):
    """局部转换：按已知属性过滤 60 柱表；只做表内重建，不做预测。"""
    rows = [r for r in JIAZI if all(r.get(k) == v for k, v in known.items())]
    if len(rows) == 1:
        status = "unique"
    elif rows:
        status = "ambiguous"
    else:
        status = "none"
    return {"known": known,
            "known_label": "，".join(attr_label(k, v) for k, v in known.items()),
            "status": status,
            "candidates": [r["jiazi"] for r in rows],
            "n": len(rows)}


CONVERSION_EXAMPLES = [
    ({"u": 2, "b": 0}, "unique", ["甲子"]),
    ({"u": 3, "b": 1}, "unique", ["乙丑"]),
    ({"H": 0, "Q": 0, "e": 0}, "unique", ["甲子"]),
    ({"p": 0, "Nn": 0}, "unique", ["甲子"]),
    ({"p": 1, "Nn": 0}, "unique", ["乙丑"]),
    ({"B": 4, "H": 0, "Ne": 3}, "unique", ["甲子"]),
    ({"H": 1, "Q": 3, "e": 1}, "unique", ["丁酉"]),
    ({"e": 0, "Nn": 0}, "ambiguous", ["甲子", "乙丑"]),
]
conversion_rows = []
for known, want_status, want_cand in CONVERSION_EXAMPLES:
    got = convert(known)
    assert got["status"] == want_status and got["candidates"] == want_cand, (known, got)
    conversion_rows.append(got)
check("convert_model", "局部转换模型：唯一/歧义状态可复算",
      all(r["status"] in ("unique", "ambiguous", "none") for r in conversion_rows),
      "%d 个示例" % len(conversion_rows))
check("wuyun_formula", "u=(2e+p+2) mod 5 与 u=(s+2) mod 5 等价",
      STEM_U == STEM_U_LINEAR,
      "；".join("%s:e%d,p%d,u%d" % (STEMS[s], STEM_E[s], STEM_P[s], STEM_U[s])
               for s in range(10)))
check("wuyun_table", "公式复现传统五运表（甲己土…戊癸火）",
      all(NAME[STEM_U[s]] == STEM_YUN[STEMS[s]] for s in range(10)))

# 传统推导链：年干 →（五虎遁）正月干 → 正月干本五行 →（生）中运。
# 类经图翼：甲己之岁正月首建丙寅，丙火生土，故甲己为土运；余同。
wuhudun_rows = []
for s in range(10):
    t = (2 * s + 2) % 10          # 正月干索引
    assert STEMS[t] == WUHUDUN[STEMS[s]], (STEMS[s], STEMS[t], WUHUDUN[STEMS[s]])
    u_month = (STEM_E[t] + 1) % 5  # 正月干五行生中运
    wuhudun_rows.append({
        "stem": STEMS[s], "s": s,
        "month_stem": STEMS[t], "month_s": t,
        "month_element": NAME[STEM_E[t]],
        "generated": NAME[u_month],
        "equals_u": u_month == STEM_U[s],
    })
check("wuhudun", "五运表可由五虎遁+五行生推出",
      all(r["equals_u"] for r in wuhudun_rows),
      "；".join("%s→正月%s(%s)→生%s" % (r["stem"], r["month_stem"],
                                     r["month_element"], r["generated"])
               for r in wuhudun_rows))

# 五运表与十干五合化气表逐项相同；五合对即 u 的纤维。
wuhe_rows = []
for a, b, elem in WUHE:
    sa, sb = STEMS.index(a), STEMS.index(b)
    assert (sb - sa) % 10 == 5
    assert STEM_U[sa] == STEM_U[sb] == CODE[elem], (a, b, elem)
    wuhe_rows.append({
        "pair": a + b, "a": a, "b": b, "s_a": sa, "s_b": sb,
        "element": elem, "u_a": STEM_U[sa], "u_b": STEM_U[sb],
        "same_fiber": STEM_U[sa] == STEM_U[sb],
        "same_as_wuyun": NAME[STEM_U[sa]] == elem,
    })
check("wuhe_identity", "五运表与十干五合化气表逐项相同；五合对即五运纤维",
      all(r["same_fiber"] and r["same_as_wuyun"] for r in wuhe_rows),
      "；".join("%s=%s" % (r["pair"], r["element"]) for r in wuhe_rows))

# ---------------------------------------------------------------- 天干层
stem_rows = []
for s in range(10):
    rel_ey = rel(STEM_E[s], STEM_U[s])
    stem_rows.append({
        "s": s, "stem": STEMS[s], "e": STEM_E[s], "e_name": NAME[STEM_E[s]],
        "p": STEM_P[s], "p_name": "阳" if STEM_P[s] == 0 else "阴",
        "u": STEM_U[s], "u_name": NAME[STEM_U[s]],
        "e_to_u": rel_ey, "e_to_u_desc": rel_desc(STEM_E[s], STEM_U[s]),
        "formula": "(2*%d+%d+2) mod 5 = %d" % (STEM_E[s], STEM_P[s], STEM_U[s]),
    })

fixed_p = {}
for p in (0, 1):
    pairs = [(e, u) for e, pp, u in zip(STEM_E, STEM_P, STEM_U) if pp == p]
    fixed_p[p] = {
        "p_name": "阳" if p == 0 else "阴",
        "map": [{"e": e, "e_name": NAME[e], "u": u, "u_name": NAME[u]} for e, u in pairs],
        "bijective": len({u for _, u in pairs}) == 5,
    }
check("fixed_p_bijection", "固定阴阳层 e→u 为双射", all(x["bijective"] for x in fixed_p.values()))

step_map = []
for d in (1, 2):
    rows = []
    for e in range(5):
        rows.append({"from_e": e, "to_e": (e + d) % 5,
                     "from_u": STEM_U[2 * e], "to_u": STEM_U[2 * ((e + d) % 5)],
                     "delta_u": (STEM_U[2 * ((e + d) % 5)] - STEM_U[2 * e]) % 5})
    step_map.append({"delta_e": d, "rows": rows})

relation_counts = Counter(r["e_to_u"] for r in stem_rows)
check("relation_uniform", "本五行与五运的五行关系五类各 2 干",
      dict(relation_counts) == {"克": 2, "被克": 2, "被生": 2, "同": 2, "生": 2},
      str(dict(relation_counts)))
same_stems = [r["stem"] for r in stem_rows if r["e"] == r["u"]]
check("same_stems", "本五行与五运相同的天干仅为己、庚", same_stems == ["己", "庚"], str(same_stems))

# 天干信息结构
E = [r["e"] for r in JIAZI]
P = [r["p"] for r in JIAZI]
U = [r["u"] for r in JIAZI]
S = [r["s"] for r in JIAZI]
stem_info = {
    "states": {"e": len(set(E)), "p": len(set(P)), "u": len(set(U)),
               "e_p": len(set(zip(E, P))), "u_p": len(set(zip(U, P))),
               "e_u": len(set(zip(E, U))), "e_p_u": len(set(zip(E, P, U)))},
    "entropy": {"e": r4(entropy(E)), "p": r4(entropy(P)),
                "u": r4(entropy(U)),
                "e_p": r4(entropy_joint(E, P)),
                "u_p": r4(entropy_joint(U, P)),
                "e_u": r4(entropy_joint(E, U)),
                "e_p_u": r4(entropy_joint(E, P, U))},
    "mi": {"e_p": r4(mutual_info(E, P)),
           "u_p": r4(mutual_info(U, P)),
           "e_u": r4(mutual_info(E, U))},
}
check("stem_joint_10", "天干三属性联合只有 10 个状态", stem_info["states"]["e_p_u"] == 10)
check("stem_pairwise", "e⊥p、u⊥p，但 e 与 u 不独立",
      stem_info["mi"]["e_p"] == 0 and stem_info["mi"]["u_p"] == 0
      and stem_info["mi"]["e_u"] > 1)

# 任两属性决定第三属性
two_of_three = {}
for a, b, c, va, vb, vc in (
        ("e", "p", "u", E, P, U),
        ("u", "p", "e", U, P, E),
        ("e", "u", "p", E, U, P)):
    two_of_three["%s+%s→%s" % (a, b, c)] = determines(list(zip(va, vb)), vc)
check("two_of_three", "天干任两属性决定第三属性", all(two_of_three.values()), str(two_of_three))

# ---------------------------------------------------------------- 地支层
branch_rows = []
for b in range(12):
    h = b % 4
    q = b % 6
    branch_rows.append({
        "b": b, "branch": BRANCHES[b],
        "B": BRANCH_E[b], "B_name": NAME[BRANCH_E[b]],
        "H": h, "H_name": SANHE_NAMES[h],
        "H_e": SANHE_E[h], "H_e_name": NAME[SANHE_E[h]],
        "Q": q, "Q_name": QI_NAMES[q], "Qe": QI_E[q], "Qe_name": NAME[QI_E[q]],
        "B_to_H": rel(BRANCH_E[b], SANHE_E[h]),
        "B_to_H_desc": rel_desc(BRANCH_E[b], SANHE_E[h]),
        "B_to_Q": rel(BRANCH_E[b], QI_E[q]),
        "B_to_Q_desc": rel_desc(BRANCH_E[b], QI_E[q]),
    })

branch_counts = {
    "B": dict(Counter(BRANCH_E[b] for b in range(12))),
    "H": dict(Counter(b % 4 for b in range(12))),
    "Q": dict(Counter(b % 6 for b in range(12))),
}
check("branch_partitions", "地支三分拆：本五行 2/2/4/2/2，三合 3×4，司天 2×6",
      sorted(branch_counts["B"].values()) == [2, 2, 2, 2, 4]
      and set(branch_counts["H"].values()) == {3}
      and set(branch_counts["Q"].values()) == {2},
      str(branch_counts))

# 三合局内部：生、旺、墓三支的本五行与局五行的关系
sanhe_detail = []
for h in range(4):
    rows = []
    for label, b in (("长生", SANHE_SHENG[h]), ("帝旺", SANHE_WANG[h]), ("墓", SANHE_MU[h])):
        assert b % 4 == h
        rows.append({
            "role": label, "branch": BRANCHES[b], "b": b,
            "B": BRANCH_E[b], "B_name": NAME[BRANCH_E[b]],
            "relation": rel(BRANCH_E[b], SANHE_E[h]),
        })
    sanhe_detail.append({
        "H": h, "name": SANHE_NAMES[h], "element": NAME[SANHE_E[h]],
        "branches": rows,
    })

# 《淮南子·天文训》五组三合（土局与火局同支）
HUAI_NAN_ZI = [
    {"element": "木", "branches": "亥卯未"},
    {"element": "火", "branches": "寅午戌"},
    {"element": "土", "branches": "寅午戌"},
    {"element": "金", "branches": "巳酉丑"},
    {"element": "水", "branches": "申子辰"},
]
huainan_distinct = len({g["branches"] for g in HUAI_NAN_ZI})
check("huainanzi_4cosets", "《淮南子》五组三合只有 4 个不同支组；土局复用火局",
      huainan_distinct == 4 and
      [g for g in HUAI_NAN_ZI if g["element"] == "土"][0]["branches"] ==
      [g for g in HUAI_NAN_ZI if g["element"] == "火"][0]["branches"],
      "12 支按每 4 位一组的 3 元陪集最多只能有 4 组；第 5 个陪集必与某组完全重合；"
      "若只要求 3 元组，则只能推出必与已有组相交。土火共局是原典选择")

# 六气→五行：君火/相火合并
qi_fire = [q for q in range(6) if QI_E[q] == CODE["火"]]
check("qi_fire_collision", "六气→五行仅在火处 2→1（君火、相火）",
      qi_fire == [0, 2], str(qi_fire))

# 地支 CRT：(b mod 4, b mod 6) 唯一重建 b
crt_pairs = {(b % 4, b % 6): b for b in range(12)}
check("branch_crt", "(三合, 司天) 唯一重建十二支",
      len(crt_pairs) == 12, "lcm(4,6)=12，且 4/6 同奇偶条件自动满足")

# ---------------------------------------------------------------- 纳音
nayin_rows = []
for k, (name, elem) in enumerate(NAYIN_NAMES):
    n0, n1 = 2 * k, 2 * k + 1
    assert NAYIN_E60[n0] == NAYIN_E60[n1] == elem
    nayin_rows.append({
        "k": k, "n0": n0, "n1": n1,
        "jiazi": [STEMS[n0 % 10] + BRANCHES[n0 % 12], STEMS[n1 % 10] + BRANCHES[n1 % 12]],
        "name": name, "element": elem,
        "fast": [nayin_fast(n0 % 10, n0 % 12), nayin_fast(n1 % 10, n1 % 12)],
    })
check("nayin_fast", "纳音速算法复现 30 名五行",
      all(r["fast"] == [r["element"], r["element"]] for r in nayin_rows))

# 30 名周期 30：n 与 n+30 同元素、不同名
period_rows = []
for n in range(30):
    same_e = NAYIN_E60[n] == NAYIN_E60[n + 30]
    diff_name = NAYIN_NAMES[n // 2][0] != NAYIN_NAMES[(n + 30) // 2][0]
    period_rows.append({"n": n, "a": STEMS[n % 10] + BRANCHES[n % 12],
                        "b": STEMS[(n + 30) % 10] + BRANCHES[(n + 30) % 12],
                        "same_element": same_e, "different_name": diff_name,
                        "element": NAYIN_E60[n],
                        "name_a": NAYIN_NAMES[n // 2][0],
                        "name_b": NAYIN_NAMES[(n + 30) // 2][0]})
check("nayin_period30", "纳音五行周期 30：支冲（n+30）同元素",
      all(r["same_element"] for r in period_rows))
check("nayin_name_opposite", "支冲两柱同五行但异名（30 对全异）",
      all(r["different_name"] for r in period_rows),
      "如甲子海中金 / 甲午沙中金")

# 纳音元素是否可由 (五运, 司天) 唯一决定
NE = [r["Ne"] for r in JIAZI]
UQ = list(zip(U, [r["Q"] for r in JIAZI]))
EQ = list(zip(E, [r["Q"] for r in JIAZI]))
QE = [QI_E[r["Q"]] for r in JIAZI]
nayin_det = {
    "u_q→ne": determines(UQ, NE),
    "e_q→ne": determines(EQ, NE),
    "u_qelem→ne": determines(list(zip(U, QE)), NE),
    "u→ne": determines(U, NE),
    "q→ne": determines([r["Q"] for r in JIAZI], NE),
    "h_q→ne": determines(list(zip([r["H"] for r in JIAZI], [r["Q"] for r in JIAZI])), NE),
}
check("nayin_by_uq", "纳音五行由五运+六类司天唯一决定", nayin_det["u_q→ne"])
check("nayin_not_by_u", "仅五运不能决定纳音五行", not nayin_det["u→ne"])
check("nayin_not_by_u_qelem", "纳音五行不能由五运+压缩为五行的司天唯一决定",
      not nayin_det["u_qelem→ne"],
      "君火/相火合并后，5 个 (u,Qe=火) 格出现纳音碰撞")

# 压缩口径的具体碰撞与条件熵
def _H(vals):
    c = Counter(vals)
    n = len(vals)
    return -sum((v / n) * math.log2(v / n) for v in c.values())


def _cond_entropy(groups):
    n = sum(sum(c.values()) for c in groups.values())
    return sum(sum(c.values()) / n * _H(list(c.elements())) for c in groups.values())


g_full = defaultdict(Counter)
g_comp = defaultdict(Counter)
for r in JIAZI:
    g_full[(r["u"], r["Q"])][r["Ne"]] += 1
    g_comp[(r["u"], r["Qe"])][r["Ne"]] += 1
compress_collisions = []
for key, c in sorted(g_comp.items()):
    if len(c) > 1:
        examples = [(r["jiazi"], r["Q_name"], r["Ne_name"])
                    for r in JIAZI if (r["u"], r["Qe"]) == key]
        compress_collisions.append({"u": key[0], "qe": key[1],
                                    "values": sorted(c),
                                    "examples": examples})
nayin_compress = {
    "collision_count": len(compress_collisions),
    "collisions": compress_collisions,
    "H_ne_given_u_q": r4(_cond_entropy(g_full)),
    "H_ne_given_u_qelem": r4(_cond_entropy(g_comp)),
}
check("nayin_q_compress", "压缩司天口径的信息损失可量化",
      len(compress_collisions) == 5 and
      nayin_compress["H_ne_given_u_q"] == 0 and
      abs(nayin_compress["H_ne_given_u_qelem"] - 1 / 3) < 1e-3,
      "碰撞 5 格；H(Ne|u,Q)=0，H(Ne|u,Q五行)=0.3333 bit")

# (u,q)→纳音 的 5×6 表
uq_table = {}
for u in range(5):
    for q in range(6):
        vals = [r["Ne"] for r in JIAZI if r["u"] == u and r["Q"] == q]
        assert len(set(vals)) == 1, (u, q, vals)
        uq_table["%d-%d" % (u, q)] = NAME[vals[0]]

# 纳音元素是否 Z60 的 5Z60 陪集
nayin_coset = {}
for e in range(5):
    ns = [n for n in range(60) if CODE[NAYIN_E60[n]] == e]
    mods = sorted({n % 5 for n in ns})
    nayin_coset[NAME[e]] = {"count": len(ns), "n_mod5": mods,
                            "is_coset": len(mods) == 1}
check("nayin_not_coset", "纳音五行不是 Z60 的 5Z60 陪集",
      not any(v["is_coset"] for v in nayin_coset.values()),
      "五运是陪集；纳音不是")

# 纳音元素对 (e,q)/(u,q) 的仿射拟合（穷举 mod 5）
def affine_fit(x1, x2, y):
    best = (0, None)
    for a in range(5):
        for b in range(5):
            for c in range(5):
                hit = sum(1 for i in range(len(y)) if (a * x1[i] + b * x2[i] + c) % 5 == y[i])
                if hit > best[0]:
                    best = (hit, (a, b, c))
    return best

fit_eq = affine_fit(E, [r["Q"] for r in JIAZI], NE)
fit_uq = affine_fit(U, [r["Q"] for r in JIAZI], NE)
# 对最终 H 置换做仿射检验：ne = A*((e+c) mod5)+C
r_vals = [(STEM_E[r["s"]] + ((r["b"] % 6) // 2)) % 5 for r in JIAZI]
fit_perm = (0, None)
for a in range(5):
    for c in range(5):
        hit = sum(1 for i in range(60) if (a * r_vals[i] + c) % 5 == NE[i])
        if hit > fit_perm[0]:
            fit_perm = (hit, (a, c))
check("nayin_not_affine", "纳音五行不能由 (本五行, 司天) 的 mod 5 仿射式精确表示",
      fit_eq[0] < 60 and fit_uq[0] < 60,
      "最佳仿射拟合 %d/60、%d/60；需非线性五行标签置换" % (fit_eq[0], fit_uq[0]))

# ---------------------------------------------------------------- 联合与信息
ATTRS = {
    "p": P, "e": E, "u": U, "B": [r["B"] for r in JIAZI],
    "H": [r["H"] for r in JIAZI], "Q": [r["Q"] for r in JIAZI],
    "Ne": NE, "Nn": [r["Nn"] for r in JIAZI],
}
ATTR_LABEL = {
    "p": "阴阳", "e": "天干本五行", "u": "五运", "B": "地支本五行",
    "H": "三合局", "Q": "六气司天", "Ne": "纳音五行", "Nn": "纳音名",
}
attr_table = {}
for k, vals in ATTRS.items():
    c = Counter(vals)
    attr_table[k] = {
        "label": ATTR_LABEL[k], "states": len(c), "entropy": r4(entropy(vals)),
        "max_preimage": max(c.values()), "collision_states": len(vals) - len(c),
        "distribution": {str(x): v for x, v in sorted(c.items())},
    }

mi_matrix = {}
for a, b in itertools.combinations(ATTRS, 2):
    mi_matrix["%s-%s" % (a, b)] = r4(mutual_info(ATTRS[a], ATTRS[b]))

full_tuple = list(zip(*[ATTRS[k] for k in ATTRS]))
check("full_tuple_injective", "八属性联合元组在 60 甲子上无碰撞",
      len(set(full_tuple)) == 60)

# 穷举最小完备属性集
keys = list(ATTRS)
minimal_sets = []
for r in range(1, len(keys) + 1):
    for combo in itertools.combinations(keys, r):
        if any(set(m).issubset(combo) for m in minimal_sets):
            continue
        vals = list(zip(*[ATTRS[k] for k in combo]))
        if len(set(vals)) == 60:
            minimal_sets.append(combo)
minimal_by_size = {}
for m in minimal_sets:
    minimal_by_size.setdefault(len(m), []).append(list(m))
check("minimal_complete", "存在二元最小完备集，且无单元完备集",
      min(minimal_by_size) == 2 and 1 not in minimal_by_size,
      "最小完备集共 %d 个；按大小 %s" % (len(minimal_sets), {k: len(v) for k, v in minimal_by_size.items()}))

# 元素级（不含纳音名）最小完备集
elem_keys = ["p", "e", "u", "B", "H", "Q", "Ne"]
elem_minimal = []
for r in range(1, len(elem_keys) + 1):
    for combo in itertools.combinations(elem_keys, r):
        if any(set(m).issubset(combo) for m in elem_minimal):
            continue
        vals = list(zip(*[ATTRS[k] for k in combo]))
        if len(set(vals)) == 60:
            elem_minimal.append(combo)
elem_by_size = {}
for m in elem_minimal:
    elem_by_size.setdefault(len(m), []).append(list(m))
check("element_minimal_3", "仅用五行级属性时最小完备集为三元",
      min(elem_by_size) == 3,
      "共 %d 个；大小分布 %s" % (len(elem_minimal), {k: len(v) for k, v in elem_by_size.items()}))

# 逐属性决定关系
det_matrix = {}
for a in keys:
    det_matrix[a] = [b for b in keys if a != b and determines(ATTRS[a], ATTRS[b])]

# 六种五行配属在同一甲子上的分布（统一用五行编码，而非局/气序号）
HE = [SANHE_E[r["H"]] for r in JIAZI]
QE = [QI_E[r["Q"]] for r in JIAZI]
SYS_VALS = {"e": E, "u": U, "B": [r["B"] for r in JIAZI],
            "He": HE, "Qe": QE, "Ne": NE}
SYS = ["e", "u", "B", "He", "Qe", "Ne"]
SYS_LABEL = {"e": "天干本五行", "u": "五运", "B": "地支本五行",
             "He": "三合局", "Qe": "司天五行", "Ne": "纳音五行"}
distinct_counts = Counter(len({SYS_VALS[k][i] for k in SYS}) for i in range(60))
all_five = []
conflict_rank = []
for i in range(60):
    vals = [SYS_VALS[k][i] for k in SYS]
    distinct = len(set(vals))
    pairs = []
    for a, b in itertools.combinations(range(len(SYS)), 2):
        d = (vals[b] - vals[a]) % 5
        if d in (2, 3):
            pairs.append((SYS[a], SYS[b]))
    if distinct == 5:
        all_five.append(JIAZI[i]["jiazi"])
    conflict_rank.append({"jiazi": JIAZI[i]["jiazi"], "n": i,
                          "distinct": distinct, "conflicts": len(pairs),
                          "conflict_pairs": pairs,
                          "elements": {SYS_LABEL[k]: NAME[SYS_VALS[k][i]] for k in SYS}})
conflict_rank.sort(key=lambda x: (-x["conflicts"], -x["distinct"], x["n"]))
check("all_five_present", "部分甲子同时具备五种五行配属",
      len(all_five) > 0, "%d 例，如 %s" % (len(all_five), "、".join(all_five[:6])))

# 六系统两两关系分布
pair_relations = {}
for a, b in itertools.combinations(SYS, 2):
    c = Counter(rel(SYS_VALS[a][i], SYS_VALS[b][i]) for i in range(60))
    pair_relations["%s-%s" % (a, b)] = {
        "label": "%s / %s" % (SYS_LABEL[a], SYS_LABEL[b]),
        "counts": {k: c.get(k, 0) for k in ("同", "生", "克", "被生", "被克")},
    }

# ---------------------------------------------------------------- 交叉核验 repo 五运六气表
repo_path = os.path.join(ROOT, "codex-research", "象数与运气状态复核.json")
with open(repo_path, encoding="utf-8") as f:
    repo = json.load(f)
yrows = repo["yunqi"]["rows"]
assert len(yrows) == 60
yunqi_ok = 0
for i, r in enumerate(yrows):
    assert r["index_from_jiazi"] == i
    assert r["year"] == JIAZI[i]["jiazi"], (r["year"], JIAZI[i]["jiazi"])
    assert r["annual_movement"] == NAME[U[i]]
    assert r["upper_qi"] == QI_NAMES[JIAZI[i]["Q"]]
    assert r["lower_qi"] == QI_NAMES[(JIAZI[i]["Q"] + 3) % 6]
    assert r["excess_or_deficiency"] == ("太過" if P[i] == 0 else "不及")
    yunqi_ok += 1
check("repo_yunqi", "repo 五运六气表与独立计算 60/60 一致",
      yunqi_ok == 60, "中运、司天、在泉、太少全部一致")

# ---------------------------------------------------------------- 汇总
sum_individual = sum(attr_table[k]["entropy"] for k in keys)
joint_all = r4(entropy(full_tuple))
summary = {
    "states": {"stem": 10, "branch": 12, "jiazi": 60,
               "stem_joint": 10, "branch_joint": 12, "full_joint": 60},
    "entropy_bits": {
        "stem_joint": r4(entropy_joint(E, P, U)),
        "branch_joint": r4(entropy_joint([r["B"] for r in JIAZI],
                                         [r["H"] for r in JIAZI],
                                         [r["Q"] for r in JIAZI])),
        "full_joint": joint_all,
        "sum_individual": r4(sum_individual),
        "redundancy": r4(sum_individual - joint_all),
    },
    "min_complete_size": {"with_nayin_name": min(minimal_by_size),
                          "element_only": min(elem_by_size)},
    "distinct_element_counts": {str(k): v for k, v in sorted(distinct_counts.items())},
    "all_five_examples": all_five,
    "nayin_mi": {"with_u": mi_matrix["u-Ne"], "with_Q": mi_matrix["Q-Ne"],
                 "with_e": mi_matrix["e-Ne"]},
    "max_conflict": conflict_rank[0],
}

THEOREMS = [
    {"id": "T1", "tag": "形",
     "statement": "对十天干，u=(2e+p+2) mod 5=(s+2) mod 5；固定 p 时 e→u 是 Z5 上的双射。",
     "proof": "u 是 e 的仿射函数，斜率 2 在 Z5 中可逆（2×3=1）；固定 p 只改变平移。"},
    {"id": "T2", "tag": "形",
     "statement": "e⊥p、u⊥p（互信息 0），但 e 与 u 不独立（I=1.3219 bit）；联合只有 10 个状态；任取两属性可决定第三属性。不是标准拉丁方，也不是三变量两两独立。",
     "proof": "Z10≅Z2×Z5 使 e 与 p 独立；u 在每个 p 层是 e 的双射，故 u⊥p；e 与 u 由斜率 2 相关。联合约束 u=2e+p+2 使 50 个三元组中仅 10 个可行。"},
    {"id": "T3", "tag": "形",
     "statement": "三合（b mod 4）与司天（b mod 6）唯一重建十二支；二者各自都决定天干阴阳。",
     "proof": "lcm(4,6)=12 且同奇偶条件自动满足；b 的奇偶等于 s 的奇偶（60 子群约束）。"},
    {"id": "T4", "tag": "形+文",
     "statement": "纳音五行由（五运, 司天）唯一决定；它不是 Z60 的 5Z60 陪集；边际上与司天独立、与五运近似独立（I=0.070 bit）。",
     "proof": "60 柱枚举：每个 (u,q) 格的 2 柱同纳音元素；每元素 12 柱的 n mod 5 取遍 0–4，故非陪集；仿射拟合最佳仅 24/60。"},
    {"id": "T5", "tag": "形",
     "statement": "元素级属性最小完备集为三元；计入纳音名后存在二元完备集（p,Nn）、（u,Nn）、（H,Nn）、（Q,Nn）。",
     "proof": "对 8 属性 2^8 个子集在 60 柱上穷举单射性；二元集仅上述四个，三元集八个且均含三合 H。"},
    {"id": "T6", "tag": "形+文",
     "statement": "12 支按每 4 位一组的 3 元陪集至多 4 组；不存在与四局都不相交的第五个三合局。若限定为 mod4 陪集，第五个必与某组完全重合；土与火共局是原典选择。",
     "proof": "四个陪集已覆盖全部 12 支；若只要求 3 元组，只能推出第五组必与已有组相交，不能推出与哪组完全重合。《淮南子》选择土局与火局同支（寅午戌），《协纪》选择土寄四季。"},
    {"id": "T7", "tag": "形+文",
     "statement": "三合局五行取旺支本五行；四局中只有金局的长生支（巳火）克局五行。",
     "proof": "水局申金生水、火局寅木生火、木局亥水生木；金局巳火克金。与《淮南子》生壮死表一致。"},
    {"id": "T8", "tag": "形+文",
     "statement": "五运公式 u=s+2 mod 5 可分解为“五虎遁正月干 t=2s+2 mod 10”再“正月干五行生中运” u=e(t)+1；+2 不是任意常数。",
     "proof": "五虎遁给出 t=2s+2 (mod 10)；e(t)=floor(t/2)=s+1 (mod 5)；生一步 +1，故 u=s+2 (mod 5)。",
     "source": "《类经图翼·卷二·运气下》张介宾：甲己之岁正月首建丙寅，丙者火之阳，火生土，故甲己为土运。"},
    {"id": "T9", "tag": "形+文",
     "statement": "五运表与十干五合化气表逐项相同；五合对（甲己、乙庚、丙辛、丁壬、戊癸）恰是五运映射 u 的五条纤维。",
     "proof": "u=s+2 mod 5，s 与 s+5 同余 mod 5，故每对同 u；表值逐项相等。",
     "source": "《三命通会·卷二·论十干化气第三十二》：甲己化土、乙庚化金、丙辛化水、丁壬化木、戊癸化火；又云“甲己丙作首，丙属火，火生土，故化土”。"},
]

# ---------------------------------------------------------------- 原典资料清单
SOURCES = [
    {"id": "SW-TYJ", "text": "《素问·天元纪大论第六十六》",
     "section": "天元纪大论第六十六",
     "quote": "甲己之岁，土运统之；乙庚之岁，金运统之；丙辛之岁，水运统之；丁壬之岁，木运统之；戊癸之岁，火运统之。",
     "quote2": "子午之岁，上见少阴；丑未之岁，上见太阴；寅申之岁，上见少阳；卯酉之岁，上见阳明；辰戌之岁，上见太阳；巳亥之岁，上见厥阴。",
     "url": "https://m.gushiwen.cn/guwen/bookv_125add07829b.aspx",
     "retrieved": "2026-12-03",
     "text_status": "节录；维基文库同名页为空，改用公开古文页并保留 URL",
     "notes": "五运与司天两项均出此篇；另见《类经图翼》引文作旁证。"},
    {"id": "LJTY-WUHUDUN", "text": "《类经图翼·卷二·运气下》张介宾",
     "section": "运气下·五运图解",
     "quote": "甲己之岁正月首建丙寅，丙者火之阳，火生土，故甲己为土运。乙庚之岁正月首建戊寅，戊者土之阳，土生金，故乙庚为金运。丙辛之岁正月首建庚寅，庚者金之阳，金生水，故丙辛为水运；丁壬之岁正月首建壬寅，壬者水之阳，水生木，故丁壬为木运；戊癸之岁正月首建甲寅，甲者木之阳，木生火，故戊癸为火运。",
     "url": "https://www.shidianguji.com/zh/book/SK1497/chapter/1lasqw0u4l3cj",
     "retrieved": "2026-12-03",
     "text_status": "节录自识典古籍整理本；标点经网页转录",
     "notes": "用于证明五运表可由五虎遁+五行生推出；非数学必然，属传统推导链。"},
    {"id": "SMTH-HUAQI", "text": "《三命通会·卷二·论十干化气第三十二》",
     "section": "卷二·论十干化气第三十二",
     "quote": "甲己化土……乙庚化金……丙辛化水……丁壬化木……戊癸化火。……甲己之岁，戊德统龙以土，司化钧天土气；乙庚之岁，庚德统龙以金，司化颢天金气。……甲己丙作首，丙属火，火生土，故化土。余例推。",
     "url": "https://m.gushiwen.cn/guwen/bookv_4e39a6cab06f.aspx",
     "retrieved": "2026-12-03",
     "text_status": "节录；省略号表示省略的术文",
     "notes": "同一张表既用于岁运（五运），也用于日干化气；表同而适用条件不同（化气另需月令旺气、无妒合）。"},
    {"id": "SMTH-NAYIN", "text": "《三命通会·卷一·论纳音取象第六》",
     "section": "卷一·论纳音取象第六",
     "quote": "甲子乙丑海中金……五行取象，皆以对待而分阴阳。",
     "url": "https://m.gushiwen.cn/guwen/bookv_b14a041fb504.aspx",
     "retrieved": "2026-12-03",
     "text_status": "节录；全文含三十名取象，版本异文如井泉水/泉中水、金泊金/金箔金",
     "notes": "三十名两两对待（甲子乙丑对甲午乙未）与本文“支冲同五行异名”相符。"},
    {"id": "HNZ-TW", "text": "《淮南子·天文训》",
     "section": "天文训第三",
     "quote": "木生于亥，壮于卯，死于未，三辰皆木也。火生于寅，壮于午，死于戌，三辰皆火也。土生于午，壮于戌，死于寅，三辰皆土也。金生于巳，壮于酉，死于丑，三辰皆金也。水生于申，壮于子，死于辰，三辰皆水也。",
     "url": "https://m.gushiwen.cn/guwen/bookv_3b87d5b20985.aspx",
     "retrieved": "2026-12-03",
     "text_status": "节录",
     "notes": "土局与火局同支（寅午戌），是本轮“第五土局不可独立”的原典反例。"},
    {"id": "XJBF-WX", "text": "《钦定协纪辨方书·五行》",
     "section": "五行",
     "quote": "申子辰合水局，亥卯未合木局，寅午戌合火局，巳酉丑合金局。三合者，取生旺墓三者以合局也。",
     "url": "https://www.shidianguji.com/book/SK1619/chapter/1l9llosnxbyg2",
     "retrieved": "2026-12-03",
     "text_status": "节录自识典古籍整理本",
     "notes": "四局标准说；与《淮南子》五组说并存，差异见报告第五节。"},
]
for _s in SOURCES:
    _s["quote_sha256"] = hashlib.sha256(_s["quote"].encode("utf-8")).hexdigest()
    if "quote2" in _s:
        _s["quote2_sha256"] = hashlib.sha256(_s["quote2"].encode("utf-8")).hexdigest()

# ---------------------------------------------------------------- 输出
payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "天干本五行/阴阳/五运；地支本五行/三合/六气司天；纳音五行与纳音名",
        "note": "数学派生与额外配属分开；不赋吉凶；不预设统一术数引擎。"
                "熵/互信息均以 60 甲子等概率分布计算，不是历史频率或统计估计。",
        "sources": SOURCES,
        "source_manifest": "research/sources/原典资料清单_20261203.json",
    },
    "checks": CHECKS,
    "summary": summary,
    "theorems": THEOREMS,
    "stem": {
        "rows": stem_rows,
        "fixed_p": fixed_p,
        "step_map": step_map,
        "relation_counts": dict(relation_counts),
        "same_stems": same_stems,
        "info": stem_info,
        "two_of_three": two_of_three,
        "wuhudun": wuhudun_rows,
        "wuhe": wuhe_rows,
    },
    "branch": {
        "rows": branch_rows,
        "counts": branch_counts,
        "sanhe": sanhe_detail,
        "huainanzi": HUAI_NAN_ZI,
        "qi_fire": qi_fire,
    },
    "nayin": {
        "rows": nayin_rows,
        "period": period_rows,
        "determined": nayin_det,
        "uq_table": uq_table,
        "coset": nayin_coset,
        "compress": nayin_compress,
        "affine_fit": {
            "eq_best_hits": fit_eq[0], "eq_best_coeff": fit_eq[1],
            "uq_best_hits": fit_uq[0], "uq_best_coeff": fit_uq[1],
            "perm_best_hits": fit_perm[0], "perm_best_coeff": fit_perm[1],
        },
    },
    "conversion": {
        "model": "按已知属性过滤 60 柱表；返回唯一/歧义/无匹配；不做预测。",
        "examples": conversion_rows,
    },
    "joint": {
        "attrs": attr_table,
        "mi": mi_matrix,
        "determines": det_matrix,
        "minimal_complete": minimal_by_size,
        "element_minimal_complete": elem_by_size,
        "distinct_element_counts": {str(k): v for k, v in sorted(distinct_counts.items())},
        "all_five": all_five,
        "conflict_rank": conflict_rank,
        "pair_relations": pair_relations,
    },
    "jiazi": JIAZI,
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)

SRC_OUT = os.path.join(ROOT, "research", "sources", "原典资料清单_20261203.json")
os.makedirs(os.path.dirname(SRC_OUT), exist_ok=True)
with open(SRC_OUT, "w", encoding="utf-8") as f:
    json.dump({
        "meta": {
            "date": "2026-12-03",
            "purpose": "跨体系映射所用原典的版本、章节、出处与节录校验记录",
            "note": "只收录本轮直接引用的公开来源；全文与刻本核对应另立文件。",
        },
        "sources": SOURCES,
    }, f, ensure_ascii=False, indent=1)

print("checks %d/%d" % (sum(1 for c in CHECKS if c["pass"]), len(CHECKS)))
print("stem relation", dict(relation_counts))
print("branch counts", branch_counts)
print("nayin determined", nayin_det)
print("nayin affine", fit_eq, fit_uq, fit_perm)
print("attr states", {k: v["states"] for k, v in attr_table.items()})
print("minimal complete", {k: len(v) for k, v in minimal_by_size.items()})
for k, v in minimal_by_size.items():
    print("  size", k, v)
print("element minimal", {k: len(v) for k, v in elem_by_size.items()})
for k, v in elem_by_size.items():
    print("  size", k, v)
print("distinct counts", dict(distinct_counts))
print("all five", len(all_five), all_five[:10])
print("summary", json.dumps(summary, ensure_ascii=False))
print("top conflict", conflict_rank[:5])
print("wrote", OUT)
