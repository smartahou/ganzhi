# -*- coding: utf-8 -*-
"""
跨体系：锚点商、差异不变量与压缩层级 · 2026-12-03

把“同一规则为何在不同体系产生不同结果”化为可计算问题：
  1. 规则在同时平移 (anchor,event) 下的不变群 H；
  2. 轨道数 |G|^2/|H|（H 自由作用）；
  3. 规则实际输出类数、最大纤维；
  4. 多阶段管道（时间 -> 盘 -> 课/传 -> 空亡/格局）的压缩点。

只使用已实现的奇门/六壬/择日结果；不新造吉凶。
输出：research/difference_invariance_20261203.json
"""

import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "difference_invariance_20261203.json")

BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")
BIDX = {b: i for i, b in enumerate(BRANCHES)}
GROUP_WANG = {"申子辰": "子", "亥卯未": "卯", "寅午戌": "午", "巳酉丑": "酉"}
ANCHOR_GROUP = {}
for g, w in GROUP_WANG.items():
    for b in g:
        ANCHOR_GROUP[b] = g


def wang(a):
    b = BRANCHES[a] if isinstance(a, int) else a
    return BIDX[GROUP_WANG[ANCHOR_GROUP[b]]]


def invariance_shifts(f, n=12):
    return [s for s in range(n)
            if all(f((a + s) % n, (e + s) % n) == f(a, e)
                   for a in range(n) for e in range(n))]


def rule_row(name, f, n=12):
    shifts = invariance_shifts(f, n)
    outputs = {f(a, e) for a in range(n) for e in range(n)}
    orbit_count = n * n // len(shifts)
    return {
        "rule": name, "n": n,
        "invariance_shifts": shifts,
        "invariance_group_size": len(shifts),
        "orbit_count": orbit_count,
        "distinct_outputs": len(outputs),
    }


# ---------------------------------------------------------------------------
# 1. Z12 规则
# ---------------------------------------------------------------------------
RULES = [
    ("建除", lambda a, e: (e - a) % 12),
    ("月破", lambda a, e: (e - a) % 12 == 6),
    ("六壬天地盘", lambda a, e: (a - e) % 12),
]
for name, off in (("将星", 0), ("驿马", 2), ("华盖", 4),
                  ("劫煞", 5), ("灾煞", 6), ("桃花", 9)):
    RULES.append((name, (lambda off: lambda a, e:
                         (e - wang(a) - off) % 12 == 0)(off)))

Z12_ROWS = [rule_row(name, f) for name, f in RULES]

# 预期：建除/月破/六壬盘 H=Z12；六神煞 H=3Z12
assert all(x["invariance_group_size"] == 12 for x in Z12_ROWS[:3])
assert all(x["invariance_shifts"] == [0, 3, 6, 9] for x in Z12_ROWS[3:])
assert all(x["orbit_count"] == 36 for x in Z12_ROWS[3:])

# ---------------------------------------------------------------------------
# 2. 奇门管道压缩
# ---------------------------------------------------------------------------
qpat = json.load(open(os.path.join(ROOT, "research", "qimen_patterns_20261203.json"),
                      encoding="utf-8"))
qbase = json.load(open(os.path.join(ROOT, "research", "qimen_basis_20261203.json"),
                       encoding="utf-8"))


def value_of(r, name):
    v = r[name]
    if name in ("star_fuyin", "star_fanyin"):
        return "undefined" if r["star_k"] is None else v
    if isinstance(v, list):
        return tuple(sorted(str(x) for x in v))
    return v


QIMEN = {}
for name in ("door_fuyin", "door_fanyin", "menpo",
             "star_fuyin", "star_fanyin", "rumu", "jixing"):
    vals = [value_of(r, name) for r in qpat["rows"]]
    c = Counter(vals)
    QIMEN[name] = {
        "inputs": len(vals),
        "distinct_outputs": len(c),
        "max_fiber": max(c.values()),
    }

QIMEN["zhifu_zhishi"] = {
    "inputs": qbase["fu_shi"]["n_inputs"],
    "distinct_outputs": qbase["fu_shi"]["n_output_pairs"],
    "max_fiber": qbase["fu_shi"]["fiber_size"],
}

# ---------------------------------------------------------------------------
# 3. 六壬管道压缩
# ---------------------------------------------------------------------------
lren = json.load(open(os.path.join(ROOT, "research", "liuren_foundations_20261203.json"),
                      encoding="utf-8"))
lnine = json.load(open(os.path.join(ROOT, "research", "liuren_nine_20261203.json"),
                       encoding="utf-8"))
ROWS = lren["rows"]
COURSE_EXACT = {tuple(tuple(x) for x in r["course_exact"]) for r in ROWS}
COURSE_STRUCT = {tuple(tuple(x) for x in r["course_struct"]) for r in ROWS}
SANC_ALL = {tuple(r["sanc"]) for r in lren["rows"] if r["sanc"] is not None}
KONG = {tuple(r["kong"]) for r in ROWS}
LIUREN = {
    "states": len(ROWS),
    "distinct_plates": len({r["d"] for r in ROWS}),
    "distinct_course_exact": len(COURSE_EXACT),
    "distinct_course_struct": len(COURSE_STRUCT),
    "base_resolved": lren["resolved"]["n"],
    "base_distinct_sanc": lren["resolved"]["distinct_sanc"],
    "base_multi_kong": len(lren["collisions"]["sanc_diff_kong"]),
    "full_resolved": lnine["resolved"],
    "full_distinct_sanc": lnine["distinct_sanc"],
    "full_multi_kong": lnine["sanc_groups_with_multiple_kong"],
    "full_struct_diff_sanc": lnine["struct_course_diff_sanc"],
    "full_exact_diff_sanc": lnine["exact_course_diff_sanc"],
    "distinct_sanc_all": len(SANC_ALL),
    "distinct_kong": len(KONG),
    "max_sanc_fiber": lren["resolved"]["sanc_fiber_sizes"][0],
}

# 五运：60 日 -> u=(2e+p+2) mod 5；纳音：既有跨体系表的 30 名，每名 2 日
STEMS = list("甲乙丙丁戊己庚辛壬癸")
STEM_ELEM_IDX = [i // 2 for i in range(10)]
WUYUN_VALUES = [((2 * STEM_ELEM_IDX[i % 10] + (i % 10) % 2 + 2) % 5)
                for i in range(60)]
WUYUN_COUNT = Counter(WUYUN_VALUES)
WUYUN = {
    "inputs": 60, "distinct_outputs": len(WUYUN_COUNT),
    "max_fiber": max(WUYUN_COUNT.values()),
}
nayin = json.load(open(os.path.join(ROOT, "research", "cross_system_20261203.json"),
                       encoding="utf-8"))["nayin"]["rows"]
NAYIN = {
    "inputs": sum(len(x["jiazi"]) for x in nayin),
    "distinct_outputs": len(nayin),
    "max_fiber": max(len(x["jiazi"]) for x in nayin),
}

P_X5 = {
    "statement": "三合系神煞不是‘完全差异不变量’：其同时平移不变群是 3Z12（4 个平移），不是整个 Z12；轨道数 36，不是 12。故它只对‘三合组内’的平移不变，仍保留组级别的绝对信息。",
    "proof": "对将星/驿马/华盖/劫煞/灾煞/桃花逐一枚举 12×12：f(a+s,e+s)=f(a,e) 仅当 s∈{0,3,6,9}；144/4=36 轨道。",
    "meaning": "把‘相对规则’一律说成只依赖日支-年支差是错的；三合系神煞依赖的是三合组相对差，故比建除/月破多保留一层组信息。",
}

P_X6 = {
    "statement": "奇门转盘中，门伏吟/门反吟/门迫只依赖旬内时支偏移 i，对定局（遁/局）完全不变；星伏吟/星反吟/三奇入墓/六仪击刑则随定局改变。故只用门类格局的判断无法区分不同定局法，而星类/入墓/击刑可以。",
    "proof": "1080 个 (遁,局,旬,时干) 输入，固定 (旬,i) 比较 18 局：门类三格局在 60 个格中全部恒定；击刑/星伏吟/星反吟/入墓在 60 个格中全部随局改变。",
    "meaning": "‘同一时间不同定局法是否传播到最终判断’取决于判断所用的格局层；不能一概说传播或不传播。",
}

P_X7 = {
    "statement": "六壬三传是精确四课的函数（全级联 0 反例），但不是结构四课的函数（全级联 9 组反例；贼克/比用子层为 0）。空亡不是三传的函数：子层 52/56、全级联 96/141 个三传对应多个空亡。故同一三传不能直接给同一判断。",
    "proof": "720 状态枚举。子层：379可解→56三传，52/56多空亡，结构四课0反例；全级联：716可解→141三传，96/141多空亡，结构四课9组反例，精确四课0反例。最小例：甲子日 d=1 与甲戌日 d=1 同为辰巳午，空亡分别为戌亥/申酉。",
    "meaning": "判断的非确定性在空亡/天将层；同时，‘四课→三传’的函数性只对精确四课成立，不能把‘上神+生克’的结构四课当作充分输入。",
}

P_X8 = {
    "statement": "单残类‘相等或不相交’定理只在同一模数内成立；跨模数（Z12 日支类 vs Z60 四废干支）会出现 1/2 部分重叠。",
    "proof": "四废{庚申,辛酉}与某一月破日支类相交时只中一个干支日，交集 1；48 个季节-月建组合中 8 个为 partial。",
    "meaning": "规则压缩必须同时声明模数与锚点；不能把 Z12 的集合定理外推到 Z60 规则。",
}

payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "差异不变量/轨道数/管道压缩；使用已实现的奇门/六壬/择日结果；不判吉凶。",
        "note": "轨道数按不变群自由作用计算；输出类数是规则实际像的大小，两者不同。",
    },
    "z12_rules": Z12_ROWS,
    "qimen_pipeline": QIMEN,
    "liuren_pipeline": LIUREN,
    "wuyun": WUYUN,
    "nayin": NAYIN,
    "propositions": {"P_X5": P_X5, "P_X6": P_X6, "P_X7": P_X7, "P_X8": P_X8},
    "conclusions": [
        "建除/月破/六壬天地盘对同时平移全 Z12 不变，只依赖差；三合系六神煞只对 3Z12 不变，轨道数 36，仍保留三合组级别的绝对信息。",
        "奇门门类格局对定局完全不变（门迫只有 10 种 i 输出）；星类/入墓/击刑随定局改变。定局差异是否传播取决于判断层。",
        "六壬三传是精确四课的函数（全级联 0 反例），但不是结构四课的函数（全级联 9 组反例）；空亡不是三传的函数，子层 52/56、全级联 96/141 个三传对应多个空亡。判断的非确定性在空亡/天将层。",
        "择日四废在 Z60 层与月破/六神煞出现 1/2 部分重叠；单残类定理不能跨模数外推。",
        "跨体系共同点不是‘都依赖差异’，而是‘各自选择不同的商与绝对锚点’：Z12 差、3Z12 组差、局/旬/i 商、Z60 干支点。",
    ],
}

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=list)

    print("z12 rules:")
    for x in Z12_ROWS:
        print(" ", x)
    print("qimen:", QIMEN)
    print("liuren:", LIUREN)
    print("wrote", OUT)
