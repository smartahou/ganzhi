# -*- coding: utf-8 -*-
"""放马滩《禹须臾行日》30日出行表的自然原型检验 · 2026-12-17 (r7)

目标：不用项目推定去“拟合”表，而是检验一个独立的天文模型能否复现该表。

三层数据分别保存：
  L1 原始释文 (raw)     —— 依 IHP 甲种释文，逐日抄录，保留抄误（四日西/南倒、
                            七至十日“中夜南”、十一日“昏北”）。
  L2 学者校读 (emended) —— 任攀 2009《禹须臾行日研读》+ 复旦读书会：四至十日并入
                           “南/西/北/东”，七至十日中夜改“东”，十一日昏改“西”；
                           块长 3/7/8/7/5，首尾相接 = 7-8-7-8。
  L3 项目推定 (model)   —— 本文件：块=月相四分；吉向=月亮出没方位的“相对（反）方位”。

天文模型（半日晷/赤道简化）：
  把日、月都放在天赤道附近，令“时辰→太阳时角”为
      旦=6h, 日中=12h, 昏=18h, 中夜=0h  →  H_sun = { -90, 0, +90, -180 } 度
  月亮的赤经 = 太阳赤经 + 黄经差 ψ（ψ=0 朔, 90 上弦, 180 望, 270 下弦），故
      月时角 H_moon(t) = H_sun(t) - ψ
      月方位角 az(t)   = (180 + H_moon) mod 360      （赤道近似：az=180+H）
      反月方位角       = (az + 180) mod 360
  方位限象：E[45,135) S[135,225) W[225,315) N(其余)。

  第 d 日の黄经差 ψ ≈ 360·(d-1)/29.5306 （朔望月）；同时给出 28 日理想月对照。

输出：research/yuxu_lunar_prototype_20261217.json
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "research", "yuxu_lunar_prototype_20261217.json")

DIRS = ["旦", "日中", "昏", "中夜"]
D2AZ = {"东": 90, "南": 180, "西": 270, "北": 0}

# ---------- L1 原始释文（甲种，IHP，逐日） ----------
RAW = {
    1: ["西", "北", "东", "南"],
    2: ["西", "北", "东", "南"],
    3: ["西", "北", "东", "南"],
    4: ["西", "南", "北", "东"],   # 甲46：旦西日中南北——突兀，学者疑“西、南承上而误”
    5: ["南", "西", "北", "东"],
    6: ["南", "西", "北", "东"],
    7: ["南", "西", "北", "南"],   # 甲49：中夜“南”，抄误（应东）
    8: ["南", "西", "北", "南"],
    9: ["南", "西", "北", "南"],
    10: ["南", "西", "北", "南"],
    11: ["东", "南", "北", "北"],  # 甲53：昏“北”，应西
    12: ["东", "南", "西", "北"],
    13: ["东", "南", "西", "北"],
    14: ["东", "南", "西", "北"],
    15: ["东", "南", "西", "北"],
    16: ["东", "南", "西", "北"],
    17: ["东", "南", "西", "北"],
    18: ["东", "南", "西", "北"],
    19: ["北", "东", "南", "西"],
    20: ["北", "东", "南", "西"],
    21: ["北", "东", "南", "西"],
    22: ["北", "东", "南", "西"],
    23: ["北", "东", "南", "西"],
    24: ["北", "东", "南", "西"],
    25: ["北", "东", "南", "西"],
    26: ["西", "北", "东", "南"],
    27: ["西", "北", "东", "南"],
    28: ["西", "北", "东", "南"],
    29: ["西", "北", "东", "南"],
    30: ["西", "北", "东", "南"],
}

# ---------- L2 学者校读（任攀 2009 / 读书会） ----------
# 块：1-3=A(西北东南) 4-10=B(南西北东) 11-18=C(东南西北) 19-25=D(北东南西) 26-30=A
BLOCK = {1: "A", 2: "A", 3: "A"}
for d in range(4, 11):
    BLOCK[d] = "B"
for d in range(11, 19):
    BLOCK[d] = "C"
for d in range(19, 26):
    BLOCK[d] = "D"
for d in range(26, 31):
    BLOCK[d] = "A"
BLOCK_DIR = {"A": ["西", "北", "东", "南"],
             "B": ["南", "西", "北", "东"],
             "C": ["东", "南", "西", "北"],
             "D": ["北", "东", "南", "西"]}
EMENDED = {d: list(BLOCK_DIR[BLOCK[d]]) for d in range(1, 31)}


def quadrant(az):
    az %= 360
    if 45 <= az < 135:
        return "东"
    if 135 <= az < 225:
        return "南"
    if 225 <= az < 315:
        return "西"
    return "北"


H_SUN = {"旦": -90, "日中": 0, "昏": 90, "中夜": -180}


def predict_day(d, month_len=29.530588, anchor="new"):
    """连续天文模型：返回 {旦/日中/昏/中夜: 反月方位象限}。
    anchor='new'  → ψ=360(d-1)/len，吉=反月（标准朔首月）。
    anchor='full' → ψ=180+360(d-1)/len，吉=月亮本身（望首月），与反月等价。"""
    psi = 360.0 * (d - 1) / month_len
    if anchor == "full":
        psi = (psi + 180.0) % 360.0
    out = {}
    for seg in DIRS:
        h_moon = H_SUN[seg] - psi
        az_moon = (180 + h_moon) % 360
        az_anti = (az_moon + 180) % 360
        out[seg] = quadrant(az_anti) if anchor == "new" else quadrant(az_moon)
    return out


def block_pred(d):
    """离散“月相四分”生成器：直接给出块内方位（= 反月，按块）。"""
    return list(BLOCK_DIR[BLOCK[d]])


def agree(pred, table):
    # pred[d] 可以是 {seg:dir}（连续模型）或 [dir,...]（离散块）
    n = 0
    for d in range(1, 31):
        for i in range(4):
            p = pred[d][DIRS[i]] if isinstance(pred[d], dict) else pred[d][i]
            if p == table[d][i]:
                n += 1
    return n


def main():
    cont = {d: predict_day(d) for d in range(1, 31)}          # 连续赤道模型·反月
    cont_full = {d: predict_day(d, anchor="full") for d in range(1, 31)}  # 望首月·月本身
    blocks = {d: block_pred(d) for d in range(1, 31)}

    a_cont_raw = agree(cont, RAW)
    a_cont_em = agree(cont, EMENDED)
    a_full_raw = agree(cont_full, RAW)
    a_block_em = agree(blocks, EMENDED)

    # 逐日差异：连续模型 vs 校读
    diff = []
    for d in range(1, 31):
        for i, seg in enumerate(DIRS):
            if cont[d][seg] != EMENDED[d][i]:
                diff.append({"day": d, "seg": seg, "model": cont[d][seg],
                             "emended": EMENDED[d][i], "raw": RAW[d][i]})

    # 原始释文 与 校读 的差异（=学者校改点）
    emendations = []
    for d in range(1, 31):
        for i, seg in enumerate(DIRS):
            if RAW[d][i] != EMENDED[d][i]:
                emendations.append({"day": d, "seg": seg, "raw": RAW[d][i],
                                    "emended": EMENDED[d][i]})

    # 块中心 与 真月相日（29.53 与 28 两种理想月）
    block_span = {"A": [26, 1], "B": [4, 10], "C": [11, 18], "D": [19, 25]}
    phase_at = {"A": 0.0, "B": 90.0, "C": 180.0, "D": 270.0}
    centers = {}
    for k, (lo, hi) in block_span.items():
        if k == "A":  # 跨月首尾：用环绕均值（26-30→负，1-3→正）
            signed = [d - 30 for d in range(26, 31)] + [1, 2, 3]  # -4..0,1..3
            m = sum(signed) / len(signed)  # = -0.5
            centers[k] = m % 30           # 29.5
        else:
            days = list(range(lo, hi + 1))
            centers[k] = sum(days) / len(days)
    phase_cmp = []
    for k in ["A", "B", "C", "D"]:
        ideal30 = 1 + phase_at[k] / 360 * 29.530588   # 朔望月，朔=日1
        ideal28 = (phase_at[k] / 360 * 28) % 28       # 28 日理想月，0→28/0
        if k == "A":
            ideal28 = 28.0
        # 跨月环绕差（最短差）
        diff = ((centers[k] - ideal30 + 15) % 30) - 15
        phase_cmp.append({"block": k, "center_day": round(centers[k], 2),
                          "phase_deg": phase_at[k],
                          "phase_day_29.53": round(ideal30, 2),
                          "phase_day_28": round(ideal28, 2),
                          "diff_29.53_circular": round(diff, 2)})

    # 块长（含首尾合并）
    seg_len = {"A(26-30+1-3)": 8, "B(4-10)": 7, "C(11-18)": 8, "D(19-25)": 7}

    payload = {
        "meta": {
            "date": "2026-12-17", "batch": "20261217_r7",
            "source": "IHP甲种释文 + 任攀2009研读(982/944) + 复旦读书会",
            "layers": "L1原始释文 / L2学者校读 / L3项目推定(本文件天文模型)",
            "warning": "月相相关性 = 表的生成原型，不代表吉向有现实效力；见报告。",
        },
        "raw_table_L1": {str(d): RAW[d] for d in range(1, 31)},
        "emended_table_L2": {str(d): EMENDED[d] for d in range(1, 31)},
        "continuous_model_L3": {str(d): [cont[d][s] for s in DIRS] for d in range(1, 31)},
        "agreement_cells": {
            "total_cells": 120,
            "cont_antiMoon_vs_raw": a_cont_raw,
            "cont_antiMoon_vs_emended": a_cont_em,
            "cont_moon_fullAnchored_vs_raw": a_full_raw,
            "block_generator_vs_emended": a_block_em,
            "equiv_note": "反月(朔首)+标准月 ≈ 月亮本身(望首)：“吉向=反月”与“望为月首之月向”数学等价。",
        },
        "model_vs_emended_diff": diff,
        "scholar_emendations": emendations,
        "scholar_variants_944": [
            {"note": "任攀 944 跟帖另列：初四=西/南/北/东（保留原样），五至十日=南/西/北/东；"
                     "即初四不并入南块。本文件 L2 采用 982 正文的合并校读；此备说保留。",
             "day4_944": ["西", "南", "北", "东"]}
        ],
        "block_phase_alignment": phase_cmp,
        "block_lengths": seg_len,        "block_lengths_note": "3/7/8/7/5 首尾相接=8-7-8-7=30；≈每季7.5日，合月相四分。",
    }

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1, default=str)

    # ---- 打印对照 ----
    print("== 逐日：连续反月模型 vs 原始 vs 校读 ==")
    print("day | 模型(旦日中昏中夜) | 原始 | 校读")
    for d in range(1, 31):
        m = "".join(cont[d][s] for s in DIRS)
        r = "".join(RAW[d])
        e = "".join(EMENDED[d])
        flag = "" if (r == e and m == e) else "  <-差异"
        print(f"{d:3d} | {m} | {r} | {e}{flag}")

    print("\n== 吻合单元数 /120 ==")
    print(" 连续反月 vs 原始 :", a_cont_raw)
    print(" 连续反月 vs 校读 :", a_cont_em)
    print(" 月亮本身(望首)vs原始:", a_full_raw)
    print(" 离散块生成器 vs 校读 :", a_block_em, "(构造上应=120)")

    print("\n== 学者校改点 (raw->emended) ==")
    for x in emendations:
        print(f"  日{x['day']:2d} {x['seg']}: {x['raw']}->{x['emended']}")

    print("\n== 块中心 vs 月相日 ==")
    for x in phase_cmp:
        print(f"  {x['block']}: 块中心日 {x['center_day']:5.2f} | 朔望月相位日 "
              f"{x['phase_day_29.53']:5.2f} (环差{x['diff_29.53_circular']:+.2f}) | 28日相位日 {x['phase_day_28']:5.2f}")

    print("\n 块长:", seg_len)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
