# -*- coding: utf-8 -*-
"""
择日神煞的集合结构 · 2026-12-03

只做集合/周期/依赖变量/重叠结构；不做吉凶分数，不做历史事件相关。
核心问题：
  1. 建除十二神与月破是否为同一时间集合；
  2. 将星/驿马/华盖/劫煞/灾煞/桃花是否都是三合旺支的平移；
  3. 不同名称何时对应相同日集；
  4. 单残类神煞的重叠是否只有"相等/不相交"两态；
  5. 周期与依赖变量；冲突裁决需要什么额外结构。

原典：依《钦定协纪辨方书》等通行规则；本轮未逐字核原刻，表待核。
输出：research/zeri_sets_20261203.json
"""

import json
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "zeri_sets_20261203.json")

BRANCHES = list("子丑寅卯辰巳午未申酉戌亥")
BIDX = {b: i for i, b in enumerate(BRANCHES)}

JIANCHU = ["建", "除", "满", "平", "定", "执", "破", "危", "成", "收", "开", "闭"]

# 三合局：组键 -> 旺支
GROUP_WANG = {"申子辰": "子", "亥卯未": "卯", "寅午戌": "午", "巳酉丑": "酉"}
ANCHOR_GROUP = {}
for g, w in GROUP_WANG.items():
    for b in g:
        ANCHOR_GROUP[b] = g


def wang(anchor):
    b = BRANCHES[anchor] if isinstance(anchor, int) else anchor
    return BIDX[GROUP_WANG[ANCHOR_GROUP[b]]]


# 通行神煞表（以三合组为键）
SHEN_SHA_TABLE = {
    "将星": {"申子辰": "子", "亥卯未": "卯", "寅午戌": "午", "巳酉丑": "酉"},
    "驿马": {"申子辰": "寅", "亥卯未": "巳", "寅午戌": "申", "巳酉丑": "亥"},
    "华盖": {"申子辰": "辰", "亥卯未": "未", "寅午戌": "戌", "巳酉丑": "丑"},
    "劫煞": {"申子辰": "巳", "亥卯未": "申", "寅午戌": "亥", "巳酉丑": "寅"},
    "灾煞": {"申子辰": "午", "亥卯未": "酉", "寅午戌": "子", "巳酉丑": "卯"},
    "桃花": {"申子辰": "酉", "亥卯未": "子", "寅午戌": "卯", "巳酉丑": "午"},
}
OFFSETS = {"将星": 0, "驿马": 2, "华盖": 4, "劫煞": 5, "灾煞": 6, "桃花": 9}

# 核验：每个神煞 = 旺支 + 固定偏移
SHEN_SHA_CHECK = []
for name, table in SHEN_SHA_TABLE.items():
    for g, val in table.items():
        expect = (BIDX[GROUP_WANG[g]] + OFFSETS[name]) % 12
        SHEN_SHA_CHECK.append({
            "name": name, "group": g, "table": val,
            "wang": GROUP_WANG[g], "offset": OFFSETS[name],
            "expect": BRANCHES[expect],
            "match": BIDX[val] == expect,
        })
assert all(x["match"] for x in SHEN_SHA_CHECK)

# ---------------------------------------------------------------------------
# 1. 建除与月破
# ---------------------------------------------------------------------------
def jianchu_index(month, day):
    return (day - month) % 12


def jianchu_name(month, day):
    return JIANCHU[jianchu_index(month, day)]


JIANCHU_ROWS = []
for m in range(12):
    row = {"month": BRANCHES[m], "assign": {}}
    for d in range(12):
        row["assign"][BRANCHES[d]] = jianchu_name(m, d)
    # 12 神各一次
    assert sorted(row["assign"].values()) == sorted(JIANCHU)
    JIANCHU_ROWS.append(row)

# 月破 = 建除之破 = 日支冲月建
PO_YUE = []
for m in range(12):
    po_set = {BRANCHES[d] for d in range(12) if jianchu_name(m, d) == "破"}
    chong_set = {BRANCHES[(m + 6) % 12]}
    assert po_set == chong_set
    PO_YUE.append({"month": BRANCHES[m], "po": sorted(po_set)[0],
                   "equals_chong": True})

assert all(x["equals_chong"] for x in PO_YUE)

# 岁破 = 日支冲年支
def sui_po(year):
    return BRANCHES[(year + 6) % 12]


# ---------------------------------------------------------------------------
# 2. 单残类日集：相等或不相交
# ---------------------------------------------------------------------------
def residue_set(anchor, offset):
    """日支集合：{d: d = wang(anchor)+offset (mod 12)}；单残类。"""
    return frozenset({BRANCHES[(wang(anchor) + offset) % 12]})


# 固定 (年,月) 的八类集合
def named_sets(year, month):
    return {
        "月破": frozenset({BRANCHES[(month + 6) % 12]}),
        "岁破": frozenset({sui_po(year)}),
        "将星(年)": residue_set(year, 0),
        "驿马(年)": residue_set(year, 2),
        "华盖(年)": residue_set(year, 4),
        "劫煞(年)": residue_set(year, 5),
        "灾煞(年)": residue_set(year, 6),
        "桃花(年)": residue_set(year, 9),
    }


# 任意两个单残类集合：相等或不相交（没有部分重叠）
SINGLETON_CHECK = []
for y in range(12):
    for m in range(12):
        sets = named_sets(y, m)
        names = list(sets)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b = sets[names[i]], sets[names[j]]
                inter = a & b
                assert inter == a or inter == b or len(inter) == 0
                SINGLETON_CHECK.append({
                    "year": BRANCHES[y], "month": BRANCHES[m],
                    "a": names[i], "b": names[j],
                    "relation": "equal" if a == b else ("disjoint" if not inter else "partial"),
                })
assert all(x["relation"] in ("equal", "disjoint") for x in SINGLETON_CHECK)

# 不同名称相等的情况统计
EQUALITY = defaultdict(list)
for y in range(12):
    for m in range(12):
        sets = named_sets(y, m)
        names = list(sets)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                if sets[names[i]] == sets[names[j]]:
                    EQUALITY[(names[i], names[j])].append(
                        (BRANCHES[y], BRANCHES[m]))

EQUALITY_SUMMARY = {
    f"{a}={b}": {"count": len(v), "examples": v[:6]}
    for (a, b), v in sorted(EQUALITY.items(), key=lambda kv: -len(kv[1]))
}

# 条件：岁破=月破 ⇔ 年支=月建；灾煞(年)=岁破 ⇔ 年支为旺支
CONDITIONS = []
for y in range(12):
    for m in range(12):
        sets = named_sets(y, m)
        CONDITIONS.append({
            "year": BRANCHES[y], "month": BRANCHES[m],
            "sui_po_eq_yue_po": sets["岁破"] == sets["月破"],
            "year_eq_month": y == m,
            "zai_sha_eq_sui_po": sets["灾煞(年)"] == sets["岁破"],
            "year_is_wang": BRANCHES[y] in ("子", "午", "卯", "酉"),
            "zai_sha_eq_yue_po": sets["灾煞(年)"] == sets["月破"],
            "zai_sha_month_eq_po": residue_set(m, 6) == sets["月破"],
        })
assert all(x["sui_po_eq_yue_po"] == x["year_eq_month"] for x in CONDITIONS)
assert all(x["zai_sha_eq_sui_po"] == x["year_is_wang"] for x in CONDITIONS)
assert all(x["zai_sha_month_eq_po"] == (BRANCHES[m] in ("子", "午", "卯", "酉"))
           for x in CONDITIONS for m in [BIDX[x["month"]]])

CONDITION_COUNTS = {
    "岁破=月破": sum(1 for x in CONDITIONS if x["sui_po_eq_yue_po"]),
    "灾煞(年)=岁破": sum(1 for x in CONDITIONS if x["zai_sha_eq_sui_po"]),
    "灾煞(年)=月破": sum(1 for x in CONDITIONS if x["zai_sha_eq_yue_po"]),
}

# ---------------------------------------------------------------------------
# 3. 依赖变量、周期、冲突结构
# ---------------------------------------------------------------------------
DEPENDENCIES = [
    {"name": "建除十二神", "depends_on": ["月建", "日支"], "period_days": 12,
     "note": "日支相对月建的十二等分；12 神各占一个残类。"},
    {"name": "月破", "depends_on": ["月建", "日支"], "period_days": 12,
     "note": "建除之破，等价于日支冲月建；与建除破同一集合。"},
    {"name": "岁破", "depends_on": ["年支", "日支"], "period_days": 12,
     "note": "日支冲年支；与月破同日集 ⇔ 年支=月建。"},
    {"name": "将星/驿马/华盖/劫煞/灾煞/桃花",
     "depends_on": ["年支(或日支)三合旺支", "日支"], "period_days": 12,
     "note": "六者均为旺支+固定偏移：0/2/4/5/6/9；不是六条独立规则。"},
]

PERIODS = {
    "single_shen_sha_days": 12,
    "jianchu_month_day_state_days": 360,
    "year_month_day_state_days": 4320,
    "full_ganzhi_state_days": 21600,
    "full_ganzhi_state_years": 60,
    "ideal_year_days": 360,
    "tropical_year_days": 365.2422,
    "real_60y_days": round(60 * 365.2422, 3),
    "real_60y_mod_60": round((60 * 365.2422) % 60, 3),
    "note": "360/4320/21600 是理想 360 日年下的精确周期；真实回归年 60 年≈21914.53 日，mod 60≈14.53，故日干支不精确回归，日级神煞没有精确 60 年重复。",
}

CONFLICT = {
    "theorem": "单残类神煞的日集只有两种关系：相等或不相交；不存在部分重叠。",
    "implication": "若两个单残类神煞宜忌相反，冲突在其相等日集上是全量的；若日集不相交，则无冲突。不能用'重叠比例'做加权平均。",
    "requires": "要得到明确裁决，至少要额外给出：宜忌标签（同一神煞在不同事项下可不同）、神煞优先级/大小、以年/月/日何者为主、遇破/空/制时的降级规则。集合结构本身不提供这些。",
    "not_done": "本轮不填具体宜忌表，不把神煞数量累加为吉凶分数，不做历史事件相关。",
    "multi_residue": "三煞、四废等由多个残类并成，才会出现部分重叠；本轮未建模，需先取得确切规则，避免编造。",
}

P_Z1 = {
    "statement": "在通行三合系神煞表中，将星/驿马/华盖/劫煞/灾煞/桃花都是三合旺支的固定平移（偏移 0/2/4/5/6/9），因此同一锚点下六者日集两两不相交，各占 1/12 日。",
    "proof": "逐组核验 6×4=24 项，全部等于旺支+偏移；偏移互异，故单残类日集互不相交。",
    "scope": "以年支（或日支）为锚点的通行表；若某书改偏移或改用月支锚点，需重算。",
    "counterexample_boundary": "若把不同锚点（年/月/日）的集合混在一起，仍只有相等/不相交两态；相等条件由锚点差决定，例如岁破=月破 ⇔ 年支=月建。",
}

payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "集合/周期/依赖变量/重叠结构；不判吉凶，不做分数，不做事件相关。",
        "source": "《钦定协纪辨方书》等通行建除/月破/岁破/三合系神煞规则；本轮未逐字核原刻，表待核。",
    },
    "jianchu": {
        "names": JIANCHU,
        "rows": JIANCHU_ROWS,
        "po_yue": PO_YUE,
        "identity": "月破日集 = 建除破日集 = {日支 = 月建+6}；12/12 月成立。",
    },
    "shen_sha": {
        "table": SHEN_SHA_TABLE,
        "offsets": OFFSETS,
        "checks": SHEN_SHA_CHECK,
        "n_checks": len(SHEN_SHA_CHECK),
        "all_match": all(x["match"] for x in SHEN_SHA_CHECK),
        "p_z1": P_Z1,
    },
    "overlap": {
        "singleton_check_n": len(SINGLETON_CHECK),
        "all_equal_or_disjoint": True,
        "equality_summary": EQUALITY_SUMMARY,
        "condition_counts": CONDITION_COUNTS,
        "conditions": {
            "岁破=月破": "年支=月建（12/144 年-月组合）",
            "灾煞(年)=岁破": "年支为旺支（子午卯酉，48/144）",
            "灾煞(年)=月破": "月建=旺支(年支所在三合局)（12/144）",
        },
    },
    "dependencies": DEPENDENCIES,
    "periods": PERIODS,
    "conflict": CONFLICT,
    "conclusions": [
        "建除十二神是日支相对月建的 12 等分；月破恰为其中的'破'类，等价于日支冲月建；12/12 月成立。",
        "将星/驿马/华盖/劫煞/灾煞/桃花 = 三合旺支 + 0/2/4/5/6/9；6×4=24 项全部吻合；六者不是六条独立规则。",
        "同一锚点下六者日集两两不相交，各占 1/12；不存在部分重叠。",
        "不同名称的日集只有相等或不相交两态；相等条件由锚点差决定，例如岁破=月破 ⇔ 年支=月建；灾煞(年)=岁破 ⇔ 年支为旺支。",
        "单残类神煞的冲突是全量的（相等日集）或零（不相交）；要做吉凶裁决，必须额外引入宜忌标签、优先级、主从与降级规则；集合结构本身不提供。",
        "周期：单一神煞 12 日；建除(月,日)状态 360 理想日；(年,月,日) 4320 理想日；含年干/日干的完整状态 21600 理想日=60 理想年。真实回归年 60 年≈21914.53 日，mod 60≈14.53，故日级神煞没有精确 60 年重复。",
        "本轮不做神煞数量累加、不做吉凶分数、不做历史事件相关；三煞/四废等多残类神煞留待取得确切规则后再建。",
    ],
}

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)

    print("shen_sha checks:", len(SHEN_SHA_CHECK), "all", all(x["match"] for x in SHEN_SHA_CHECK))
    print("jianchu po 12/12:", all(x["equals_chong"] for x in PO_YUE))
    print("singleton checks:", len(SINGLETON_CHECK), "all equal/disjoint",
          all(x["relation"] in ("equal", "disjoint") for x in SINGLETON_CHECK))
    print("condition counts:", CONDITION_COUNTS)
    print("top equalities:", list(EQUALITY_SUMMARY.items())[:5])
    print("periods:", PERIODS)
    print("wrote", OUT)
