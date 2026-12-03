# -*- coding: utf-8 -*-
"""
奇门格局生成条件与依赖层级 · 2026-12-03

在既有地盘/转盘模型上，只研究：
  星伏吟/星反吟、门伏吟/门反吟、门迫、三奇入墓、六仪击刑。
不把不同派别的寄宫/值使步进混在一起；中宫单列。

依赖假设：
  - 地盘 18 盘：(遁,局) -> 三奇六仪；
  - 转盘：值符星随时干宫；值使门随时支（八宫环步进，另给九宫步进对照）；
  - 星伏吟 = 值符星回本宫；星反吟 = 值符星到对宫（八宫环 4 步）；
  - 门迫 = 门五行克宫五行（宫制门不算迫）；
  - 三奇入墓 = 天盘乙/丙临乾6、丁临艮8（歌诀口径，待核）；
  - 六仪击刑 = 戊3/己2/庚8/辛9/壬4/癸4（通行表，待核）。

输出：research/qimen_patterns_20261203.json
"""

import json
import os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "qimen_patterns_20261203.json")

PALACE_NAME = {1: "坎", 2: "坤", 3: "震", 4: "巽", 5: "中",
               6: "乾", 7: "兑", 8: "艮", 9: "离"}
RING = [1, 8, 3, 4, 9, 2, 7, 6]
ROT = {RING[i]: RING[(i + 1) % 8] for i in range(8)}
ROT[5] = 5
FLY = {i: (i % 9) + 1 for i in range(1, 10)}
INV_FLY = {v: k for k, v in FLY.items()}

SEQ = list("戊己庚辛壬癸丁丙乙")
STAR = {1: "天蓬", 2: "天芮", 3: "天冲", 4: "天辅", 5: "天禽",
        6: "天心", 7: "天柱", 8: "天任", 9: "天英"}
DOOR = {1: "休门", 2: "死门", 3: "伤门", 4: "杜门",
        6: "开门", 7: "惊门", 8: "生门", 9: "景门"}

# 五行
ELEM = {"木": 0, "火": 1, "土": 2, "金": 3, "水": 4}
PALACE_ELEM = {1: "水", 2: "土", 3: "木", 4: "木", 5: "土",
               6: "金", 7: "金", 8: "土", 9: "火"}
DOOR_ELEM = {1: "水", 2: "土", 3: "木", 4: "木",
             6: "金", 7: "金", 8: "土", 9: "火"}

XUN = [("甲子", "戊", 0), ("甲戌", "己", 10), ("甲申", "庚", 8),
       ("甲午", "辛", 6), ("甲辰", "壬", 4), ("甲寅", "癸", 2)]
STEMS = list("甲乙丙丁戊己庚辛壬癸")

# 六仪击刑（通行表，待核）
JIXING = {"戊": 3, "己": 2, "庚": 8, "辛": 9, "壬": 4, "癸": 4}


def ke(a, b):
    return (ELEM[b] - ELEM[a]) % 5 == 2


def layout(dun, ju):
    pos = {}
    p = ju
    for s in SEQ:
        pos[s] = p
        p = FLY[p] if dun == "阳" else INV_FLY[p]
    return pos


LAYOUTS = {(dun, ju): layout(dun, ju) for dun in ("阳", "阴") for ju in range(1, 10)}


def ring_steps(start, end):
    """八宫环上从 start 到 end 的顺时针步数；start/end 中有中5时返回 None。"""
    if start == 5 or end == 5:
        return None
    k = 0
    p = start
    while p != end:
        p = ROT[p]
        k += 1
        if k > 8:
            return None
    return k


def rotate_door(p, k):
    q = p
    for _ in range(k % 8):
        q = ROT[q]
    return q


def door_positions(k):
    """八门随值使环旋转 k 步后的 门->宫。"""
    return {DOOR[p]: rotate_door(p, k) for p in DOOR}


def menpo(k):
    """返回门迫的门名列表（门克宫）。"""
    out = []
    for door, pal in door_positions(k).items():
        if ke(DOOR_ELEM[([p for p, d in DOOR.items() if d == door][0])],
              PALACE_ELEM[pal]):
            out.append((door, pal))
    return out


# 更直接的 door element lookup
DOOR_OF_PALACE = {p: d for p, d in DOOR.items()}
DOOR_NAME_ELEM = {DOOR[p]: DOOR_ELEM[p] for p in DOOR}


def menpo2(k):
    out = []
    for p, door in DOOR.items():
        pal = rotate_door(p, k)
        if ke(DOOR_NAME_ELEM[door], PALACE_ELEM[pal]):
            out.append((door, pal))
    return out


assert menpo(0) == menpo2(0)

# ---------------------------------------------------------------------------
# 全输入枚举：18 盘 × 6 旬 × 10 时辰
# ---------------------------------------------------------------------------
ROWS = []
for (dun, ju), pos in LAYOUTS.items():
    # 击刑只依赖地盘
    jixing = [yi for yi, pal in JIXING.items() if pos[yi] == pal]
    for xun_name, yi, xun_start in XUN:
        xun_pal = pos[yi]
        for i, stem in enumerate(STEMS):
            hour_branch = (xun_start + i) % 12
            # 时干宫：甲用旬首宫；其余用地盘干宫
            hour_pal = xun_pal if stem == "甲" else pos[stem]
            star_k = ring_steps(xun_pal, hour_pal)
            door_k = i
            row = {
                "dun": dun, "ju": ju, "xun": xun_name, "yi": yi,
                "i": i, "hour_stem": stem, "hour_branch_index": hour_branch,
                "xun_palace": xun_pal, "hour_palace": hour_pal,
                "star_k": star_k,
                "star_fuyin": star_k == 0,
                "star_fanyin": star_k == 4,
                "door_k": door_k,
                "door_fuyin": door_k % 8 == 0,
                "door_fanyin": door_k % 8 == 4,
                "menpo": menpo2(door_k),
                "jixing": jixing,
                # 三奇入墓：天盘乙/丙临乾6、丁临艮8（以地盘三奇随星旋转）
                "rumu": [],
            }
            # 天盘三奇位置：地盘三奇宫 + star_k（沿八宫环）；中宫不处理
            if star_k is not None:
                for qi, target in (("乙", 6), ("丙", 6), ("丁", 8)):
                    home = pos[qi]
                    if home == 5:
                        continue
                    if rotate_door(home, star_k) == target:
                        row["rumu"].append(qi)
            ROWS.append(row)

assert len(ROWS) == 18 * 6 * 10 == 1080
CENTER_STAR = [r for r in ROWS if r["star_k"] is None]
assert len(CENTER_STAR) >= 120  # 至少 12 个 (遁,局,旬) × 10 时辰；另含时干落中

DENOMINATORS = {
    "star": len(ROWS) - len(CENTER_STAR),
    "door": len(ROWS),
    "rumu": len(ROWS) - len(CENTER_STAR),
    "total": len(ROWS),
}

# ---------------------------------------------------------------------------
# 定局差异传播：固定 (旬,i)，比较 18 个局
# ---------------------------------------------------------------------------
def pat_value(r, name):
    v = r[name]
    if name in ("star_fuyin", "star_fanyin"):
        return "undefined" if r["star_k"] is None else v
    if isinstance(v, list):
        return tuple(sorted((str(x[0]), x[1]) if isinstance(x, tuple) else (str(x),)
                            for x in v))
    return v


CELLS = defaultdict(list)
for r in ROWS:
    CELLS[(r["xun"], r["i"])].append(r)

PATTERNS = ["door_fuyin", "door_fanyin", "menpo",
            "jixing", "star_fuyin", "star_fanyin", "rumu"]
BOOL_PATTERNS = {"door_fuyin", "door_fanyin", "star_fuyin", "star_fanyin"}
PROPAGATION = {}
for name in PATTERNS:
    mixed = 0
    all_true = 0
    all_false = 0
    all_nonempty = 0
    all_empty = 0
    undefined = 0
    for key, rows in CELLS.items():
        vals = {pat_value(r, name) for r in rows}
        if len(vals) > 1:
            mixed += 1
            continue
        v = next(iter(vals))
        if name in BOOL_PATTERNS:
            if v is True:
                all_true += 1
            elif v is False:
                all_false += 1
            else:
                undefined += 1
        else:
            if v:
                all_nonempty += 1
            else:
                all_empty += 1
    PROPAGATION[name] = {
        "cells": len(CELLS),
        "mixed_across_ju": mixed,
        "all_true": all_true,
        "all_false": all_false,
        "all_nonempty": all_nonempty,
        "all_empty": all_empty,
        "undefined": undefined,
    }
assert all(PROPAGATION[x]["mixed_across_ju"] == 0
           for x in ("door_fuyin", "door_fanyin", "menpo"))
assert all(PROPAGATION[x]["mixed_across_ju"] > 0
           for x in ("jixing", "star_fuyin", "star_fanyin", "rumu"))


# ---------------------------------------------------------------------------
# 统计
# ---------------------------------------------------------------------------
def pred(name):
    return {idx for idx, r in enumerate(ROWS) if r[name]}

P = {
    "star_fuyin": pred("star_fuyin"),
    "star_fanyin": pred("star_fanyin"),
    "door_fuyin": pred("door_fuyin"),
    "door_fanyin": pred("door_fanyin"),
    "menpo": {idx for idx, r in enumerate(ROWS) if r["menpo"]},
    "rumu": {idx for idx, r in enumerate(ROWS) if r["rumu"]},
    "jixing": {idx for idx, r in enumerate(ROWS) if r["jixing"]},
}

COUNTS = {k: len(v) for k, v in P.items()}
COUNTS["total"] = len(ROWS)
COUNTS["center_star_undefined"] = len(CENTER_STAR)

# 依赖层级
DEPENDENCY = {
    "jixing": "只依赖 (遁,局) 地盘；18 盘中固定，随时辰不变",
    "door_fuyin/fanyin/menpo": "只依赖旬内时支偏移 i（八宫环步进）；与遁/局/旬无关",
    "star_fuyin/fanyin": "依赖 (遁,局,旬,时干)：值符本宫 -> 时干宫 的环步数",
    "rumu": "依赖 (遁,局,旬,时干)：地盘三奇宫 + 星环步数",
}

# 交集
INTERSECTIONS = []
names = list(P)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = names[i], names[j]
        INTERSECTIONS.append({
            "a": a, "b": b, "n": len(P[a] & P[b]),
            "jaccard": round(len(P[a] & P[b]) / len(P[a] | P[b]), 4)
            if P[a] | P[b] else None,
        })
INTERSECTIONS.sort(key=lambda x: -x["n"])

# 每类格局的依赖分组计数
JIXING_BY_JU = Counter((r["dun"], r["ju"]) for r in ROWS if r["jixing"])
MENPO_BY_I = Counter(r["i"] for r in ROWS if r["menpo"])
STAR_FUYIN_BY_I = Counter(r["i"] for r in ROWS if r["star_fuyin"])
STAR_FANYIN_BY_I = Counter(r["i"] for r in ROWS if r["star_fanyin"])
DOOR_FUYIN_BY_I = Counter(r["i"] for r in ROWS if r["door_fuyin"])
RUMU_BY_I = Counter(r["i"] for r in ROWS if r["rumu"])

# 反例/边界：中宫
CENTER_ROWS = [r for r in ROWS if r["star_k"] is None]
CENTER_XUN = Counter((r["dun"], r["ju"], r["xun"]) for r in CENTER_ROWS)

# 门迫的 10 个偏移结果
MENPO_TABLE = []
for k in range(10):
    MENPO_TABLE.append({"door_k": k, "menpo": menpo2(k)})

# 门伏吟/反吟的九宫步进对照
JIU_GONG_DOOR = []
for k in range(10):
    p = 1
    for _ in range(k):
        p = FLY[p]
    JIU_GONG_DOOR.append({"k": k, "ring_offset": k % 8, "jiugong_palace": p})

P_Q_PAT = {
    "statement": "奇门格局并不都在同一层：六仪击刑只依赖地盘 (遁,局)；门伏吟/反吟/门迫只依赖旬内时支偏移 i（八宫环）；星伏吟/反吟与三奇入墓还依赖时干落宫。",
    "dependency": DEPENDENCY,
    "counts": COUNTS,
    "denominators": DENOMINATORS,
    "propagation": PROPAGATION,
    "note": "中宫未定：星类/入墓的分母为 %d，门类/击刑为 %d。定局变化对门类格局完全不变，对击刑/星类/入墓可改变。" % (
        DENOMINATORS["star"], DENOMINATORS["door"]),
}

payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "转盘、八宫环、通行六仪击刑表与歌诀三奇入墓；中宫未定；不判吉凶。",
        "source": "烟波钓叟歌（伏吟/反吟/击刑/入墓/门迫句）；六仪击刑表待原典核。",
    },
    "rows": ROWS,
    "counts": COUNTS,
    "denominators": DENOMINATORS,
    "propagation": PROPAGATION,
    "intersections": INTERSECTIONS,
    "dependency": DEPENDENCY,
    "by_i": {
        "menpo": dict(MENPO_BY_I),
        "star_fuyin": dict(STAR_FUYIN_BY_I),
        "star_fanyin": dict(STAR_FANYIN_BY_I),
        "door_fuyin": dict(DOOR_FUYIN_BY_I),
        "rumu": dict(RUMU_BY_I),
    },
    "jixing_by_ju": {f"{k[0]}{k[1]}": v for k, v in JIXING_BY_JU.items()},
    "center": {
        "n": len(CENTER_ROWS),
        "by_xun": {f"{k[0]}{k[1]}{k[2]}": v for k, v in CENTER_XUN.items()},
    },
    "menpo_table": MENPO_TABLE,
    "jiugong_door_compare": JIU_GONG_DOOR,
    "p_q_pat": P_Q_PAT,
    "conclusions": [
        "1080 个 (遁,局,旬,时干) 输入中，六仪击刑只由 18 个地盘决定；门类格局只由旬内偏移 i 决定；星类格局还依赖时干落宫。",
        "伏吟/反吟不是单一格局：星伏吟/星反吟、门伏吟/门反吟必须分开；中宫寄宫未定时星类不计。",
        "门迫 = 门克宫；宫克门不算迫。给定八宫环步进，门迫表只有 10 种（i=0..9），与遁/局/旬无关。",
        "三奇入墓按天盘三奇临宫计算；与星环步数相关，不能只查地盘。",
        "六仪击刑按通行表（戊3/己2/庚8/辛9/壬4/癸4）实现；该表待原典核，若改表，计数需重算。",
        "定局差异传播：固定 (旬,时支偏移) 比较 18 局，门伏吟/门反吟/门迫完全不变；击刑、星伏吟/反吟、入墓可随局改变。故同一时间换定局法，只影响地盘相关格局，不影响门类格局。",
    ],
}

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=list)

    print("counts", COUNTS)
    print("menpo by i", dict(MENPO_BY_I))
    print("star_fuyin by i", dict(STAR_FUYIN_BY_I))
    print("star_fanyin by i", dict(STAR_FANYIN_BY_I))
    print("door_fuyin by i", dict(DOOR_FUYIN_BY_I))
    print("rumu by i", dict(RUMU_BY_I))
    print("jixing boards", len(JIXING_BY_JU))
    print("top intersections", INTERSECTIONS[:10])
    print("center", len(CENTER_ROWS))
    print("wrote", OUT)
