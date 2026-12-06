# -*- coding: utf-8 -*-
"""纳音完整推导：大衍公式、增量公式、律音锚点与可区分性（2026-12-07，批次 r8）

真值：research/cross_system_20261203.json 的 nayin.rows（30 对，60 柱）。
公式：
1) 大衍：干支数（甲己9乙庚8丙辛7丁壬6戊癸5；子午9丑未8寅申7卯酉6辰戌5巳亥4）
   两干两支合数，于49内减之，满十去之；1/6水 2/7火 3/8木 4/9金 5/10土；
   “各取所生之五行以为纳音”。
2) 增量：五行序 [金,火,木,水,土]，每对步长 [1,1,2] 循环。

只做公式核验与可区分性；不宣称历史唯一。
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "research", "cross_system_20261203.json")
OUT = os.path.join(ROOT, "research", "nayin_full_20261207.json")

STEM_NUM = {"甲": 9, "乙": 8, "丙": 7, "丁": 6, "戊": 5,
            "己": 9, "庚": 8, "辛": 7, "壬": 6, "癸": 5}
BRANCH_NUM = {"子": 9, "丑": 8, "寅": 7, "卯": 6, "辰": 5, "巳": 4,
              "午": 9, "未": 8, "申": 7, "酉": 6, "戌": 5, "亥": 4}
BASE = {1: "水", 6: "水", 2: "火", 7: "火", 3: "木", 8: "木",
        4: "金", 9: "金", 5: "土", 10: "土"}
SHENG = {"水": "木", "木": "火", "火": "土", "土": "金", "金": "水"}
ORDER = ["金", "火", "木", "水", "土"]
STEPS = [1, 1, 2]
# 淮南子五子日配律（律, 音）
WUZI = [
    ("甲子", "仲吕", "徵", "火", "金"),
    ("丙子", "夹钟", "羽", "水", "水"),
    ("戊子", "黄钟", "宫", "土", "火"),
    ("庚子", "无射", "商", "金", "土"),
    ("壬子", "夷则", "角", "木", "木"),
]


def dayaku(gz):
    s = STEM_NUM[gz[0]] + BRANCH_NUM[gz[1]]
    return s


def dayaku_nayin(pair):
    total = sum(dayaku(x) for x in pair)
    r = (49 - total) % 10
    if r == 0:
        r = 10
    base = BASE[r]
    return SHENG[base], {"sum": total, "r": r, "base": base, "nayin": SHENG[base]}


def increment_nayin(k):
    # cumulative steps for k pairs
    cum = 0
    for i in range(k):
        cum += STEPS[i % 3]
    return ORDER[cum % 5]


def main():
    d = json.load(open(SRC, encoding="utf-8"))
    rows = d["nayin"]["rows"]
    checks = []
    for r in rows:
        pair = r["jiazi"]
        el = r["element"]
        da, detail = dayaku_nayin(pair)
        inc = increment_nayin(r["k"])
        checks.append({"k": r["k"], "pair": pair, "name": r["name"], "element": el,
                       "dayaku": da, "dayaku_ok": da == el,
                       "increment": inc, "increment_ok": inc == el,
                       "detail": detail})
    # 周期
    seq = [increment_nayin(k) for k in range(30)]
    periods = [p for p in range(1, 31) if all(seq[i] == seq[i + p] for i in range(30 - p))]
    # 五子锚点关系
    anchors = []
    for gz, lu, yin, yin_el, ne in WUZI:
        rel = "same" if yin_el == ne else ("音生纳" if SHENG[yin_el] == ne else ("纳生音" if SHENG[ne] == yin_el else "克/其他"))
        anchors.append({"gz": gz, "lu": lu, "yin": yin, "yin_el": yin_el, "nayin": ne, "relation": rel})
    # 仿射（列级）已有 cross_system: 24/60; 这里只引用
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r8",
                 "source": "cross_system_20261203.json 真值 + 《协纪辨方书》纳音起数 + 《淮南子》五子日配律",
                 "scope": "大衍公式/增量公式核验；律音锚点；可区分性。不宣称历史唯一。"},
        "dayaku_formula": {
            "numbers": "甲己9乙庚8丙辛7丁壬6戊癸5；子午9丑未8寅申7卯酉6辰戌5巳亥4",
            "rule": "两干两支合数，49减之，满十去之；1/6水,2/7火,3/8木,4/9金,5/10土；各取所生为纳音。",
            "hits": sum(1 for c in checks if c["dayaku_ok"]), "n": len(checks)
        },
        "increment_formula": {
            "order": ORDER, "steps": STEPS,
            "rule": "第 k 对（甲子=0）累加 [1,1,2] 循环，取 order[cum mod5]。",
            "hits": sum(1 for c in checks if c["increment_ok"]), "n": len(checks),
            "period": periods[0] if periods else None
        },
        "affine_column_reference": {"best_hits": 24, "n": 60, "source": "cross_system_20261203.json nayin.affine_fit"},
        "wuzi_anchors": anchors,
        "anchor_relation_counts": dict(Counter(a["relation"] for a in anchors)),
        "rows": checks,
        "findings": [
            "大衍公式 30/30 对（60/60 柱）精确；纳音是‘余数五行所生’，不是干支本五行相加。",
            "增量公式 [1,1,2] mod5 也 30/30；五行序列周期 15，30 对为两轮。",
            "大衍公式与增量公式在 60 柱上观察等价，但算术结构不同：前者用干支数+49，后者用对序+步长。",
            "列级仿射 mod5 最好仅 24/60；说明纳音不是单干/单支的线性函数，而是对级/60 环属性。",
            "五子日配律与纳音五行无统一关系：same 2、音生纳 0、纳生音 2、克/其他1；不能用五音五行直接推纳音。",
            "律音锚点只给 5 个子日；60 音↔60 甲子的完整对应未在已取原文中，不能补全后称推导。",
            "纳音不同于干/支本五行，是因为它由‘两干两支合数→49余→所生’的对级算术决定；这是第三坐标。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("dayaku", out["dayaku_formula"]["hits"], "/", out["dayaku_formula"]["n"])
    print("increment", out["increment_formula"]["hits"], "/", out["increment_formula"]["n"], "period", out["increment_formula"]["period"])
    print("anchors", out["anchor_relation_counts"])
    for c in checks[:5]:
        print(c["pair"], c["element"], c["dayaku"], c["increment"], c["detail"])
    print("wrote", OUT)


if __name__ == "__main__":
    main()
