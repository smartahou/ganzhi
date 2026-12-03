# -*- coding: utf-8 -*-
"""
DGG 生成语法独立审计 · 2026-12-04

审查 P-DGG1–4，重点：
  1. 三合/长生/冲/六合 是否独立算子，最小生成集是什么；
  2. 六合反射 R(b)=1-b 与月将平移 T_d(b)=b+d 的区别；
  3. 不同输出域的函数依赖判据（同 X 不同 Y 的数值反例）；
  4. 八宫环 Z8 与九宫 Z9 的二阶元差异；
  5. 28/28 的覆盖口径（28 个值检查 vs 10 个规则族）；
  6. 寄宫能否由算子派生。

只做形式审计；不判吉凶，不重定义原典。
输出：research/dgg_audit_20261204.json
"""

import json
import os
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "dgg_audit_20261204.json")

B = list("子丑寅卯辰巳午未申酉戌亥")
IDX = {b: i for i, b in enumerate(B)}
STEMS = list("甲乙丙丁戊己庚辛壬癸")

JIGONG = {"甲": "寅", "乙": "辰", "丙": "巳", "丁": "未", "戊": "巳",
          "己": "未", "庚": "申", "辛": "戌", "壬": "亥", "癸": "丑"}

# 六合：R(b)=1-b
LIUHE = {b: B[(1 - IDX[b]) % 12] for b in B}

# 三合：T_4 的轨道
def T(k):
    return {b: B[(IDX[b] + k) % 12] for b in B}


def R(c):
    return {b: B[(c - IDX[b]) % 12] for b in B}


SANHE = {}
for b in B:
    orbit = {b, B[(IDX[b] + 4) % 12], B[(IDX[b] + 8) % 12]}
    key = tuple(sorted(orbit))
    SANHE[key] = sorted(orbit)


def perm_cycle_type(p):
    seen = set()
    cycles = []
    for b in list(p.keys()):
        if b in seen:
            continue
        cyc = []
        q = b
        while q not in seen:
            seen.add(q)
            cyc.append(q)
            q = p[q]
        cycles.append(cyc)
    return sorted((len(c) for c in cycles), reverse=True), cycles


def compose(p, q):
    return {b: p[q[b]] for b in B}


def group_closure(gens):
    ident = {b: b for b in B}
    seen = {tuple(ident[b] for b in B)}
    frontier = [ident]
    while frontier:
        x = frontier.pop()
        for g in gens:
            y = compose(g, x)
            key = tuple(y[b] for b in B)
            if key not in seen:
                seen.add(key)
                frontier.append(y)
    return len(seen)


T1 = T(1)
R1 = R(1)
D12_ORDER = group_closure([T1, R1])

# 冲/三合/六合是否 T 的幂或 R
POWERS = {k: T(k) for k in range(12)}
CHONG = T(6)
LIUHE_EQ_T = [k for k in range(12) if LIUHE == POWERS[k]]
LIUHE_EQ_R = [c for c in range(12) if LIUHE == R(c)]
# R1 与 T6 的轮换型
R1_TYPE, R1_CYCLES = perm_cycle_type(LIUHE)
T6_TYPE, T6_CYCLES = perm_cycle_type(CHONG)
# 固定点
R1_FIX = [b for b in B if LIUHE[b] == b]
T6_FIX = [b for b in B if CHONG[b] == b]

# 八宫环 / 九宫二阶元
RING = [1, 8, 3, 4, 9, 2, 7, 6]
ROT = {RING[i]: RING[(i + 1) % 8] for i in range(8)}
ROT[5] = 5
FLY = {i: (i % 9) + 1 for i in range(1, 10)}


def power_map(p, k, domain):
    out = {x: x for x in domain}
    for _ in range(k):
        out = {x: p[out[x]] for x in domain}
    return out


Z8_POWERS = []
for k in range(8):
    pk = power_map(ROT, k, range(1, 10))
    Z8_POWERS.append({"k": k, "fixed": [x for x in range(1, 10) if pk[x] == x],
                      "cycle_type": perm_cycle_type(pk)[0]})
Z9_POWERS = []
for k in range(9):
    pk = power_map(FLY, k, range(1, 10))
    Z9_POWERS.append({"k": k, "fixed": [x for x in range(1, 10) if pk[x] == x],
                      "cycle_type": perm_cycle_type(pk)[0]})

# 九宫几何对冲（不是 Z9 平移）：1-9,2-8,3-7,4-6,5-5
GEO_OPPOSITE = {1: 9, 2: 8, 3: 7, 4: 6, 5: 5, 6: 4, 7: 3, 8: 2, 9: 1}
GEO_TYPE, GEO_CYCLES = perm_cycle_type(GEO_OPPOSITE)
GEO_FIX = [x for x in range(1, 10) if GEO_OPPOSITE[x] == x]
GEO_IS_FLY_POWER = [k for k in range(9)
                    if power_map(FLY, k, range(1, 10)) == GEO_OPPOSITE]

# 寄宫是否仿射
JG = {s: IDX[b] for s, b in JIGONG.items()}
JG_AFFINE = []
for a in range(12):
    for c in range(12):
        if all((a * i + c) % 12 == JG[s] for i, s in enumerate(STEMS)):
            JG_AFFINE.append({"a": a, "c": c})
JG_IMAGE = sorted(JG.values())
JG_EXCLUDED = sorted(set(range(12)) - set(JG.values()))

# 28/28 口径
ZJ = json.load(open(os.path.join(ROOT, "research", "zeri_xieji_20261203.json"),
                    encoding="utf-8"))
FAMILIES = Counter()
for c in ZJ["checks"]:
    name = c["name"].split("·")[0].split(" ")[0]
    FAMILIES[name] += 1

# 六壬/奇门输出依赖反例
LN = json.load(open(os.path.join(ROOT, "research", "liuren_nine_20261203.json"),
                    encoding="utf-8"))
QP = json.load(open(os.path.join(ROOT, "research", "qimen_patterns_20261203.json"),
                    encoding="utf-8"))

# 取甲子日 d=1 的六壬三传
row = next(r for r in LN["rows"] if r["day"] == "甲子" and r["d"] == 1)
LIUREN_SANC = "".join(row["sanc"]) if row["sanc"] else None

# 奇门门迫表：i=0..9
MENPO = {x["door_k"]: bool(x["menpo"]) for x in QP["menpo_table"]}
# 同一 (日,d) 下 12 个时支；六壬三传恒定，奇门门迫随 i 变
DEPENDENCY = []
for t in range(10):
    # 甲子旬：时干=甲乙...癸，i=t（0..9）
    i = t
    DEPENDENCY.append({
        "hour_branch": B[t],
        "liuren_sanc": LIUREN_SANC,
        "qimen_menpo_at_i": MENPO[i],
        "i": i,
    })
LIUREN_X_VALUES = {x["liuren_sanc"] for x in DEPENDENCY}
MENPO_Y_VALUES = {x["qimen_menpo_at_i"] for x in DEPENDENCY}
LIUREN_IS_FUNCTION_OF_MENPO = len(MENPO_Y_VALUES) > 0 and all(
    len({x["liuren_sanc"] for x in DEPENDENCY if x["qimen_menpo_at_i"] == y}) == 1
    for y in MENPO_Y_VALUES)
MENPO_IS_FUNCTION_OF_LIUREN = len(LIUREN_X_VALUES) == 1 and len(MENPO_Y_VALUES) == 1

# 六合伙伴：固定 d/日，月建变化 → 六合变，六壬三传不变
LIUHE_DEP = []
for m in range(12):
    LIUHE_DEP.append({"month": B[m], "liuhe_partner": LIUHE[B[m]],
                      "liuren_sanc": LIUREN_SANC})
LIUHE_Y_VALUES = {x["liuhe_partner"] for x in LIUHE_DEP}
LIUHE_IS_FUNCTION_OF_LIUREN = len(LIUREN_X_VALUES) == 1 and len(LIUHE_Y_VALUES) == 1

payload = {
    "meta": {
        "date": "2026-12-04",
        "scope": "DGG P-DGG1–4 的形式审计；不判吉凶，不重定义原典。",
        "note": "28/28 是 28 个值检查，不等于 28 条独立神煞规则；本审计按规则族分组。",
    },
    "branch_operators": {
        "T1": "b->b+1",
        "R1": "b->1-b（六合）",
        "generated_group": "D12",
        "group_order": D12_ORDER,
        "powers": {str(k): "b->b+%d" % k for k in range(12)},
        "sanhe_orbits": [v for v in SANHE.values()],
        "chong": "T6",
        "liuhe": "R1",
        "liuhe_is_translation_power": LIUHE_EQ_T,
        "liuhe_is_reflection": LIUHE_EQ_R,
        "R1_cycle_type": R1_TYPE,
        "T6_cycle_type": T6_TYPE,
        "R1_fixed": R1_FIX,
        "T6_fixed": T6_FIX,
        "conclusion": "三合/冲/长生是 T1 的幂或轨道；六合是反射 R1，不是 T 的幂。{T1,R1} 已生成 D12；DGG 的五算子集在该层冗余。",
    },
    "order2": {
        "Z8_powers": Z8_POWERS,
        "Z9_powers": Z9_POWERS,
        "Z9_has_nontrivial_order2": any(x["cycle_type"] == [2, 2, 2, 2, 1]
                                        for x in Z9_POWERS if x["k"] != 0),
        "geometric_opposite": GEO_OPPOSITE,
        "geometric_opposite_cycle_type": GEO_TYPE,
        "geometric_opposite_fixed": GEO_FIX,
        "geometric_opposite_is_Z9_translation_power": GEO_IS_FLY_POWER,
        "conclusion": "Z8 有唯一非平凡二阶元（旋转4步）；Z9 无二阶元。九宫几何对冲是反射（固定中5），不是 Z9 平移。故 P-DGG4 的‘反吟=平移群二阶元’只在八宫环成立，飞宫侧不成立。",
    },
    "jigong": {
        "map": JIGONG,
        "image": JG_IMAGE,
        "excluded": JG_EXCLUDED,
        "affine_fits": JG_AFFINE,
        "conclusion": "六壬寄宫不是仿射映射（12×12 仿射候选中 0 个匹配），且排除四正；它是额外配属，支持 P-DGG3。",
    },
    "pdgg1": {
        "checks_total": ZJ["summary"]["checks_total"],
        "checks_ok": ZJ["summary"]["checks_ok"],
        "families": dict(FAMILIES),
        "families_count": len(FAMILIES),
        "conclusion": "28/28 是 10 个规则族的 28 个值检查，不是 28 条独立规则；P-DGG1 的‘年神/月神均可’未被穷举。蚕命历注表与五行派生 10/12 不符（原书自陈‘恐有悞’），是‘同书内 f 固定’的反例。",
    },
    "pdgg2": {
        "liuren_sanc_example": LIUREN_SANC,
        "dependency_rows": DEPENDENCY,
        "liuren_x_values": sorted(LIUREN_X_VALUES),
        "menpo_y_values": sorted(MENPO_Y_VALUES),
        "menpo_is_function_of_liuren": MENPO_IS_FUNCTION_OF_LIUREN,
        "liuren_is_function_of_menpo": LIUREN_IS_FUNCTION_OF_MENPO,
        "liuhe_rows": LIUHE_DEP,
        "liuhe_is_function_of_liuren": LIUHE_IS_FUNCTION_OF_LIUREN,
        "criterion": "Y=f(X) 当且仅当每个 X 纤维内 Y 只有一值。本例同一 (日,d) 的六壬三传恒定，而奇门门迫随 i 变、六合随月建变，故二者不是六壬三传的函数；反向亦不成立。",
        "conclusion": "P-DGG2 的‘同一 shift 决定三体系输出’不成立：六壬用 d=将-时；奇门值使/门迫用局+旬+时支；择日六合用月建。共享的只是天盘平移子算子，不是完整输出映射。",
    },
    "pdgg4": {
        "liuren_fuyin": "T0（恒等）",
        "liuren_fanyin": "T6（Z12 唯一非平凡二阶平移）",
        "liuhe": "R1（反射，不是 T6）",
        "qimen_zhuanpan": "Z8 旋转0/4；反吟是旋转4步",
        "qimen_feigong": "Z9 无二阶元；几何对冲是反射",
        "baojian_fuyin_note": "《宝鉴》另排除甲时，故‘伏吟=恒等’是机械口径，不是唯一 doctrinally 口径。",
        "conclusion": "P-DGG4 在六壬 Z12 成立；在奇门只对八宫转盘成立，对九宫飞宫不成立；六合不是平移二阶元。",
    },
    "conclusions": [
        "分支层最小生成集可降为 {T1,R1}（D12），三合/冲/长生为派生；五合/寄宫是跨域或额外配属，不在同一层。",
        "六合 R1 是反射，不是月将平移的特例；它与冲 T6 同为对合但属于 D12 的不同共轭类。",
        "Z8 有二阶旋转，Z9 没有；九宫几何对冲是反射。P-DGG4 的‘反吟=二阶元’不能跨 8/9 宫统一。",
        "P-DGG1 未穷举；28/28 只是 10 族的值检查，蚕命历注反例削弱‘同书固定 f’。",
        "P-DGG2 的跨体系输出函数依赖不成立；共享天盘平移不等于共享输出。",
        "P-DGG3 支持：寄宫非仿射、排除四正，是额外约定。",
    ],
}

if __name__ == "__main__":
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=list)
    print("D12 order", D12_ORDER, "R1 type", R1_TYPE, "T6 type", T6_TYPE)
    print("liuhe is T power", LIUHE_EQ_T, "R", LIUHE_EQ_R)
    print("Z8 powers", Z8_POWERS)
    print("Z9 powers", Z9_POWERS)
    print("geo opposite", GEO_TYPE, GEO_FIX, "is fly power", GEO_IS_FLY_POWER)
    print("jigong affine fits", JG_AFFINE, "excluded", JG_EXCLUDED)
    print("families", dict(FAMILIES))
    print("dependency", LIUREN_X_VALUES, MENPO_Y_VALUES,
          "menpo func", MENPO_IS_FUNCTION_OF_LIUREN,
          "liuren func", LIUREN_IS_FUNCTION_OF_MENPO,
          "liuhe func", LIUHE_IS_FUNCTION_OF_LIUREN)
    print("wrote", OUT)
