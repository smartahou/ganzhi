# -*- coding: utf-8 -*-
"""
奇门格局模型 v2：值使实际落宫、寄宫变体、击刑对象与伏吟口径 · 2026-12-04

修正 v1（qimen_patterns_20261203）的三处简化：
  1. 门盘不再直接 door_k=i；改为“值使门从旬首宫按九宫阳顺阴逆数 i 步落宫”，
     再由值使门落宫反推八门环旋转 k；中宫按寄宫变体处理。
  2. 六仪击刑分三种对象：地盘仪、天盘仪、旬首仪（天盘）。
  3. 三奇入墓采用《宝鉴》自洽表（乙坤2未、丙丁乾6戌），另列旧表对照；
     伏吟分机械/宝鉴（排除甲时）口径；星/门/整体伏吟分列。

不判吉凶；不混用版本；每个变体单独输出。
输出：research/qimen_patterns_v2_20261204.json
"""

import json
import os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "qimen_patterns_v2_20261204.json")
V1 = os.path.join(ROOT, "research", "qimen_patterns_20261203.json")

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
DOOR_ELEM = {1: "水", 2: "土", 3: "木", 4: "木",
             6: "金", 7: "金", 8: "土", 9: "火"}
PALACE_ELEM = {1: "水", 2: "土", 3: "木", 4: "木", 5: "土",
               6: "金", 7: "金", 8: "土", 9: "火"}
ELEM = {"木": 0, "火": 1, "土": 2, "金": 3, "水": 4}

XUN = [("甲子", "戊", 0), ("甲戌", "己", 10), ("甲申", "庚", 8),
       ("甲午", "辛", 6), ("甲辰", "壬", 4), ("甲寅", "癸", 2)]
STEMS = list("甲乙丙丁戊己庚辛壬癸")

JIXING = {"戊": 3, "己": 2, "庚": 8, "辛": 9, "壬": 4, "癸": 4}
RUMU_BAOJIAN = {"乙": 2, "丙": 6, "丁": 6}
RUMU_OLD = {"乙": 6, "丙": 6, "丁": 8}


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


def rotate_ring(p, k):
    q = p
    for _ in range(k % 8):
        q = ROT[q]
    return q


def step9(p, i, dun):
    q = p
    for _ in range(i):
        q = FLY[q] if dun == "阳" else INV_FLY[q]
    return q


def center_map(p, dun, variant):
    if p != 5:
        return p
    if variant == "kun2":
        return 2
    if variant == "yang_kun_yin_gen":
        return 2 if dun == "阳" else 8
    if variant == "exclude":
        return None
    raise ValueError(variant)


def menpo(k):
    out = []
    for p, door in DOOR.items():
        pal = rotate_ring(p, k)
        if ke(DOOR_ELEM[p], PALACE_ELEM[pal]):
            out.append((door, pal))
    return out


def build(variant):
    rows = []
    for (dun, ju), pos in LAYOUTS.items():
        for xun_name, yi, xun_start in XUN:
            S_raw = pos[yi]
            S = center_map(S_raw, dun, variant)
            for i, stem in enumerate(STEMS):
                # 时干宫
                hour_raw = S_raw if stem == "甲" else pos[stem]
                H = center_map(hour_raw, dun, variant)
                # 值符星：旬首宫 -> 时干宫 的八宫环步数
                star_k = ring_steps(S, H) if (S is not None and H is not None) else None
                # 值使门：从旬首宫沿九宫阳顺阴逆 i 步
                L_raw = step9(S_raw, i, dun)
                L = center_map(L_raw, dun, variant)
                door_k = ring_steps(S, L) if (S is not None and L is not None) else None
                row = {
                    "dun": dun, "ju": ju, "xun": xun_name, "yi": yi,
                    "i": i, "hour_stem": stem,
                    "xun_palace_raw": S_raw, "xun_palace": S,
                    "hour_palace_raw": hour_raw, "hour_palace": H,
                    "star_k": star_k, "door_landing_raw": L_raw,
                    "door_landing": L, "door_k": door_k,
                    "variant": variant,
                }
                # 星伏吟/反吟
                row["star_fuyin_mech"] = star_k == 0
                row["star_fuyin_baojian"] = star_k == 0 and i != 0
                row["star_fanyin"] = star_k == 4
                # 门伏吟/反吟
                row["door_fuyin_mech"] = door_k == 0
                row["door_fuyin_baojian"] = door_k == 0 and i != 0
                row["door_fanyin"] = door_k == 4
                row["overall_fuyin_mech"] = row["star_fuyin_mech"] and row["door_fuyin_mech"]
                row["overall_fuyin_baojian"] = row["star_fuyin_baojian"] and row["door_fuyin_baojian"]
                row["overall_fanyin"] = row["star_fanyin"] and row["door_fanyin"]
                # 门迫
                row["menpo"] = menpo(door_k) if door_k is not None else []
                # 天盘三奇位置
                if star_k is not None:
                    tian = {q: rotate_ring(pos[q], star_k)
                            for q in ("乙", "丙", "丁") if pos[q] != 5}
                    row["rumu_baojian"] = [q for q, p in tian.items()
                                           if RUMU_BAOJIAN[q] == p]
                    row["rumu_old"] = [q for q, p in tian.items()
                                       if RUMU_OLD[q] == p]
                    # 击刑：地盘/天盘/旬首仪
                    row["jixing_dipan"] = [y for y in JIXING if pos[y] == JIXING[y]]
                    row["jixing_tianpan"] = [y for y in JIXING
                                             if pos[y] != 5 and
                                             rotate_ring(pos[y], star_k) == JIXING[y]]
                    row["jixing_xunshou"] = [yi] if (
                        pos[yi] != 5 and
                        rotate_ring(pos[yi], star_k) == JIXING[yi]) else []
                else:
                    row["rumu_baojian"] = []
                    row["rumu_old"] = []
                    row["jixing_dipan"] = [y for y in JIXING if pos[y] == JIXING[y]]
                    row["jixing_tianpan"] = []
                    row["jixing_xunshou"] = []
                rows.append(row)
    return rows


def pred(rows, name):
    return {i for i, r in enumerate(rows) if r[name]}


def summarize(rows):
    names = ["star_fuyin_mech", "star_fuyin_baojian", "star_fanyin",
             "door_fuyin_mech", "door_fuyin_baojian", "door_fanyin",
             "overall_fuyin_mech", "overall_fuyin_baojian", "overall_fanyin"]
    counts = {n: len(pred(rows, n)) for n in names}
    counts["menpo"] = len(pred(rows, "menpo"))
    counts["rumu_baojian"] = len(pred(rows, "rumu_baojian"))
    counts["rumu_old"] = len(pred(rows, "rumu_old"))
    counts["jixing_dipan"] = len(pred(rows, "jixing_dipan"))
    counts["jixing_tianpan"] = len(pred(rows, "jixing_tianpan"))
    counts["jixing_xunshou"] = len(pred(rows, "jixing_xunshou"))
    return counts


def propagation(rows, name):
    cells = defaultdict(list)
    for r in rows:
        cells[(r["xun"], r["i"])].append(r)
    mixed = 0
    for key, group in cells.items():
        vals = {str(r[name]) for r in group}
        if len(vals) > 1:
            mixed += 1
    return {"cells": len(cells), "mixed_across_ju": mixed}


VARIANTS = ["kun2", "yang_kun_yin_gen", "exclude"]
RESULT = {}
for v in VARIANTS:
    rows = build(v)
    RESULT[v] = {
        "rows": rows,
        "counts": summarize(rows),
        "propagation": {
            "menpo": propagation(rows, "menpo"),
            "door_fuyin_mech": propagation(rows, "door_fuyin_mech"),
            "door_fanyin": propagation(rows, "door_fanyin"),
            "jixing_dipan": propagation(rows, "jixing_dipan"),
            "jixing_tianpan": propagation(rows, "jixing_tianpan"),
            "jixing_xunshou": propagation(rows, "jixing_xunshou"),
            "rumu_baojian": propagation(rows, "rumu_baojian"),
        },
        "door_k_distribution": dict(Counter(r["door_k"] for r in rows
                                            if r["door_k"] is not None)),
        "star_k_distribution": dict(Counter(r["star_k"] for r in rows
                                            if r["star_k"] is not None)),
    }

V1_DATA = json.load(open(V1, encoding="utf-8"))
V1_COUNTS = V1_DATA["counts"]

PAYLOAD = {
    "meta": {
        "date": "2026-12-04",
        "scope": "值使实际落宫、寄宫变体、击刑对象、宝鉴入墓、伏吟口径；不判吉凶。",
        "source": "《遁甲演义》《御定奇门宝鉴》对勘；详见 research/奇门_源流与流派分歧_原典对勘_20261203.md。",
    },
    "v1_counts": V1_COUNTS,
    "variants": {v: {"counts": RESULT[v]["counts"],
                     "propagation": RESULT[v]["propagation"],
                     "door_k_distribution": RESULT[v]["door_k_distribution"],
                     "star_k_distribution": RESULT[v]["star_k_distribution"]}
                 for v in VARIANTS},
    "rows": {v: RESULT[v]["rows"] for v in VARIANTS},
    "conclusions": [
        "v1 的 door_k=i 是八宫直接旋转的简化；v2 按‘值使门从旬首宫沿九宫阳顺阴逆 i 步落宫’反推门环旋转 k，k≠i，门类格局因此随局/旬变化。",
        "门伏吟/门反吟/门迫不再是‘只依赖 i’的定值；它们依赖 (遁,局,旬,i) 与寄宫变体。v1 的‘门类对定局不变’是程序定义所致，应撤回。",
        "六仪击刑分地盘/天盘/旬首仪三种对象；v1 只算地盘，540/1080 是地盘口径；天盘/旬首仪计数另列。",
        "三奇入墓按《宝鉴》乙坤2、丙丁乾6；v1 的乙乾6/丁艮8是旧表混用，260/864 不可继续引用。",
        "伏吟分机械/宝鉴两口径；宝鉴排除甲时，机械星伏吟 192 不能直接当传统伏吟。星/门/整体伏吟分列。",
        "中宫寄宫分定寄坤2、阳坤阴艮、排除中宫三变体；结论必须绑定变体，不能以排除中宫的模型冒充普遍结论。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(PAYLOAD, f, ensure_ascii=False, indent=1, default=list)
    print("v1", V1_COUNTS)
    for v in VARIANTS:
        print(v, RESULT[v]["counts"])
        print("  door_k", RESULT[v]["door_k_distribution"])
        print("  prop menpo", RESULT[v]["propagation"]["menpo"])
    print("wrote", OUT)
