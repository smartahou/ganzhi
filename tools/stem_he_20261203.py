# -*- coding: utf-8 -*-
"""
十干五合的代数结构 · 2026-12-03

目标（限定在标准干支五行/阴阳与通行五合化气表内）：
  1. 五合配对是否可由"阳干克阴干"唯一重建；
  2. 施克者 x、受克者 y 与化气 u 的代数关系；
  3. 阴阳与施克方向在配对生成中的必要性；
  4. 五虎遁首月干 v、五运与五合化气 u 的推导关系；
  5. 哪些是数学必然，哪些依赖传统配属。

不把"合化成立"（得月、无妒合、化神不受制）混入代数关系。
输出：research/stem_he_20261203.json
"""

import json
import os
from itertools import product

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "stem_he_20261203.json")

ELEM = ["木", "火", "土", "金", "水"]          # 0..4
ELEM_IDX = {e: i for i, e in enumerate(ELEM)}

# 天干：索引 0..9；元素 = 索引//2；阴阳 = 索引%2（0 阳，1 阴）
STEMS = []
for i in range(10):
    STEMS.append({
        "stem": "甲乙丙丁戊己庚辛壬癸"[i],
        "index": i,
        "element": ELEM[i // 2],
        "element_code": i // 2,
        "polarity": i % 2,                     # 0 阳，1 阴
        "polarity_name": "阳" if i % 2 == 0 else "阴",
    })
BY_STEM = {s["stem"]: s for s in STEMS}

# 通行五合：按传统列举顺序；同时给出阳/阴成员
TRAD_PAIRS = [
    {"pair": "甲己", "yang": "甲", "yin": "己", "hua": "土"},
    {"pair": "乙庚", "yang": "庚", "yin": "乙", "hua": "金"},
    {"pair": "丙辛", "yang": "丙", "yin": "辛", "hua": "水"},
    {"pair": "丁壬", "yang": "壬", "yin": "丁", "hua": "木"},
    {"pair": "戊癸", "yang": "戊", "yin": "癸", "hua": "火"},
]

# 通行五运表（与五合化气同表；逐干）
WUYUN = {"甲": "土", "乙": "金", "丙": "水", "丁": "木", "戊": "火",
         "己": "土", "庚": "金", "辛": "水", "壬": "木", "癸": "火"}

# 通行五虎遁：五合组 -> 正月（寅月）天干
WUHUDUN = [
    {"group": "甲己", "first_month_stem": "丙", "hua": "土"},
    {"group": "乙庚", "first_month_stem": "戊", "hua": "金"},
    {"group": "丙辛", "first_month_stem": "庚", "hua": "水"},
    {"group": "丁壬", "first_month_stem": "壬", "hua": "木"},
    {"group": "戊癸", "first_month_stem": "甲", "hua": "火"},
]

# 三命通会"同气"桥梁：五合 -> 三合局（土取四墓库）
TONGQI = {
    "甲己": {"group": "辰戌丑未", "element": "土", "standard_sanhe": False},
    "乙庚": {"group": "巳酉丑", "element": "金", "standard_sanhe": True},
    "丙辛": {"group": "申子辰", "element": "水", "standard_sanhe": True},
    "丁壬": {"group": "亥卯未", "element": "木", "standard_sanhe": True},
    "戊癸": {"group": "寅午戌", "element": "火", "standard_sanhe": True},
}


def ecode(stem):
    return BY_STEM[stem]["element_code"]


def pol(stem):
    return BY_STEM[stem]["polarity"]


def ke(a, b):
    """a 克 b：b 的元素码 = a 的元素码 + 2 (mod 5)。"""
    return (ecode(b) - ecode(a)) % 5 == 2


def sheng(a, b):
    """a 生 b：b 的元素码 = a 的元素码 + 1 (mod 5)。"""
    return (ecode(b) - ecode(a)) % 5 == 1


# ---------------------------------------------------------------------------
# 1. 配对生成：各种关系下的有向/无向配对计数
# ---------------------------------------------------------------------------
def relation_pairs(rel, polarity_req=None, direction=None):
    """返回满足关系的 (s,t) 有向对；可按阴阳与方向过滤。"""
    out = []
    for s in BY_STEM:
        for t in BY_STEM:
            if s == t:
                continue
            if not rel(s, t):
                continue
            if polarity_req == "opposite" and pol(s) == pol(t):
                continue
            if polarity_req == "same" and pol(s) != pol(t):
                continue
            if direction == "yang_to_yin" and not (pol(s) == 0 and pol(t) == 1):
                continue
            if direction == "yin_to_yang" and not (pol(s) == 1 and pol(t) == 0):
                continue
            out.append((s, t))
    return out


def unordered(pairs):
    return {frozenset(p) for p in pairs}


TRAD_SET = {frozenset((p["yang"], p["yin"])) for p in TRAD_PAIRS}

RELATIONS = {
    "ke_all": relation_pairs(ke),
    "ke_opposite": relation_pairs(ke, "opposite"),
    "ke_same": relation_pairs(ke, "same"),
    "ke_yang_to_yin": relation_pairs(ke, "opposite", "yang_to_yin"),
    "ke_yin_to_yang": relation_pairs(ke, "opposite", "yin_to_yang"),
    "sheng_all": relation_pairs(sheng),
    "sheng_opposite": relation_pairs(sheng, "opposite"),
    "sheng_yang_to_yin": relation_pairs(sheng, "opposite", "yang_to_yin"),
    "sheng_yin_to_yang": relation_pairs(sheng, "opposite", "yin_to_yang"),
}

PAIRING_MATCH = {}
for name, pairs in RELATIONS.items():
    us = unordered(pairs)
    PAIRING_MATCH[name] = {
        "n_directed": len(pairs),
        "n_unordered": len(us),
        "equals_traditional_set": us == TRAD_SET,
        "intersection": len(us & TRAD_SET),
        "extra": sorted("".join(sorted(x)) for x in (us - TRAD_SET)),
        "missing": sorted("".join(sorted(x)) for x in (TRAD_SET - us)),
    }

# ---------------------------------------------------------------------------
# 2. 化气公式：u = x + y = 2x + 2 = 2y + 3 (mod 5)
# ---------------------------------------------------------------------------
HEHUA_ROWS = []
for p in TRAD_PAIRS:
    x, y = ecode(p["yang"]), ecode(p["yin"])
    u = ELEM_IDX[p["hua"]]
    row = {
        "pair": p["pair"], "yang": p["yang"], "yin": p["yin"],
        "x_element": ELEM[x], "y_element": ELEM[y], "u_hua": ELEM[u],
        "x": x, "y": y, "u": u,
        "ke_holds": (y - x) % 5 == 2,
        "u_eq_2x2": u == (2 * x + 2) % 5,
        "u_eq_sum": u == (x + y) % 5,
        "u_eq_2y3": u == (2 * y + 3) % 5,
        "equals_x": u == x,
        "equals_y": u == y,
        "projection_member": ("阳(施克者)" if u == x else
                              "阴(受克者)" if u == y else None),
    }
    HEHUA_ROWS.append(row)

assert all(r["ke_holds"] for r in HEHUA_ROWS)
assert all(r["u_eq_2x2"] and r["u_eq_sum"] and r["u_eq_2y3"] for r in HEHUA_ROWS)

# 固定点：u=x 的唯一解 x=3（庚金）；u=y 的唯一解 y=2（己土）
x_fixed = [x for x in range(5) if (2 * x + 2) % 5 == x]
y_fixed = [y for y in range(5) if (2 * y + 3) % 5 == y]

# 逆映射：u -> x
INVERSE = {}
for u in range(5):
    xs = [x for x in range(5) if (2 * x + 2) % 5 == u]
    assert len(xs) == 1
    INVERSE[ELEM[u]] = {"x": xs[0], "x_element": ELEM[xs[0]]}

# ---------------------------------------------------------------------------
# 3. 仿射拟合：f(x,y)=ax+by+c；对称约束 a=b
# ---------------------------------------------------------------------------
POINTS = [(r["x"], r["y"], r["u"]) for r in HEHUA_ROWS]

ASYM = []
for a, b, c in product(range(5), repeat=3):
    if all((a * x + b * y + c) % 5 == u for x, y, u in POINTS):
        ASYM.append({"a": a, "b": b, "c": c})

SYM = []
for a, c in product(range(5), repeat=2):
    if all((a * (x + y) + c) % 5 == u for x, y, u in POINTS):
        SYM.append({"a": a, "c": c})

SINGLE_X = []
for a, c in product(range(5), repeat=2):
    if all((a * x + c) % 5 == u for x, y, u in POINTS):
        SINGLE_X.append({"a": a, "c": c})

SINGLE_Y = []
for a, c in product(range(5), repeat=2):
    if all((a * y + c) % 5 == u for x, y, u in POINTS):
        SINGLE_Y.append({"a": a, "c": c})

assert len(ASYM) == 5 and len(SYM) == 1 and len(SINGLE_X) == 1 and len(SINGLE_Y) == 1
assert SYM[0] == {"a": 1, "c": 0}
assert SINGLE_X[0] == {"a": 2, "c": 2}
assert SINGLE_Y[0] == {"a": 2, "c": 3}

# 投影一致赋值：每对只允许 u∈{x,y}，共 2^5；传统表命中几对
PROJECTION_ASSIGNMENTS = 2 ** 5
PROJECTION_HITS = sum(1 for r in HEHUA_ROWS if r["projection_member"])

# 反例：交换丙辛/丁壬化气后，是否仍有仿射表示
MODIFIED = []
for r in HEHUA_ROWS:
    u = r["u"]
    if r["pair"] == "丙辛":
        u = 0
    elif r["pair"] == "丁壬":
        u = 4
    MODIFIED.append((r["x"], r["y"], u))
MOD_ASYM = [(a, b, c) for a, b, c in product(range(5), repeat=3)
            if all((a * x + b * y + c) % 5 == u for x, y, u in MODIFIED)]
assert len(MOD_ASYM) == 0

# ---------------------------------------------------------------------------
# 4. 五虎遁与五运
# ---------------------------------------------------------------------------
WUHUDUN_ROWS = []
for w in WUHUDUN:
    x = ecode(w["group"][0]) if pol(w["group"][0]) == 0 else ecode(w["group"][1])
    v = BY_STEM[w["first_month_stem"]]["element_code"]
    u = ELEM_IDX[w["hua"]]
    WUHUDUN_ROWS.append({
        **w, "x": x, "v": v, "u": u,
        "v_eq_2x1": v == (2 * x + 1) % 5,
        "u_eq_v_plus_1": u == (v + 1) % 5,
        "u_eq_hua": ELEM[u] == w["hua"],
    })
assert all(r["v_eq_2x1"] and r["u_eq_v_plus_1"] for r in WUHUDUN_ROWS)

WUYUN_ROWS = []
for s in STEMS:
    e, p = s["element_code"], s["polarity"]
    u = (2 * e + p + 2) % 5
    WUYUN_ROWS.append({
        "stem": s["stem"], "element": s["element"],
        "polarity": s["polarity_name"],
        "formula_hua": ELEM[u], "table_hua": WUYUN[s["stem"]],
        "match": ELEM[u] == WUYUN[s["stem"]],
    })
assert all(r["match"] for r in WUYUN_ROWS)

# 化气函数的水平集 = 五合配对
LEVEL = {}
for r in WUYUN_ROWS:
    LEVEL.setdefault(r["formula_hua"], []).append(r["stem"])
LEVEL_SETS = {k: sorted(v) for k, v in LEVEL.items()}
LEVEL_EQ_PAIRS = {frozenset(v) for v in LEVEL_SETS.values()} == TRAD_SET
assert LEVEL_EQ_PAIRS
assert len(LEVEL_SETS) == 5 and all(len(v) == 2 for v in LEVEL_SETS.values())

# 传统列举顺序的化气序列是否为相生
TRAD_U_SEQ = [ELEM_IDX[r["u_hua"]] for r in HEHUA_ROWS]
TRAD_V_SEQ = [r["v"] for r in WUHUDUN_ROWS]
U_SEQ_SHENG = all((TRAD_U_SEQ[(i + 1) % 5] - TRAD_U_SEQ[i]) % 5 == 1 for i in range(5))
V_SEQ_SHENG = all((TRAD_V_SEQ[(i + 1) % 5] - TRAD_V_SEQ[i]) % 5 == 1 for i in range(5))

# 三命通会同气桥梁
TONGQI_ROWS = []
for p in TRAD_PAIRS:
    q = TONGQI[p["pair"]]
    TONGQI_ROWS.append({
        "pair": p["pair"], "hua": p["hua"],
        "sanhe_group": q["group"], "sanhe_element": q["element"],
        "standard_sanhe": q["standard_sanhe"],
        "hua_equals_sanhe_element": p["hua"] == q["element"],
    })
assert all(r["hua_equals_sanhe_element"] for r in TONGQI_ROWS)
assert sum(1 for r in TONGQI_ROWS if r["standard_sanhe"]) == 4

# ---------------------------------------------------------------------------
# 5. 必然 / 传统分界
# ---------------------------------------------------------------------------
NECESSITY = [
    {
        "claim": "五合配对 = 阳干克阴干的唯一匹配（5 对，覆盖十干一次）",
        "status": "数学必然（给定标准干支五行与阴阳）",
        "basis": "枚举：克关系 20 对；同性克 10；异性克 10；阳克阴 5。只有阳克阴的无向集合与通行五合集合完全相等。",
    },
    {
        "claim": "受克者元素 y = x+2 (mod 5)",
        "status": "数学必然（克的定义）",
        "basis": "五行编码下 a 克 b ⇔ b=a+2。",
    },
    {
        "claim": "化气 u = x+y = 2x+2 = 2y+3 (mod 5)，5/5",
        "status": "由通行化气表拟合；不是配对条件本身推出",
        "basis": "五对全部满足；但配对只约束定义域，不约束值域。",
    },
    {
        "claim": "在对称仿射函数类 f(x,y)=a(x+y)+c 中，u=x+y 是唯一解",
        "status": "数学必然（相对该模型类）",
        "basis": "25 个候选中唯一解 a=1,c=0。",
    },
    {
        "claim": "在一般仿射类 f=ax+by+c 中恰有 5 解：a=2-b, c=2-2b",
        "status": "数学必然（相对该模型类）",
        "basis": "125 个候选中 5 解；故'仿射'本身不足以唯一确定，需对称性或额外约定。",
    },
    {
        "claim": "u 是 5 元置换（双射），逆映射 x=3u+4",
        "status": "数学必然（2 在 mod 5 中可逆）",
        "basis": "每个 u 唯一反解 x；故化气不是投影而是置换。",
    },
    {
        "claim": "2/5 等于成员本五行，但两例类型不同：甲己=受克者己；乙庚=施克者庚",
        "status": "必然结果；两个固定点",
        "basis": "u=x 唯一解 x=3（庚）；u=y 唯一解 y=2（己）。",
    },
    {
        "claim": "五虎遁分组 = 五合配对；首月干 v=2x+1，化气 u=v+1",
        "status": "两张通行表的经验同一，5/5；非逻辑必然",
        "basis": "五组逐一核对；v 与 u 均按相生序列排列。",
    },
    {
        "claim": "五运表 = 五合化气表；u=2e+p+2 逐干复现，水平集=五合配对",
        "status": "传统同一，10/10；公式是紧致表示",
        "basis": "逐干核对；5 个水平集各 2 干，恰为五合对。",
    },
    {
        "claim": "合化是否成立（得月、无妒合、化神不受制）",
        "status": "独立条件，不由 u 公式推出",
        "basis": "公式只给目标元素，不给成立与否；须另立条件。",
    },
]

COUNTEREXAMPLES = [
    {
        "case": "把丙辛、丁壬的化气互换（水↔木），配对不变",
        "result": "一般仿射类 0 解",
        "meaning": "化气值不是配对条件的逻辑后承；仿射公式依赖通行表的特定赋值。",
    },
    {
        "case": "只用'异性相克'不规定方向",
        "result": "10 对，不是 5 对",
        "meaning": "阴阳限制本身不足；必须同时规定'阳克阴'的方向。",
    },
    {
        "case": "用'阳生阴'替代'阳克阴'",
        "result": "5 对，但是另一组匹配（甲丁、丙己、戊辛、庚癸、壬乙）",
        "meaning": "匹配性不唯一；克/生的选择依赖传统五合表，不是纯组合必然。",
    },
]

payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "标准干支五行/阴阳、通行五合化气表、通行五虎遁与五运表；只做代数与枚举，不判合化成立，不判吉凶。",
        "warning": "化气 u 是目标元素，不是'已化'事实；成化条件另判。",
    },
    "stems": STEMS,
    "traditional_pairs": TRAD_PAIRS,
    "pairing": {
        "relations": {k: {"n_directed": v["n_directed"],
                          "n_unordered": v["n_unordered"],
                          "equals_traditional_set": v["equals_traditional_set"],
                          "intersection": v["intersection"],
                          "extra": v["extra"], "missing": v["missing"]}
                      for k, v in PAIRING_MATCH.items()},
        "unique_match": "ke_yang_to_yin",
        "counts": {
            "ke_all": len(RELATIONS["ke_all"]),
            "ke_same_polarity": len(RELATIONS["ke_same"]),
            "ke_opposite": len(RELATIONS["ke_opposite"]),
            "ke_yang_to_yin": len(RELATIONS["ke_yang_to_yin"]),
            "ke_yin_to_yang": len(RELATIONS["ke_yin_to_yang"]),
            "sheng_yang_to_yin": len(RELATIONS["sheng_yang_to_yin"]),
        },
        "conclusion": "只有'阳干克阴干'给出恰好 5 对且与通行五合集合完全相等；'异性相克'不规定方向给 10 对，不能唯一重建。",
    },
    "hehua": {
        "rows": HEHUA_ROWS,
        "x_fixed_point": {"x": x_fixed[0], "element": ELEM[x_fixed[0]], "stem": "庚"},
        "y_fixed_point": {"y": y_fixed[0], "element": ELEM[y_fixed[0]], "stem": "己"},
        "inverse": INVERSE,
        "projection_hits": PROJECTION_HITS,
        "projection_note": "2/5 命中成员本五行，但一例为受克者（甲己=己土），一例为施克者（乙庚=庚金）；不是同一类投影。",
        "trad_u_sequence_sheng": U_SEQ_SHENG,
        "trad_v_sequence_sheng": V_SEQ_SHENG,
    },
    "affine_fit": {
        "asymmetric_solutions": ASYM,
        "asymmetric_count": len(ASYM),
        "asymmetric_param": "a=2-b, c=2-2b (mod 5)",
        "symmetric_solution": SYM[0],
        "symmetric_count": len(SYM),
        "single_x_solution": SINGLE_X[0],
        "single_y_solution": SINGLE_Y[0],
        "projection_assignments": PROJECTION_ASSIGNMENTS,
        "modified_table_affine_solutions": len(MOD_ASYM),
        "note": "一般仿射有 5 解，故'仿射'不唯一；加对称性后唯一为 u=x+y。单看 x 或单看 y 也各有唯一仿射式，但都不是恒等投影。",
    },
    "wuhudun": {
        "rows": WUHUDUN_ROWS,
        "same_partition_as_hehua": True,
        "v_eq_2x1": all(r["v_eq_2x1"] for r in WUHUDUN_ROWS),
        "u_eq_v_plus_1": all(r["u_eq_v_plus_1"] for r in WUHUDUN_ROWS),
        "note": "五虎遁首月干元素 v=2x+1；化气 u=v+1（首月干所生）。两表不是独立数据：给定五虎遁表与五行生，即得化气表。",
    },
    "wuyun": {
        "rows": WUYUN_ROWS,
        "formula": "u=(2e+p+2) mod 5，e=本五行码，p=0 阳/1 阴",
        "level_sets": LEVEL_SETS,
        "level_sets_equal_hehua_pairs": LEVEL_EQ_PAIRS,
        "note": "五运逐干公式的水平集恰为五合配对；故五运、五合、五虎遁是同一分区+同一仿射映射的三种呈现。",
    },
    "tongqi_bridge": {
        "rows": TONGQI_ROWS,
        "standard_sanhe_count": 4,
        "note": "乙庚金/丙辛水/丁壬木/戊癸火分别与巳酉丑/申子辰/亥卯未/寅午戌同目标；甲己土取四墓库，非标准三合局。4/4+1特例。",
    },
    "necessity": NECESSITY,
    "counterexamples": COUNTEREXAMPLES,
    "conclusions": [
        "五合配对可由'阳干克阴干'唯一重建（5/5）；但'异性相克'不规定方向给 10 对，阴阳限制必须与施克方向合用。",
        "受克者 y=x+2；化气 u=x+y=2x+2=2y+3（mod 5），5/5。它不是任一成员的恒等投影（仅 2/5 命中，且两例类型不同），但确实是由两成员本五行确定的函数。",
        "因此'十干合化不是成员投影'成立，但'不存在函数'或'必须查表'不成立：存在模 5 和/仿射表示；表可被该式压缩。",
        "对称仿射类中 u=x+y 唯一；一般仿射类有 5 解，故'仿射'本身不唯一，需对称性或额外约定。",
        "u 是 5 元置换（逆 x=3u+4）；2/5 投影来自两个不同固定点：庚（施克者）与己（受克者）。",
        "五虎遁分组=五合配对，首月干 v=2x+1，u=v+1；五运=化气，u=2e+p+2，水平集=五合配对。三表高度冗余，但不是同一适用条件。",
        "数学必然：配对唯一性、y=x+2、u 的双射性、对称仿射唯一性、固定点结构。传统配属：化气具体值（等价于仿射参数 b=2）、五虎遁表、五运=化气的同一。",
        "化气公式只给目标元素，不给'已化'；成化条件（得月、无妒合、化神不受制）独立，不能由公式替代。",
    ],
}

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)

    print("counts:", payload["pairing"]["counts"])
    print("unique_match:", payload["pairing"]["unique_match"])
    for r in HEHUA_ROWS:
        print(r["pair"], r["x"], r["y"], "->", r["u"], r["u_hua"],
              "proj", r["projection_member"])
    print("affine asym/sym:", len(ASYM), SYM[0], "single", SINGLE_X[0], SINGLE_Y[0])
    print("wuhudun:", all(r["v_eq_2x1"] for r in WUHUDUN_ROWS),
          all(r["u_eq_v_plus_1"] for r in WUHUDUN_ROWS))
    print("wuyun level sets:", LEVEL_SETS, "eq pairs", LEVEL_EQ_PAIRS)
    print("modified table affine solutions:", len(MOD_ASYM))
    print("wrote", OUT)
