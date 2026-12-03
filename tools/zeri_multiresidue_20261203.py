# -*- coding: utf-8 -*-
"""
择日多残类神煞：三煞、四废与单残类定理的边界 · 2026-12-03

在已完成的单残类（建除/月破/六神煞）之外，加入：
  1. 三煞：按年支三合局取三支块 {w+5,w+6,w+7}；
  2. 四废：按季节取两个特定日干支（春庚申辛酉、夏壬子癸亥、秋甲寅乙卯、冬丙午丁巳）。

研究：
  - 三煞与六神煞的包含/互斥/并集约简；
  - 四废与月破/岁破/六神煞的部分重叠（单残类定理的反例）；
  - 四废与三煞的包含/互斥；
  - 60 日、90 日季节、360 日理想年的计数差异。

不判吉凶，不做分数，不做历史事件相关。
输出：research/zeri_multiresidue_20261203.json
"""

import json
import os
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "zeri_multiresidue_20261203.json")
sys.path.insert(0, os.path.join(ROOT, "tools"))

import zeri_sets_20261203 as Z  # noqa: E402

BRANCHES = Z.BRANCHES
BIDX = Z.BIDX
STEMS = list("甲乙丙丁戊己庚辛壬癸")

JIAZI = [STEMS[n % 10] + BRANCHES[n % 12] for n in range(60)]
JIAZI_IDX = {g: n for n, g in enumerate(JIAZI)}

# 三煞：年支三合局 -> 三支块
SAN_SHA = {
    "申子辰": ["巳", "午", "未"],
    "亥卯未": ["申", "酉", "戌"],
    "寅午戌": ["亥", "子", "丑"],
    "巳酉丑": ["寅", "卯", "辰"],
}
SAN_SHA_SET = {g: frozenset(BIDX[b] for b in bs) for g, bs in SAN_SHA.items()}

# 核验三煞 = 旺支 +5,+6,+7
SAN_SHA_CHECK = []
for g, bs in SAN_SHA.items():
    w = BIDX[Z.GROUP_WANG[g]]
    expect = {(w + k) % 12 for k in (5, 6, 7)}
    SAN_SHA_CHECK.append({
        "group": g, "wang": Z.GROUP_WANG[g], "block": bs,
        "expect": sorted(BRANCHES[x] for x in expect),
        "match": SAN_SHA_SET[g] == expect,
    })
assert all(x["match"] for x in SAN_SHA_CHECK)

# 四废
SI_FEI = {
    "春": ["庚申", "辛酉"],
    "夏": ["壬子", "癸亥"],
    "秋": ["甲寅", "乙卯"],
    "冬": ["丙午", "丁巳"],
}
SI_FEI_CHECK = []
for season, days in SI_FEI.items():
    for g in days:
        assert g in JIAZI_IDX, g
        SI_FEI_CHECK.append({"season": season, "ganzhi": g,
                             "valid": True, "index": JIAZI_IDX[g]})
    assert len(days) == 2

# 60 日集合
def single(b):
    return frozenset(n for n in range(60) if n % 12 == b)


def block(bset):
    return frozenset(n for n in range(60) if n % 12 in bset)


def sifei(season):
    return frozenset(JIAZI_IDX[g] for g in SI_FEI[season])


def relation(a, b):
    inter = a & b
    if a == b:
        return "equal", len(inter)
    if not inter:
        return "disjoint", 0
    if inter == a:
        return "subset", len(inter)
    if inter == b:
        return "superset", len(inter)
    return "partial", len(inter)


# 三煞：与劫煞/灾煞包含，与将星/驿马/华盖/桃花互斥
SAN_SHA_REL = []
for g in SAN_SHA:
    year = g[0]  # 代表年支（同组任一支，旺支相同）
    san = block(SAN_SHA_SET[g])
    for name in ("将星", "驿马", "华盖", "劫煞", "灾煞", "桃花"):
        target = single((Z.wang(year) + Z.OFFSETS[name]) % 12)
        rel, n = relation(san, target)
        SAN_SHA_REL.append({"group": g, "shen": name, "relation": rel,
                            "intersection_branches": n})
assert all(x["relation"] == "superset" for x in SAN_SHA_REL
           if x["shen"] in ("劫煞", "灾煞"))
assert all(x["relation"] == "disjoint" for x in SAN_SHA_REL
           if x["shen"] in ("将星", "驿马", "华盖", "桃花"))

# 三煞 = 劫煞 ∪ 灾煞 ∪ {w+7}
SAN_SHA_DECOMP = []
for g in SAN_SHA:
    year = g[0]
    w = Z.wang(year)
    jie = single((w + 5) % 12)
    zai = single((w + 6) % 12)
    extra = single((w + 7) % 12)
    union = jie | zai | extra
    SAN_SHA_DECOMP.append({
        "group": g,
        "jie": BRANCHES[(w + 5) % 12],
        "zai": BRANCHES[(w + 6) % 12],
        "extra": BRANCHES[(w + 7) % 12],
        "equals_san_sha": union == block(SAN_SHA_SET[g]),
    })
assert all(x["equals_san_sha"] for x in SAN_SHA_DECOMP)

# 四废与单残类：部分重叠
SI_FEI_REL = []
for season in SI_FEI:
    sf = sifei(season)
    for b in range(12):
        rel, n = relation(sf, single(b))
        SI_FEI_REL.append({"season": season, "branch": BRANCHES[b],
                           "relation": rel, "n": n})
assert any(x["relation"] == "partial" for x in SI_FEI_REL)

# 四废 vs 月破（按月建 12 值）
SI_FEI_YUE = []
for season in SI_FEI:
    sf = sifei(season)
    for m in range(12):
        rel, n = relation(sf, single((m + 6) % 12))
        SI_FEI_YUE.append({"season": season, "month": BRANCHES[m],
                           "relation": rel, "n": n})
assert any(x["relation"] == "partial" for x in SI_FEI_YUE)

# 四废 vs 三煞
SI_FEI_SAN = []
for season in SI_FEI:
    sf = sifei(season)
    for g in SAN_SHA:
        san = block(SAN_SHA_SET[g])
        rel, n = relation(sf, san)
        SI_FEI_SAN.append({"season": season, "group": g,
                           "relation": rel, "n": n})
assert all(x["relation"] in ("subset", "disjoint") for x in SI_FEI_SAN)
assert any(x["relation"] == "subset" for x in SI_FEI_SAN)

# 计数
REL_COUNTS_SIFEI_SINGLE = Counter(x["relation"] for x in SI_FEI_REL)
REL_COUNTS_SIFEI_YUE = Counter(x["relation"] for x in SI_FEI_YUE)
REL_COUNTS_SIFEI_SAN = Counter(x["relation"] for x in SI_FEI_SAN)

# 四废日数：60 日、90 日、360 日
def count_sifei_in_window(season, start, length):
    sf = sifei(season)
    return sum(1 for k in range(length) if (start + k) % 60 in sf)


def distribution(season, length):
    return dict(sorted(Counter(count_sifei_in_window(season, s, length)
                               for s in range(60)).items()))


WINDOW_COUNTS = {}
for season in SI_FEI:
    WINDOW_COUNTS[season] = {
        "per_60d": count_sifei_in_window(season, 0, 60),
        "per_90d_distribution": distribution(season, 90),
        "per_360d": count_sifei_in_window(season, 0, 360),
        "per_365d_distribution": distribution(season, 365),
    }
assert all(v["per_60d"] == 2 and v["per_360d"] == 12
           for v in WINDOW_COUNTS.values())
assert all(set(v["per_90d_distribution"]) <= {2, 3, 4}
           for v in WINDOW_COUNTS.values())
assert all(set(v["per_365d_distribution"]) <= {12, 13, 14}
           for v in WINDOW_COUNTS.values())

P_Z2 = {
    "statement": "单残类日集的'相等或不相交'定理不能外推到所有神煞：四废是 60 甲子层上的两个特定日干支，与月破/岁破/六神煞的日集可出现 1/2 的部分重叠。",
    "proof": "四废{庚申,辛酉}与月破（某一日支类，60 日内 5 日）相交时，只在其中一个干支日相交，故交集 1 日；既非相等也非不相交。",
    "scope": "四废按通行四季表；月破按日支冲月建；六神煞按年支三合旺支。",
}

P_Z3 = {
    "statement": "三煞不是独立规则：三煞 = 劫煞 ∪ 灾煞 ∪ {旺支+7}；故它包含六神煞中的劫煞与灾煞，并与将星/驿马/华盖/桃花互斥。",
    "proof": "三煞块 = {w+5,w+6,w+7}；劫煞=w+5，灾煞=w+6；其余四神煞偏移 0/2/4/9 不在块内。",
    "scope": "同一锚点（年支三合旺支）；换锚点须重算。",
}

P_Z4 = {
    "statement": "四废不能由单残类或三合平移生成；它是季节 + 两个特定日干支的 60 日规则，是当前家族中不可约的规则。",
    "proof": "四季四废分别是庚申辛酉/壬子癸亥/甲寅乙卯/丙午丁巳；每季两个干支，日集大小 2（60 日周期），不是任何单支类的 5 日集，也不是三煞的 15 日集。",
    "scope": "通行四废表；若某书改表，需重算。",
}

payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "三煞/四废的集合关系；不判吉凶，不做分数，不做事件相关。",
        "source": "三煞/四废通行表；未逐字核原刻，待核。",
    },
    "san_sha": {
        "table": SAN_SHA,
        "check": SAN_SHA_CHECK,
        "relations": SAN_SHA_REL,
        "decomposition": SAN_SHA_DECOMP,
        "p_z3": P_Z3,
    },
    "si_fei": {
        "table": SI_FEI,
        "check": SI_FEI_CHECK,
        "vs_single": SI_FEI_REL,
        "vs_yue_po": SI_FEI_YUE,
        "vs_san_sha": SI_FEI_SAN,
        "relation_counts_single": dict(REL_COUNTS_SIFEI_SINGLE),
        "relation_counts_yue": dict(REL_COUNTS_SIFEI_YUE),
        "relation_counts_san": dict(REL_COUNTS_SIFEI_SAN),
        "window_counts": WINDOW_COUNTS,
        "p_z2": P_Z2,
        "p_z4": P_Z4,
    },
    "conclusions": [
        "三煞 = 年支三合旺支 +5/+6/+7 的三支块；4/4 核验。",
        "三煞 ⊃ 劫煞、灾煞；三煞 与 将星/驿马/华盖/桃花 互斥。故三煞不是独立规则，而是六神煞中两个的并集加一支。",
        "四废 = 每季两个特定日干支；60 日周期内 2 日，但 90 日季节内实际出现 2/3/4 日，取决于 60 日干支周期与季节起点的相位；360 日理想年恒为 12 日，365 日年可为 12/13/14 日。",
        "四废与月破/岁破/六神煞可出现 1/2 部分重叠；这是单残类'相等或不相交'定理的边界反例。",
        "四废与三煞只有 subset/disjoint 两态（0 或 2 日），不出现 1 日；说明部分重叠来自 60 日层的四废，而不是三煞。",
        "真实历法：四废依节气季，不依农历朔望月；闰月不增加季节，但若某书用农历月定季，四废日集与计数会改变。",
        "四废的日数不是固定常数：传统表只列每季两个干支，实际季节/年份内出现几次取决于干支周期与季节起点的对齐；不能用'每季二日'直接作年度计数。",
    ],
}

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=list)

    print("san sha checks", all(x["match"] for x in SAN_SHA_CHECK))
    print("san sha rel counts", Counter(x["relation"] for x in SAN_SHA_REL))
    print("decomp", all(x["equals_san_sha"] for x in SAN_SHA_DECOMP))
    print("si fei vs single", dict(REL_COUNTS_SIFEI_SINGLE))
    print("si fei vs yue", dict(REL_COUNTS_SIFEI_YUE))
    print("si fei vs san", dict(REL_COUNTS_SIFEI_SAN))
    print("window counts", WINDOW_COUNTS)
    print("wrote", OUT)
