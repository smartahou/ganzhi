# -*- coding: utf-8 -*-
"""
奇门基础规则的数学表示 · 2026-12-03

只做形式化与有限枚举；区分：
  1. 九宫与两种置换作用（飞宫 Z9 平移 / 转盘 八宫旋转）；
  2. 地盘三奇六仪的生成（阴阳遁 × 局数）；
  3. 九星八门、值符值使（旬首宫 -> 星/门）；
  4. 节气三元定局表的结构（不是重新制定局法）；
  5. 起局方法的等价/非等价。

原典入口：research/原典库/奇门_烟波钓叟歌_维基文库.txt
不判吉凶，不把通行表当已核原刻，不混用飞宫/转盘规则。
输出：research/qimen_basis_20261203.json
"""

import json
import os
from collections import defaultdict, deque

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "qimen_basis_20261203.json")

PALACE_NAME = {1: "坎", 2: "坤", 3: "震", 4: "巽", 5: "中",
               6: "乾", 7: "兑", 8: "艮", 9: "离"}

# 洛书九宫（上行 4 9 2 / 中行 3 5 7 / 下行 8 1 6）
GRID = [[4, 9, 2], [3, 5, 7], [8, 1, 6]]

# 飞宫：宫号 +1 (mod 9)，9->1；这是一个 9-循环
FLY = {i: (i % 9) + 1 for i in range(1, 10)}
INV_FLY = {v: k for k, v in FLY.items()}

# 转盘：八宫环（几何顺时针，自坎起）：1 坎 -> 8 艮 -> 3 震 -> 4 巽
#       -> 9 离 -> 2 坤 -> 7 兑 -> 6 乾 -> 1；中宫 5 固定
RING = [1, 8, 3, 4, 9, 2, 7, 6]
ROT = {RING[i]: RING[(i + 1) % 8] for i in range(8)}
ROT[5] = 5

# 地盘固定星/门（星按宫号；门无中宫）
STAR = {1: "天蓬", 2: "天芮", 3: "天冲", 4: "天辅", 5: "天禽",
        6: "天心", 7: "天柱", 8: "天任", 9: "天英"}
DOOR = {1: "休门", 2: "死门", 3: "伤门", 4: "杜门",
        6: "开门", 7: "惊门", 8: "生门", 9: "景门"}

# 六仪三奇布宫顺序（阳遁顺布；阴遁逆布）
SEQ = list("戊己庚辛壬癸丁丙乙")

# 六旬：旬首 -> 六仪
XUN = [("甲子", "戊"), ("甲戌", "己"), ("甲申", "庚"),
       ("甲午", "辛"), ("甲辰", "壬"), ("甲寅", "癸")]

# 通行二十四节气三元定局表（上/中/下元）
TERMS_YANG = [
    ("冬至", (1, 7, 4)), ("小寒", (2, 8, 5)), ("大寒", (3, 9, 6)),
    ("立春", (8, 5, 2)), ("雨水", (9, 3, 6)), ("惊蛰", (1, 7, 4)),
    ("春分", (3, 9, 6)), ("清明", (4, 1, 7)), ("谷雨", (5, 2, 8)),
    ("立夏", (4, 1, 7)), ("小满", (5, 2, 8)), ("芒种", (6, 3, 9)),
]
TERMS_YIN = [
    ("夏至", (9, 3, 6)), ("小暑", (8, 2, 5)), ("大暑", (7, 1, 4)),
    ("立秋", (2, 5, 8)), ("处暑", (1, 4, 7)), ("白露", (9, 3, 6)),
    ("秋分", (7, 1, 4)), ("寒露", (6, 9, 3)), ("霜降", (5, 8, 2)),
    ("立冬", (6, 9, 3)), ("小雪", (5, 8, 2)), ("大雪", (4, 7, 1)),
]


def power_perm(perm, k):
    """perm^k，作为 1..9 -> 1..9 的映射。"""
    out = {p: p for p in range(1, 10)}
    for _ in range(k):
        out = {p: perm[out[p]] for p in range(1, 10)}
    return out


def cycle_type(perm):
    seen = set()
    cycles = []
    for p in range(1, 10):
        if p in seen:
            continue
        cyc = []
        q = p
        while q not in seen:
            seen.add(q)
            cyc.append(q)
            q = perm[q]
        cycles.append(cyc)
    return sorted((len(c) for c in cycles), reverse=True), cycles


def perm_from_map(m):
    return tuple(m[p] for p in range(1, 10))


def compose(a, b):
    """(a∘b)(p)=a[b[p]]，元组表示（索引 0..8 对应宫 1..9）。"""
    return tuple(a[b[p - 1] - 1] for p in range(1, 10))


def closure_order(gens, cap=400000):
    ident = tuple(range(1, 10))
    seen = {ident}
    q = deque([ident])
    while q:
        x = q.popleft()
        for g in gens:
            y = compose(g, x)
            if y not in seen:
                seen.add(y)
                if len(seen) > cap:
                    return len(seen), True
                q.append(y)
    return len(seen), False


# ---------------------------------------------------------------------------
# 1. 九宫两种作用：飞宫 vs 转盘
# ---------------------------------------------------------------------------
def fixed_points(perm):
    return [p for p in range(1, 10) if perm[p] == p]


FLY_TYPE, FLY_CYCLES = cycle_type(FLY)
ROT_TYPE, ROT_CYCLES = cycle_type(ROT)
assert FLY_TYPE == [9]
assert ROT_TYPE == [8, 1]
assert ROT[5] == 5

POWERS = []
for k in range(1, 8):  # 转盘阶为 8，k=8 是恒等；比较非零幂 1..7
    fk = power_perm(FLY, k)
    rk = power_perm(ROT, k)
    POWERS.append({
        "k": k,
        "fly_cycle_type": cycle_type(fk)[0],
        "rot_cycle_type": cycle_type(rk)[0],
        "fly_fixed": fixed_points(fk),
        "rot_fixed": fixed_points(rk),
        "same_permutation": perm_from_map(fk) == perm_from_map(rk),
    })
assert not any(x["same_permutation"] for x in POWERS)
# 关键不变量：飞宫任意非零幂无不动宫；转盘任意非零幂固定中宫 5
assert all(len(x["fly_fixed"]) == 0 for x in POWERS)
assert all(x["rot_fixed"] == [5] for x in POWERS)

GEN_ORDER, GEN_CAPPED = closure_order([perm_from_map(FLY), perm_from_map(ROT)])

P_Q1 = {
    "statement": "飞宫（宫号 +k mod 9）与转盘（八宫环旋转、中宫固定）不是同一置换，也不在任何宫号重标下共轭。",
    "proof": "飞宫任意非零幂无不动宫：F^k(p)=p ⇔ k≡0 (mod 9)，故 k=1..8 无解；转盘任意非零幂固定中宫 5（R 在其余八宫上是 8-循环）。共轭保持不动点数目，故 F^k 与 R^m 对任意非零 k,m 都不共轭。",
    "scope": "只要飞宫按九宫数字平移、转盘按八宫环旋转；寄宫约定只改中宫处理，不改‘飞宫无不动宫、转盘固定中宫’这一对比。",
    "not_claimed": "不判断哪一派更古或更正确；只证明二者不能互相重标。",
}

# ---------------------------------------------------------------------------
# 2. 地盘三奇六仪
# ---------------------------------------------------------------------------
def layout(dun, ju):
    """返回 stem -> palace。阳遁顺布，阴遁逆布。"""
    assert dun in ("阳", "阴") and 1 <= ju <= 9
    pos = {}
    p = ju
    for s in SEQ:
        pos[s] = p
        p = FLY[p] if dun == "阳" else INV_FLY[p]
    return pos


LAYOUTS = {}
for dun in ("阳", "阴"):
    for ju in range(1, 10):
        LAYOUTS[(dun, ju)] = layout(dun, ju)

LAYOUT_ROWS = []
for (dun, ju), pos in LAYOUTS.items():
    LAYOUT_ROWS.append({
        "dun": dun, "ju": ju,
        "stem_to_palace": pos,
        "palace_to_stem": {str(p): s for s, p in pos.items()},
        "wu_palace": pos["戊"],
    })

# 18 局互异
SIGS = {tuple(pos[s] for s in SEQ) for pos in LAYOUTS.values()}
assert len(SIGS) == 18

# 由布局反推 (遁, 局)
def decode_layout(pos):
    ju = pos["戊"]
    dun = "阳" if pos["己"] == FLY[ju] else "阴"
    assert pos["己"] == (FLY[ju] if dun == "阳" else INV_FLY[ju])
    return dun, ju


DECODED = {decode_layout(pos) for pos in LAYOUTS.values()}
assert DECODED == set(LAYOUTS)

# 阴 n 是阳 n 关于 n 的反射（沿飞宫序列反向）
REFLECTION_OK = 0
for ju in range(1, 10):
    y = LAYOUTS[("阳", ju)]
    yy = LAYOUTS[("阴", ju)]
    # 对每个 stem：阳位置 p=FLY^k(ju)，阴位置应为 INV^k(ju)
    ok = True
    for s in SEQ:
        p = y[s]
        q = yy[s]
        # 从 p 沿 INV 到 ju 的步数 k
        k = 0
        t = p
        while t != ju:
            t = INV_FLY[t]
            k += 1
        expect = ju
        for _ in range(k):
            expect = INV_FLY[expect]
        if expect != q:
            ok = False
    if ok:
        REFLECTION_OK += 1
assert REFLECTION_OK == 9

# 已知标准盘核对
assert LAYOUTS[("阳", 1)]["戊"] == 1 and LAYOUTS[("阳", 1)]["乙"] == 9
assert LAYOUTS[("阴", 9)]["戊"] == 9 and LAYOUTS[("阴", 9)]["乙"] == 1

# 六仪在 18 盘中每个宫出现次数
YI_COUNTS = {}
for yi in "戊己庚辛壬癸":
    c = defaultdict(int)
    for pos in LAYOUTS.values():
        c[pos[yi]] += 1
    YI_COUNTS[yi] = dict(sorted(c.items()))
    assert all(v == 2 for v in c.values())

# ---------------------------------------------------------------------------
# 3. 九星八门、值符值使
# ---------------------------------------------------------------------------
FU_SHI = []
for (dun, ju), pos in LAYOUTS.items():
    for xun_name, yi in XUN:
        pal = pos[yi]
        FU_SHI.append({
            "dun": dun, "ju": ju, "xun": xun_name, "yi": yi,
            "xun_palace": pal, "palace_name": PALACE_NAME[pal],
            "zhifu_star": STAR[pal],
            "zhishi_door": DOOR.get(pal),
            "door_defined": pal in DOOR,
        })

assert len(FU_SHI) == 18 * 6 == 108
CENTER_CASES = [r for r in FU_SHI if r["xun_palace"] == 5]
assert len(CENTER_CASES) == 12  # 每个旬 2 盘落中

OUTPUT_GROUPS = defaultdict(list)
for r in FU_SHI:
    OUTPUT_GROUPS[(r["zhifu_star"], r["zhishi_door"])].append(r)
assert len(OUTPUT_GROUPS) == 9
assert all(len(v) == 12 for v in OUTPUT_GROUPS.values())

# 每盘六旬首宫互异
for (dun, ju), pos in LAYOUTS.items():
    pals = [pos[yi] for _, yi in XUN]
    assert len(set(pals)) == 6

# 时支步进：飞宫（九宫，含中）vs 转盘（八宫环，不含中）
def step_ring(p, k):
    q = p
    for _ in range(k):
        q = ROT[q]
    return q


STEP_COMPARE = []
for start in range(1, 10):
    for k in range(1, 10):
        f = start
        for _ in range(k):
            f = FLY[f]
        r = step_ring(start, k)
        STEP_COMPARE.append({"start": start, "k": k, "fly": f, "ring": r,
                             "same": f == r})
STEP_DIFF = sum(1 for x in STEP_COMPARE if not x["same"])
assert STEP_DIFF > 0

P_Q2 = {
    "statement": "仅凭值符星名+值使门名，不能反推遁/局/旬；它只确定旬首宫。",
    "counts": {
        "inputs": len(FU_SHI),
        "distinct_output_pairs": len(OUTPUT_GROUPS),
        "fiber_size": 12,
        "center_cases": len(CENTER_CASES),
    },
    "reason": "值符星=旬首宫地盘星，值使门=旬首宫地盘门；二者都是旬首宫的函数，与遁/局/旬的具体来源无关。每个旬首宫对应 9 个星门对之一，108 个输入均分到 9 个输出，每类 12 个。",
    "scope": "仅指'星名+门名'这一对观测；完整天地盘布局当然携带更多信息。",
}

# ---------------------------------------------------------------------------
# 4. 节气三元定局表的结构
# ---------------------------------------------------------------------------
def table_stats(rows, dun):
    triples = [t for _, t in rows]
    assert all(len(set(t)) == 3 for t in triples)
    assert all(len({x % 3 for x in t}) == 1 for t in triples)
    counts = defaultdict(int)
    for t in triples:
        for x in t:
            counts[x] += 1
    assert all(counts[j] == 4 for j in range(1, 10))
    steps = defaultdict(int)
    for t in triples:
        steps[((t[1] - t[0]) % 9, (t[2] - t[1]) % 9)] += 1
    return {
        "dun": dun,
        "n_terms": len(rows),
        "n_yuan": len(triples) * 3,
        "all_triples_distinct": True,
        "all_same_mod3": True,
        "ju_counts": dict(sorted(counts.items())),
        "step_patterns": {f"{a},{b}": n for (a, b), n in sorted(steps.items())},
        "cosets": sorted({tuple(sorted(t)) for t in triples}),
    }


YANG_STATS = table_stats(TERMS_YANG, "阳")
YIN_STATS = table_stats(TERMS_YIN, "阴")

# 阴阳互补：集合 12/12；有序三元组 11/12（雨水/处暑中下元互换）
COMPLEMENT = []
for (ty, a), (ti, b) in zip(TERMS_YANG, TERMS_YIN):
    comp = tuple((10 - x) if x != 5 else 5 for x in a)
    COMPLEMENT.append({
        "yang_term": ty, "yin_term": ti,
        "yang_triple": a, "yin_triple": b,
        "complement_triple": comp,
        "set_equal": set(comp) == set(b),
        "order_equal": comp == b,
    })
assert all(c["set_equal"] for c in COMPLEMENT)
assert sum(1 for c in COMPLEMENT if c["order_equal"]) == 11
EXCEPTIONS = [c for c in COMPLEMENT if not c["order_equal"]]
assert len(EXCEPTIONS) == 1 and EXCEPTIONS[0]["yang_term"] == "雨水"

# 超神接气：节气周期 vs 三元周期
TROPICAL_YEAR = 365.2422
YUAN_DAYS = 5
TERM_YUAN_DAYS = 3 * YUAN_DAYS
IDEAL_YEAR = 24 * TERM_YUAN_DAYS
DRIFT = TROPICAL_YEAR - IDEAL_YEAR
YUAN_PER_YEAR = DRIFT / TERM_YUAN_DAYS
LEAP_INTERVAL = 1 / YUAN_PER_YEAR

P_Q3 = {
    "statement": "通行定局表中，每个节气的上/中/下三元局数构成 {0,3,6} 在 Z9 中的一个陪集；即三局数模 3 同余。故局数 mod 3 只由节气决定，元只在同一陪集内选元素。",
    "yang": YANG_STATS,
    "yin": YIN_STATS,
    "complement": {
        "ordered_equal": sum(1 for c in COMPLEMENT if c["order_equal"]),
        "set_equal": sum(1 for c in COMPLEMENT if c["set_equal"]),
        "total": len(COMPLEMENT),
        "exception": EXCEPTIONS[0] if EXCEPTIONS else None,
        "note": "阴遁三元局数集合=10 补集，12/12；次序完全一致 11/12，雨水/处暑中元与下元互换。具体是转录差异还是本法，待核。",
    },
    "drift": {
        "tropical_year_days": TROPICAL_YEAR,
        "ideal_72_yuan_days": IDEAL_YEAR,
        "drift_days_per_year": round(DRIFT, 4),
        "extra_yuan_per_year": round(YUAN_PER_YEAR, 4),
        "years_per_extra_yuan": round(LEAP_INTERVAL, 3),
        "note": "24 节气×3 元=72 元=360 日，实际回归年 365.2422 日；每年多出约 5.24 日≈0.35 元，约 2.86 年多一元。接气/超神与置闰是吸收该漂移的传统方法；具体闰法待原典核。",
    },
}

# ---------------------------------------------------------------------------
# 5. 起局方法的等价/非等价（结构层）
# ---------------------------------------------------------------------------
P_Q4 = {
    "fly_vs_rot": "非等价：轮换型 (9) vs (8,1)，见 P-Q1。",
    "yang_vs_yin": "阴遁同局盘=阳遁同局盘沿飞宫序列的反射；两者是反射关系，不是同一盘。",
    "chaibu_vs_zhirun": "在超神/接气边界，两法可给不同元；因同一节气三元局数互异（已验），元不同即局不同。结构性非等价；具体日期例需历算与原法文本，留待复核。",
    "same_time_different_board": [
        "定局法：拆补/置闰在节气与符头不齐时给不同元 -> 不同局。",
        "日界：子初(23:00) vs 子正(00:00)，23:00–24:00 的日干支可不同 -> 不同符头/元。",
        "时区/真太阳时：时辰边界移动 -> 时干/时支不同 -> 值符值使落宫不同。",
        "节气交接时刻：同日可能在交节前后 -> 节气不同 -> 局数陪集不同。",
    ],
    "low_parameter_generation": "地盘 18 盘由 (遁,局) 两个参数生成；星/门顺序固定，值符值使由旬首宫决定；真正需要额外引入的是 24×3 定局表、寄宫约定、八神序等。",
    "must_add": ["24 节气三元定局表", "天禽/中宫寄宫约定", "值使落中时的处理", "八神序与起法", "日界/时区口径"],
}

payload = {
    "meta": {
        "date": "2026-12-03",
        "scope": "形式化九宫/遁/三奇六仪/星门/值符值使/定局表结构；飞宫与转盘分开；不判吉凶，不重定局法。",
        "source": "research/原典库/奇门_烟波钓叟歌_维基文库.txt（歌诀正文，未逐字核刻本）；通行二十四节气三元定局表待核。",
    },
    "palaces": {
        "grid": GRID,
        "names": PALACE_NAME,
        "fly": FLY,
        "ring": RING,
        "rot": ROT,
        "fly_cycle_type": FLY_TYPE,
        "rot_cycle_type": ROT_TYPE,
        "powers": POWERS,
        "generated_group_order": GEN_ORDER,
        "generated_group_capped": GEN_CAPPED,
    },
    "p_q1": P_Q1,
    "layout": {
        "sequence": "".join(SEQ),
        "rows": LAYOUT_ROWS,
        "n_distinct": len(SIGS),
        "decode_ok": True,
        "reflection_ok": REFLECTION_OK,
        "yi_palace_counts": YI_COUNTS,
        "examples": {
            "阳1": LAYOUTS[("阳", 1)],
            "阴9": LAYOUTS[("阴", 9)],
        },
    },
    "fu_shi": {
        "rows": FU_SHI,
        "n_inputs": len(FU_SHI),
        "n_output_pairs": len(OUTPUT_GROUPS),
        "center_cases": len(CENTER_CASES),
        "fiber_size": 12,
        "step_compare_diff": STEP_DIFF,
        "step_compare_total": len(STEP_COMPARE),
        "p_q2": P_Q2,
    },
    "dingju": {
        "yang_terms": TERMS_YANG,
        "yin_terms": TERMS_YIN,
        "yang_stats": YANG_STATS,
        "yin_stats": YIN_STATS,
        "complement": COMPLEMENT,
        "p_q3": P_Q3,
    },
    "methods": P_Q4,
    "conclusions": [
        "飞宫是九宫 9-循环，转盘是八宫 8-循环+中宫固定；任意非零幂轮换型不同，故不共轭、不能互相重标。",
        "地盘三奇六仪由 (遁,局) 唯一生成：18 盘互异，戊位复原局数，己位方向复原遁；阴 n 是阳 n 沿飞宫序列的反射。",
        "值符星/值使门只是旬首宫的函数；108 个 (遁,局,旬) 输入只给 9 个星门对，每类 12 个；仅凭星门名不能反推局。",
        "值使落中 12/108；中宫无门，须寄宫约定，属额外规则。",
        "通行定局表中每个节气的三元局数模 3 同余，构成 {0,3,6} 陪集；局数 mod 3 由节气定，元在陪集内选元素。",
        "每个局数在 36 个阳遁元/36 个阴遁元中各出现 4 次；阴遁三元集合=阳遁的 10 补集（12/12），有序完全一致 11/12，雨水/处暑中下元互换。",
        "24 节气×3 元=72 元=360 日，回归年 365.2422 日，每年漂移约 5.24 日≈0.35 元，约 2.86 年多一元；超神/接气/置闰是吸收漂移的传统方法。",
        "同一时间标签可因定局法、日界、时区/真太阳时、交节时刻而产生不同盘局；这些是结构性原因，不依赖具体吉凶判断。",
        "哪些必须额外引入：24×3 定局表、中宫/天禽寄宫、值使落中处理、八神序、日界/时区口径；哪些由少量规则生成：地盘 18 盘、星门固定序、值符值使的旬首宫映射。",
    ],
}

if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)

    print("fly/rot cycle:", FLY_TYPE, ROT_TYPE, "group order:", GEN_ORDER,
          "capped", GEN_CAPPED)
    print("layouts:", len(SIGS), "reflection", REFLECTION_OK)
    print("fu_shi inputs/outputs/center:", len(FU_SHI), len(OUTPUT_GROUPS),
          len(CENTER_CASES), "fiber", 108 // len(OUTPUT_GROUPS))
    print("step diff:", STEP_DIFF, "/", len(STEP_COMPARE))
    print("yang stats:", YANG_STATS["ju_counts"], YANG_STATS["step_patterns"])
    print("yin stats:", YIN_STATS["ju_counts"], YIN_STATS["step_patterns"])
    print("complement ordered/set:", sum(1 for c in COMPLEMENT if c["order_equal"]),
          "/", sum(1 for c in COMPLEMENT if c["set_equal"]), "/", len(COMPLEMENT))
    print("exception:", EXCEPTIONS)
    print("drift:", round(DRIFT, 4), "days/year; extra yuan/year",
          round(YUAN_PER_YEAR, 4), "years/extra", round(LEAP_INTERVAL, 3))
    print("wrote", OUT)
