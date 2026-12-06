# -*- coding: utf-8 -*-
"""禹须臾行日：原始释文、任攀校读、数学候选模型（2026-12-07，批次 r6）

资料：
- 任攀《放馬灘簡〈禹須臾行日〉研讀》 https://www.fdgwz.org.cn/Web/Show/982
- 任攀《讀〈天水放馬灘秦簡〉劄記一則》 https://www.fdgwz.org.cn/Web/Show/944
- 贾海燕、王秦江《“月相四分”新证》 https://m.fx361.com/news/2022/0804/16472853.html

三层：
1) RAW：放马滩甲种原始释文（保留异常/缺字）；
2) CORRECTED：任攀校读后的 5 段表（120 单元）；
3) MODEL：ChatGPT 候选 q(d)=floor((2d+8)/15) mod4；dir=(q-t) mod4。

不把数学复现当择吉有效；不把校读表当原始独立数据。
"""
import json
import math
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "yuxuyu_20261207.json")

W, S, E, N = "西", "南", "東", "北"
CODE = {W: 0, S: 1, E: 2, N: 3}
DECODE = {v: k for k, v in CODE.items()}
NAMES = ["旦", "日中", "昏", "中夜"]

# 放马滩甲种原始释文（异文/缺字保留；None=缺）
RAW = {
    1: [W, N, E, S], 2: [W, N, E, S], 3: [W, N, E, S],
    4: [W, S, N, E],  # 原：旦西、日中南、昏北、中夜東；任校：南、西
    5: [S, W, N, E], 6: [S, W, N, E],
    7: [S, W, N, S], 8: [S, W, N, S], 9: [S, W, N, S], 10: [S, W, N, S],  # 中夜南→東
    11: [E, S, N, N],  # 昏北→西
    12: [E, S, W, N], 13: [E, S, W, N], 14: [E, S, W, N], 15: [E, S, W, N],
    16: [E, S, W, N], 17: [E, S, W, N], 18: [E, S, W, N],
    19: [N, None, S, W],  # 日中缺；任校补東
    20: [N, E, S, W], 21: [N, E, S, W], 22: [N, E, S, W], 23: [N, E, S, W],
    24: [N, E, S, W], 25: [N, E, S, W],
    26: [W, N, E, S], 27: [W, N, E, S], 28: [W, N, E, S], 29: [W, N, E, S], 30: [W, N, E, S],
}

# 任攀校读后的 5 段表
CORRECTED = {}
for d in range(1, 31):
    if 1 <= d <= 3:
        CORRECTED[d] = [W, N, E, S]
    elif 4 <= d <= 10:
        CORRECTED[d] = [S, W, N, E]
    elif 11 <= d <= 18:
        CORRECTED[d] = [E, S, W, N]
    elif 19 <= d <= 25:
        CORRECTED[d] = [N, E, S, W]
    else:
        CORRECTED[d] = [W, N, E, S]

# 孔家坡：分段与独立性标记
KONG = [
    {"days": "1-3", "cells": 12, "independent": True, "note": "159壹 明确"},
    {"days": "4", "cells": 4, "independent": False, "note": "160壹 残；整理者据放马滩补，可靠性低"},
    {"days": "4-10", "cells": 28, "independent": True, "note": "161壹 明确（四日并入）"},
    {"days": "11-18", "cells": 32, "independent": True, "note": "162/163 明确"},
    {"days": "19-25", "cells": 28, "independent": True, "note": "164/165 明确"},
    {"days": "26-30", "cells": 20, "independent": True, "note": "166/167 明确"},
]


def q(d):
    return ((2 * d + 8) // 15) % 4


def model(d, t):
    return DECODE[(q(d) - t) % 4]


def compare(a, b):
    match = mismatch = missing = 0
    diffs = []
    for d in range(1, 31):
        for t in range(4):
            x, y = a[d][t], b[d][t]
            if x is None:
                missing += 1
                continue
            if x == y:
                match += 1
            else:
                mismatch += 1
                diffs.append({"day": d, "slot": NAMES[t], "raw": x, "target": y})
    return {"match": match, "mismatch": mismatch, "missing": missing,
            "n": match + mismatch, "diffs": diffs}


def search_affine(max_c=40, max_a=12):
    """搜索 q=floor((a*d+b)/c) mod4 对校读表的精确拟合；返回最简候选。"""
    hits = []
    for c in range(1, max_c + 1):
        for a in range(1, max_a + 1):
            for b in range(0, c):
                ok = True
                for d in range(1, 31):
                    if ((a * d + b) // c) % 4 != q(d):
                        ok = False
                        break
                if ok:
                    hits.append({"a": a, "b": b, "c": c, "form": f"floor(({a}d+{b})/{c}) mod4"})
    # 约分后去重，保留最小 c
    uniq = {}
    for h in hits:
        g = math.gcd(math.gcd(h["a"], h["b"]), h["c"])
        key = (h["a"] // g, h["b"] // g, h["c"] // g)
        if key not in uniq or h["c"] < uniq[key]["c"]:
            uniq[key] = h
    return sorted(uniq.values(), key=lambda x: (x["c"], x["a"], x["b"]))


def main():
    raw_vs_corr = compare(RAW, CORRECTED)
    corr_vs_model = compare(CORRECTED, {d: [model(d, t) for t in range(4)] for d in range(1, 31)})
    raw_vs_model = compare(RAW, {d: [model(d, t) for t in range(4)] for d in range(1, 31)})
    aff = search_affine()
    # 块长度与 7/8
    blocks = [3, 7, 8, 7, 5]
    merged = [blocks[0] + blocks[-1]] + blocks[1:-1]
    # 29 日假设
    small = []
    for d in range(1, 30):
        small.append({"day": d, "q": q(d), "dirs": [model(d, t) for t in range(4)]})
    # 对照 30 日
    out = {
        "meta": {"date": "2026-12-07", "batch": "20261207_r6",
                 "source": "任攀 2009（982/944）；贾海燕、王秦江 2022",
                 "scope": "禹须臾行日三层数据与候选生成模型；不推出择吉有效性。",
                 "warning": "RAW 为放马滩甲种释文，异文/缺字保留；CORRECTED 为任攀校读；MODEL 为候选数学表达，不是古人实际算法。"},
        "layers": {"raw": {str(d): RAW[d] for d in RAW},
                   "corrected": {str(d): CORRECTED[d] for d in CORRECTED},
                   "model": {str(d): [model(d, t) for t in range(4)] for d in range(1, 31)}},
        "formula": {"encoding": "西=0, 南=1, 东=2, 北=3",
                    "q": "floor((2d+8)/15) mod4",
                    "direction": "dir(d,t)=(q(d)-t) mod4; t=0旦,1日中,2昏,3中夜",
                    "equivalent": "floor((d+4)/7.5) mod4：7.5 日=30/4 的理想月相四分"},
        "comparisons": {"raw_vs_corrected": raw_vs_corr,
                        "corrected_vs_model": corr_vs_model,
                        "raw_vs_model": raw_vs_model},
        "affine_search": aff[:20],
        "blocks": {"lengths": blocks, "merged_first_last": merged,
                   "note": "3/7/8/7/5；首尾合并为 8/7/8/7；7/8 是 30/4=7.5 的整数化。"},
        "kongjiabo": KONG,
        "small_month_29": {"n": len(small), "last_block": "26-29（4日）", "note": "原表只到30日；29日小月按同一公式外推，未见于原文，属假设。"},
        "findings": [
            "校读表 120/120 可由 q(d)=floor((2d+8)/15) mod4、dir=(q−t) mod4 生成。",
            "原始释文与校读表有若干差异：4日两格、7–10日中夜、11日昏、19日缺字；这些是校读/残字问题，不是公式覆盖。",
            "公式等价于 floor((d+4)/7.5) mod4：30/4=7.5 的理想四分；7/8 交替是 7.5 的整数化。",
            "块长 3/7/8/7/5；首尾合并 8/7/8/7。3 日首块是上一周期尾部；+4 日相位接近半季（3.75），与“吉向与月出没相对”假说相容，但未证明。",
            "实际月球方位随纬度/季节变化，不能精确生成固定的 30 日表；该表更像理想月相/式盘模型，而非精密天文历表。",
            "孔家坡 160（4日）为据放马滩补写，不能算独立互证；其余分段大体独立。",
            "公式成功复现方向表，不等于择吉有效；只说明表可由简单周期生成。"
        ]
    }
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("raw_vs_corr", raw_vs_corr["match"], raw_vs_corr["mismatch"], raw_vs_corr["missing"])
    print("corr_vs_model", corr_vs_model["match"], corr_vs_model["mismatch"], corr_vs_model["missing"])
    print("raw_vs_model", raw_vs_model["match"], raw_vs_model["mismatch"], raw_vs_model["missing"])
    print("affine", aff[:10])
    print("blocks", merged)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
