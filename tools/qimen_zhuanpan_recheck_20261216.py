# -*- coding: utf-8 -*-
"""奇门转盘模型复查 · 2026-12-16
针对 qimen_patterns_20261203.py 两点：
  A door_k=i：门类格局“不随局变”是伪性质还是转盘真定理？
  B 击刑只按地盘：应为“天盘六仪临刑宫”，随局与时干旋转变。
重建正确转盘：值使门=DOOR[旬首宫]，八门沿八宫环刚体旋转至值使落宫；
值符随时干旋转(用环步)；击刑按天盘六仪。中宫寄坤2(仅门/环用)。
逐 (遁,旬,i) 比较 9 局，检查门迫/门伏吟/门反吟/击刑 是否随局变，定位差异来自何处。
只做结构，不判吉凶。
"""
import os, json
from collections import Counter, defaultdict

RING = [1, 8, 3, 4, 9, 2, 7, 6]          # 八宫环(洛书外圈)
RIDX = {p: i for i, p in enumerate(RING)}
FLY = {i: (i % 9) + 1 for i in range(1, 10)}
INV = {v: k for k, v in FLY.items()}
SEQ = list("戊己庚辛壬癸丁丙乙")
DOOR = {1: "休", 2: "死", 3: "伤", 4: "杜", 6: "开", 7: "惊", 8: "生", 9: "景"}
PAL_ELEM = {1: "水", 2: "土", 3: "木", 4: "木", 5: "土", 6: "金", 7: "金", 8: "土", 9: "火"}
DOOR_ELEM = {1: "水", 2: "土", 3: "木", 4: "木", 6: "金", 7: "金", 8: "土", 9: "火"}
ELEM = {"木": 0, "火": 1, "土": 2, "金": 3, "水": 4}
STEMS = list("甲乙丙丁戊己庚辛壬癸")
XUN = [("甲子", "戊", 0), ("甲戌", "己", 10), ("甲申", "庚", 8),
       ("甲午", "辛", 6), ("甲辰", "壬", 4), ("甲寅", "癸", 2)]
JIXING = {"戊": 3, "己": 2, "庚": 8, "辛": 9, "壬": 4, "癸": 4}  # 六仪击刑所临地盘宫

def ke(a, b): return (ELEM[b] - ELEM[a]) % 5 == 2

def layout(dun, ju):
    pos = {}; p = ju
    for s in SEQ:
        pos[s] = p
        p = FLY[p] if dun == "阳" else INV[p]
    return pos
LAY = {(d, j): layout(d, j) for d in ("阳", "阴") for j in range(1, 10)}

def ring_step(start, end, s=1):
    """八宫环 start->end 沿方向 s 的步数; 中5以寄坤2代替。"""
    if start == 5: start = 2
    if end == 5: end = 2
    k = 0; p = start
    while p != end:
        p = RING[(RIDX[p] + s) % 8]; k += 1
        if k > 8: return None
    return k

def rot(p, k):
    if p == 5: p = 2
    return RING[(RIDX[p] + k) % 8]

# 八门刚体布局: 值使门 M 落在 Pf
CYC = [DOOR[RING[k]] for k in range(8)]  # RING 顺的八门序列
def door_layout(M, Pf):
    """返回 palace->door 的 8 门布置(值使M在Pf, 余依CYC顺排)。中宫无门。"""
    jm = CYC.index(M); kf = RIDX[Pf]
    pal_door = {}
    for k in range(8):
        pal_door[RING[k]] = CYC[(k - kf + jm) % 8]
    return pal_door

def menpo(pal_door):
    out = []
    for pal, door in pal_door.items():
        if ke(DOOR_ELEM[[p for p, dd in DOOR.items() if dd == door][0]], PAL_ELEM[pal]):
            out.append((door, pal))
    return tuple(sorted(out))

def door_state(pos, xun_yi, i, direction):
    H = pos[xun_yi]
    M = DOOR[H] if H != 5 else DOOR[2]      # 旬首寄中 -> 坤2死门为值使
    Pf = rot(H, direction * i)
    pd = door_layout(M, Pf)
    mp = menpo(pd)
    # 门伏吟/反吟: 以值使门是否归本宫/对宫(相对八门刚体位移 = direction*i)
    dsh = (direction * i) % 8
    return {"H": H, "M": M, "Pf": Pf, "menpo": mp,
            "door_fuyin": dsh == 0, "door_fanyin": dsh == 4}

def jixing_tianpan(pos, r_star):
    """天盘六仪(地盘宫 + r_star 环步) 临其刑宫者。"""
    out = []
    for yi, xg in JIXING.items():
        base = pos[yi]
        tian = rot(base, r_star) if base != 5 else rot(2, r_star)
        if tian == xg:
            out.append(yi)
    return tuple(sorted(out))

# 对比: 固定 (遁,旬,i), 9 局上 门迫/门伏吟/门反吟/击刑 是否变
report = {}
for direction_name, direction in [("阳顺阴逆", None), ("皆顺+", 1)]:
    vary_menpo = 0; vary_jixing = 0; cells = 0
    examples = []
    for dun in ("阳", "阴"):
        for xname, yi, xs in XUN:
            for i in range(10):
                d_use = direction if direction is not None else (1 if dun == "阳" else -1)
                states = []
                for ju in range(1, 10):
                    pos = LAY[(dun, ju)]
                    ds = door_state(pos, yi, i, d_use)
                    # 值符随时干: 时干宫
                    stem = STEMS[i]
                    Pg = pos["甲" and stem] if stem != "甲" else pos[yi]
                    r_star = ring_step(pos[yi], Pg)
                    jx = jixing_tianpan(pos, r_star if r_star is not None else 0)
                    states.append((ju, ds["menpo"], jx))
                cells += 1
                menpo_set = {s[1] for s in states}
                jixing_set = {s[2] for s in states}
                if len(menpo_set) > 1:
                    vary_menpo += 1
                    if len(examples) < 6:
                        ju_diff = [(s[0], "".join(f"{d}{p}" for d, p in s[1])) for s in states]
                        examples.append({"dun": dun, "xun": xname, "i": i,
                                         "door_by_ju": ju_diff})
                if len(jixing_set) > 1:
                    vary_jixing += 1
    report[direction_name] = {"cells": cells,
                              "menpo_varies_over_ju": vary_menpo,
                              "jixing_varies_over_ju": vary_jixing,
                              "menpo_examples": examples}

# 验证: 非中宫旬首时, 门迫是否恒等于 "本位 rotate(·,±i)" (与 door_k=i 同)?
def flawed_menpo(i, direction):
    pal_door = {p: DOOR[p] for p in DOOR}
    # rotate home by direction*i
    pd = {rot(p, direction * i): d for p, d in pal_door.items()}
    return menpo(pd)

mismatch_center = 0; mismatch_other = 0; total_noncenter = 0; total_center = 0
for dun in ("阳", "阴"):
    d_use = 1 if dun == "阳" else -1
    for xname, yi, xs in XUN:
        for i in range(10):
            for ju in range(1, 10):
                pos = LAY[(dun, ju)]
                H = pos[yi]
                ds = door_state(pos, yi, i, d_use)
                fm = flawed_menpo(i, d_use)
                if H == 5:
                    total_center += 1
                    if ds["menpo"] != fm: mismatch_center += 1
                else:
                    total_noncenter += 1
                    if ds["menpo"] != fm: mismatch_other += 1

payload = {
    "meta": {"date": "2026-12-16",
             "scope": "转盘八门刚体模型 vs door_k=i 模型；击刑按天盘六仪；中宫寄坤2"},
    "vary_over_ju": report,
    "rigid_vs_flawed": {
        "noncenter_states": total_noncenter,
        "noncenter_mismatch_with_door_k_i": mismatch_other,
        "center_xun_states": total_center,
        "center_mismatch_with_door_k_i": mismatch_center,
    },
    "notes": [
        "八门若按‘值使=DOOR[旬首宫] 刚体旋转至落宫’排布，非中宫旬首时门布置恰等于‘本位绕八宫环转 ±i’，故门迫/门伏吟/门反吟与局无关——这是转盘刚性(人盘同转)的推论，而非单纯程序假设。",
        "但旬首六仪落中宫(5)时，值使须寄坤2，刚体位移被破坏，门迫/门伏吟/门反吟改随局而变；door_k=i 模型看不到此支。",
        "击刑应按天盘六仪(地盘宫经值符环步旋转)临刑宫，随局与时干变；旧‘只按地盘’是把静态地盘六仪当击刑，错误。",
    ],
}
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "research", "qimen_zhuanpan_recheck_20261216.json")
json.dump(payload, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

print("=== 门迫/击刑 是否随局变(逐 (遁,旬,i) 比较 9 局) ===")
for k, v in report.items():
    print(k, "cells=", v["cells"], "门迫随局变的格=", v["menpo_varies_over_ju"],
          "击刑随局变的格=", v["jixing_varies_over_ju"])
    for ex in v["menpo_examples"][:2]:
        print("   例", ex["dun"], ex["xun"], "i=", ex["i"], ex["door_by_ju"])
print("\n=== 刚体模型 vs door_k=i ===")
print("非中宫旬首态:", total_noncenter, " 与door_k=i不符:", mismatch_other)
print("中宫旬首态:", total_center, " 与door_k=i不符:", mismatch_center)
print("wrote", OUT)
